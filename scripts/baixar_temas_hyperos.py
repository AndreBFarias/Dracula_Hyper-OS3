#!/usr/bin/env python3
"""Baixa temas HyperOS 3 abertos para servir como base de injecao Dracula.

Estrategia: cada candidato tem uma pagina hospedeira. Em alguns casos a pagina
expoe link direto (MediaFire, URL do CDN). Em outros, so ha deep link para o
Theme Store Xiaomi (theme://zhuti.xiaomi.com/...) que nao e baixavel via HTTP
sem o app oficial. Nesses casos, reportamos URL para download manual.

Uso:
    python3 scripts/baixar_temas_hyperos.py [--so-hyper-glass]
"""

from __future__ import annotations

import argparse
import hashlib
import logging
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import requests

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0"

log = logging.getLogger(__name__)


@dataclass
class Candidato:
    slug: str
    nome: str
    pagina: str
    tipo_link: str  # "mediafire", "direto", "xiaomi-deeplink", "telegram"
    url_direta: str = ""


CANDIDATOS = [
    Candidato(
        slug="hyper_glass",
        nome="Hyper Glass (miuithemer.com)",
        pagina="https://www.miuithemer.com/themes/hyper-glass-hyperos-theme-for-xiaomi-and-redmi-phones/",
        tipo_link="mediafire",
        url_direta="https://www.mediafire.com/file/u8puhcnynt3b5yt/Hyper+Glass_miuithemer.com.mtz/file",
    ),
    Candidato(
        slug="runos_liquid_glass",
        nome="RunOS Liquid Glass (hyperosthemer.com)",
        pagina="https://hyperosthemer.com/runos-liquid-glass-hyperos-theme-for-xiaomi-and-redmi-phones/",
        tipo_link="xiaomi-deeplink",
    ),
    Candidato(
        slug="glass_8v",
        nome="Glass 8V (hyperosthemes.org)",
        pagina="https://www.hyperosthemes.org/2026/03/glass-8v-hyperos-theme-best-mtz.html",
        tipo_link="telegram",
    ),
    Candidato(
        slug="hyperh3",
        nome="HyperH3 (hyperosthemeshub.com)",
        pagina="https://hyperosthemeshub.com/hyperh3-hyperos-theme/",
        tipo_link="xiaomi-deeplink",
    ),
]


def resolver_mediafire(pagina_url: str) -> str:
    """Recebe URL da pagina do MediaFire e retorna URL direta de download."""
    resposta = requests.get(pagina_url, headers={"User-Agent": UA}, timeout=30)
    resposta.raise_for_status()
    match = re.search(
        r'https://download\d+\.mediafire\.com/[^"\s]+\.mtz',
        resposta.text,
    )
    if not match:
        raise ValueError(f"Link direto nao encontrado em {pagina_url}")
    return match.group(0)


def baixar(url: str, destino: Path) -> int:
    """Baixa URL para destino; retorna bytes escritos."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, headers={"User-Agent": UA}, stream=True, timeout=120) as r:
        r.raise_for_status()
        total = 0
        with destino.open("wb") as f:
            for chunk in r.iter_content(chunk_size=65536):
                if chunk:
                    f.write(chunk)
                    total += len(chunk)
    return total


def sha256_de(arquivo: Path) -> str:
    h = hashlib.sha256()
    with arquivo.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def processar(candidato: Candidato, destino_dir: Path) -> dict[str, object]:
    destino = destino_dir / f"{candidato.slug}.mtz"
    resultado: dict[str, object] = {
        "slug": candidato.slug,
        "nome": candidato.nome,
        "status": "falhou",
        "motivo": "",
        "tamanho": 0,
        "sha256": "",
        "caminho": str(destino),
    }
    try:
        if destino.exists():
            resultado["status"] = "ja_existia"
            resultado["tamanho"] = destino.stat().st_size
            resultado["sha256"] = sha256_de(destino)
            return resultado
        if candidato.tipo_link == "mediafire":
            url = resolver_mediafire(candidato.url_direta)
        elif candidato.tipo_link == "direto":
            url = candidato.url_direta
        elif candidato.tipo_link in ("xiaomi-deeplink", "telegram"):
            resultado["motivo"] = (
                f"{candidato.tipo_link}: requer download manual via {candidato.pagina}"
            )
            return resultado
        else:
            resultado["motivo"] = f"tipo_link desconhecido: {candidato.tipo_link}"
            return resultado
        tamanho = baixar(url, destino)
        resultado["status"] = "baixado"
        resultado["tamanho"] = tamanho
        resultado["sha256"] = sha256_de(destino)
    except Exception as e:
        resultado["motivo"] = f"{type(e).__name__}: {e}"
    return resultado


def formatar_tamanho(n: int) -> str:
    for unidade in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unidade}"
        n = int(n / 1024)
    return f"{n} TB"


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Baixa temas HyperOS 3 abertos.")
    parser.add_argument(
        "--destino",
        type=Path,
        default=Path("base_mtz/candidatos"),
        help="diretorio destino",
    )
    parser.add_argument(
        "--so-hyper-glass",
        action="store_true",
        help="baixa apenas o Hyper Glass (ja validado como base)",
    )
    args = parser.parse_args()

    candidatos = CANDIDATOS
    if args.so_hyper_glass:
        candidatos = [c for c in CANDIDATOS if c.slug == "hyper_glass"]

    resultados = [processar(c, args.destino) for c in candidatos]

    base_oficial = args.destino.parent / "Base_HyperOS3_Limpa.mtz"
    for r in resultados:
        if r["slug"] == "hyper_glass" and r["status"] in ("baixado", "ja_existia"):
            origem = Path(str(r["caminho"]))
            if not base_oficial.exists() or sha256_de(base_oficial) != r["sha256"]:
                import shutil
                shutil.copy2(origem, base_oficial)
                print(f"Base oficial regenerada: {base_oficial}")

    print("\n| Slug | Status | Tamanho | SHA256 (12 primeiros) | Motivo |")
    print("|---|---|---:|---|---|")
    for r in resultados:
        sha = str(r["sha256"])[:12] if r["sha256"] else "-"
        print(
            f"| {r['slug']} | {r['status']} | {formatar_tamanho(int(r['tamanho']))} | "
            f"{sha} | {r['motivo']} |"
        )

    ok = sum(1 for r in resultados if r["status"] in ("baixado", "ja_existia"))
    manuais = [r for r in resultados if r["status"] == "falhou" and "manual" in r["motivo"]]
    print(f"\n{ok}/{len(resultados)} baixados.")
    if manuais:
        print("\nDownload manual necessario:")
        for r in manuais:
            print(f"  - {r['nome']}: {r['motivo']}")
    return 0 if ok > 0 else 1


if __name__ == "__main__":
    sys.exit(main())


# "Quod nocet, saepe docet." -- o que prejudica frequentemente ensina.
