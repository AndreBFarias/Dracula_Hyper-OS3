#!/usr/bin/env python3
"""
dissecar_mtz.py — inventaria a estrutura de um arquivo .mtz do HyperOS.

Arquivos .mtz do HyperOS usam ZIPs aninhados: no primeiro nivel ha um ZIP
com alguns arquivos simples (description.xml, wallpapers) e arquivos sem
extensao que sao na verdade ZIPs internos (icons, com.android.systemui,
com.miui.home, lockscreen, etc.). Este script inspeciona ambos os niveis.

Gera relatorio Markdown com:
- Tamanhos e SHA256
- Pacotes internos (primeiro nivel) + conteudo de cada (segundo nivel)
- Chaves de cor em XMLs (para orientar injecao Dracula)
- Contagem de PNGs por pacote

Uso:
    python3 scripts/dissecar_mtz.py <arquivo.mtz> <saida.md>
"""

from __future__ import annotations

import hashlib
import io
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

REGEX_COR_HEX = re.compile(r"#[0-9a-fA-F]{6,8}\b")
REGEX_COR_ARGB = re.compile(r"0x[0-9a-fA-F]{6,8}")

# Arquivos do primeiro nivel que sao ZIPs internos (sem extensao .zip)
PACOTES_INTERNOS_ESPERADOS = {
    "icons",
    "com.android.systemui",
    "com.android.contacts",
    "com.android.contacts.contacts",
    "com.android.incallui",
    "com.miui.home",
    "miui.systemui.plugin",
    "lockscreen",
}


def humanizar(bytes_: float) -> str:
    for unidade in ("B", "KB", "MB", "GB"):
        if bytes_ < 1024:
            return f"{bytes_:.1f} {unidade}"
        bytes_ /= 1024
    return f"{bytes_:.1f} TB"


def extrair_cores(conteudo: bytes) -> set[str]:
    texto = conteudo.decode("utf-8", errors="ignore")
    cores = set(REGEX_COR_HEX.findall(texto))
    cores.update(REGEX_COR_ARGB.findall(texto))
    return cores


def ler_metadados_description(conteudo: bytes) -> dict[str, str]:
    try:
        raiz = ET.fromstring(conteudo)
    except ET.ParseError:
        return {}
    return {f.tag: (f.text or "").strip() for f in raiz if f.text}


def inspecionar_zip_interno(dados: bytes, nome_pacote: str) -> dict[str, object]:
    """Retorna inventario de um ZIP aninhado: contagem por tipo + XMLs com cores."""
    resultado: dict[str, object] = {
        "lido": False,
        "total_arquivos": 0,
        "tamanho_interno": 0,
        "pngs": 0,
        "xmls": 0,
        "xmls_com_cores": {},
        "lista_parcial": [],
        "erro": "",
    }
    try:
        with zipfile.ZipFile(io.BytesIO(dados), "r") as zf:
            for info in zf.infolist():
                if info.is_dir():
                    continue
                resultado["total_arquivos"] += 1
                resultado["tamanho_interno"] += info.file_size
                n = info.filename.lower()
                if n.endswith(".png") or n.endswith(".webp") or n.endswith(".jpg"):
                    resultado["pngs"] += 1
                if n.endswith(".xml"):
                    resultado["xmls"] += 1
                    try:
                        cores = extrair_cores(zf.read(info.filename))
                        if cores:
                            resultado["xmls_com_cores"][info.filename] = sorted(cores)[:12]
                    except Exception:
                        pass
                if len(resultado["lista_parcial"]) < 20:
                    resultado["lista_parcial"].append(
                        (info.filename, info.file_size)
                    )
            resultado["lido"] = True
    except zipfile.BadZipFile as e:
        resultado["erro"] = f"Nao e ZIP valido: {e}"
    except Exception as e:
        resultado["erro"] = f"Erro: {e}"
    return resultado


def dissecar(mtz_path: Path, saida_md: Path) -> None:
    if not mtz_path.is_file():
        raise FileNotFoundError(mtz_path)

    tamanho_total = mtz_path.stat().st_size
    checksum = hashlib.sha256(mtz_path.read_bytes()).hexdigest()

    nivel1: list[dict[str, object]] = []
    metadados: dict[str, str] = {}
    xmls_nivel1_com_cores: dict[str, list[str]] = {}
    erros_leitura: list[str] = []

    # Estrategia: alguns .mtz da HyperOS tem headers locais inconsistentes
    # com a central directory. O zipfile do Python e estrito; o unzip GNU e
    # tolerante. Extraimos via unzip para um diretorio temporario e lemos
    # arquivo por arquivo do filesystem.
    with tempfile.TemporaryDirectory(prefix="mtz_dissecar_") as tmp:
        resultado = subprocess.run(
            ["unzip", "-o", "-q", str(mtz_path), "-d", tmp],
            capture_output=True,
            text=True,
        )
        if resultado.returncode not in (0, 1, 2):  # 1/2 = warnings tolerados
            erros_leitura.append(f"unzip falhou: {resultado.stderr}")

        # Listagem via central directory (para pegar nomes e tamanhos declarados)
        with zipfile.ZipFile(mtz_path, "r") as zf:
            infos_cd = {i.filename: i for i in zf.infolist() if not i.is_dir()}

        for nome, info in infos_cd.items():
            entrada: dict[str, object] = {
                "nome": nome,
                "tamanho": info.file_size,
                "tipo": "simples",
                "interno": None,
            }
            caminho_extraido = Path(tmp) / nome
            if not caminho_extraido.is_file():
                erros_leitura.append(f"{nome}: nao extraido")
                entrada["tipo"] = "erro"
                nivel1.append(entrada)
                continue
            try:
                dados = caminho_extraido.read_bytes()
            except Exception as e:
                erros_leitura.append(f"{nome}: {e}")
                entrada["tipo"] = "erro"
                nivel1.append(entrada)
                continue

            if nome == "description.xml":
                metadados = ler_metadados_description(dados)

            if nome.endswith(".xml"):
                cores = extrair_cores(dados)
                if cores:
                    xmls_nivel1_com_cores[nome] = sorted(cores)[:12]

            # Se for um dos pacotes conhecidos, tentar abrir como ZIP interno
            if nome in PACOTES_INTERNOS_ESPERADOS or (
                len(dados) >= 4 and dados[:2] == b"PK"
            ):
                inv = inspecionar_zip_interno(dados, nome)
                entrada["tipo"] = "zip-aninhado"
                entrada["interno"] = inv

            nivel1.append(entrada)

    # Renderizar Markdown
    L: list[str] = []
    L.append("# MTZ_SPEC — Estrutura interna do arquivo HyperOS")
    L.append("")
    L.append(f"**Arquivo**: `{mtz_path.name}`  ")
    L.append(f"**Tamanho**: {humanizar(tamanho_total)}  ")
    L.append(f"**SHA256**: `{checksum}`  ")
    L.append(f"**Arquivos no nivel 1**: {len(nivel1)}  ")
    nested = sum(1 for e in nivel1 if e["tipo"] == "zip-aninhado")
    L.append(f"**ZIPs aninhados (nivel 2)**: {nested}  ")
    if erros_leitura:
        L.append(f"**Erros de leitura**: {len(erros_leitura)}")
    L.append("")

    if metadados:
        L.append("## Metadados (`description.xml`)")
        L.append("")
        L.append("| Campo | Valor |")
        L.append("|---|---|")
        for k, v in sorted(metadados.items()):
            L.append(f"| `{k}` | {v} |")
        L.append("")

    L.append("## Primeiro nivel — arquivos diretos do .mtz")
    L.append("")
    L.append("| Nome | Tipo | Tamanho | Arquivos internos |")
    L.append("|---|---|---:|---:|")
    for e in nivel1:
        interno_info = ""
        if e["tipo"] == "zip-aninhado" and isinstance(e["interno"], dict):
            if e["interno"].get("lido"):
                interno_info = str(e["interno"]["total_arquivos"])
            else:
                interno_info = f"ERRO: {e['interno'].get('erro', '')[:40]}"
        elif e["tipo"] == "erro":
            interno_info = "erro leitura"
        L.append(
            f"| `{e['nome']}` | {e['tipo']} | {humanizar(int(e['tamanho']))} | {interno_info} |"
        )
    L.append("")

    # Detalhes por ZIP aninhado
    L.append("## Segundo nivel — conteudo dos ZIPs aninhados")
    L.append("")
    for e in nivel1:
        if e["tipo"] != "zip-aninhado":
            continue
        inv = e["interno"]
        if not isinstance(inv, dict) or not inv.get("lido"):
            continue
        L.append(f"### `{e['nome']}`")
        L.append("")
        L.append(
            f"Arquivos: **{inv['total_arquivos']}**  ·  "
            f"Tamanho interno: **{humanizar(int(inv['tamanho_interno']))}**  ·  "
            f"PNGs: **{inv['pngs']}**  ·  XMLs: **{inv['xmls']}**"
        )
        L.append("")
        L.append("| Arquivo | Tamanho |")
        L.append("|---|---:|")
        for nome, tamanho in inv["lista_parcial"]:
            L.append(f"| `{nome}` | {humanizar(tamanho)} |")
        if int(inv["total_arquivos"]) > 20:
            L.append(f"| *... mais {int(inv['total_arquivos']) - 20} arquivos* | |")
        L.append("")

        if inv["xmls_com_cores"]:
            L.append(f"#### XMLs com cores em `{e['nome']}`")
            L.append("")
            L.append("| XML | Cores (amostra) |")
            L.append("|---|---|")
            for xml_nome in sorted(inv["xmls_com_cores"])[:15]:
                cores = inv["xmls_com_cores"][xml_nome]
                amostra = ", ".join(f"`{c}`" for c in cores[:6])
                if len(cores) > 6:
                    amostra += f" (+{len(cores) - 6})"
                L.append(f"| `{xml_nome}` | {amostra} |")
            L.append("")

    L.append("## Alvos candidatos para injecao Dracula")
    L.append("")
    L.append("Resumo dos arquivos XML que contem cores (hex ou ARGB) — potenciais candidatos a substituicao de paleta:")
    L.append("")
    candidatos: list[str] = []
    for x in xmls_nivel1_com_cores:
        candidatos.append(f"- `{x}` (nivel 1)")
    for e in nivel1:
        if e["tipo"] != "zip-aninhado":
            continue
        inv = e["interno"]
        if isinstance(inv, dict) and inv.get("lido"):
            for x in inv["xmls_com_cores"]:
                candidatos.append(f"- `{e['nome']}/{x}`")
    if candidatos:
        L.extend(candidatos[:50])
        if len(candidatos) > 50:
            L.append(f"- *... mais {len(candidatos) - 50} XMLs*")
    else:
        L.append("Nenhum XML com cores detectado.")
    L.append("")

    if erros_leitura:
        L.append("## Erros de leitura")
        L.append("")
        for err in erros_leitura[:20]:
            L.append(f"- `{err}`")
        L.append("")

    L.append("---")
    L.append("")
    L.append("*Relatorio gerado por `scripts/dissecar_mtz.py`*")

    saida_md.parent.mkdir(parents=True, exist_ok=True)
    saida_md.write_text("\n".join(L), encoding="utf-8")
    print(f"Relatorio gerado: {saida_md}")
    print(f"Nivel 1: {len(nivel1)} arquivos; ZIPs aninhados: {nested}; Erros: {len(erros_leitura)}")


def main() -> None:
    if len(sys.argv) < 3:
        print("Uso: python3 dissecar_mtz.py <arquivo.mtz> <saida.md>", file=sys.stderr)
        sys.exit(1)
    dissecar(Path(sys.argv[1]), Path(sys.argv[2]))


if __name__ == "__main__":
    main()

# "Cognitio omnium rerum ex analysi partium oritur." -- o conhecimento nasce da analise das partes.
