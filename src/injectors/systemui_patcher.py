"""Patch do SystemUI: cores Dracula + alpha Liquid Glass em painéis.

Alvos:
- `com.android.systemui/` — statusbar, quick settings, volume panel
- `miui.systemui.plugin/` — plugin MIUI do systemui
- `com.miui.home/` — launcher (cores de textos e indicadores)

Estratégia: para cada `.xml` nesses containers, extrai cores únicas,
classifica cada uma pela heurística RGB (background/foreground/acento),
e gera mapa de substituição preservando alpha original. Se `liquid_glass`
for True, reescreve alphas para `0xCC` (80%) em cores cujo `name=` bate
com backgrounds de painéis conhecidos.
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path

from src.core.xml_parser import (
    extrair_cores_do_xml,
    mapear_cores_para_dracula,
    substituir_cores,
)

log = logging.getLogger(__name__)

CONTAINERS_ALVO = (
    "com.android.systemui",
    "miui.systemui.plugin",
    "com.miui.home",
    "com.android.settings",
    "framework-res",
    "framework-miui-res",
)

# Regex para achar color name="..." values que sao backgrounds de paineis.
# Aplicado sobre o XML inteiro para decidir se forca alpha CC.
REGEX_NOMES_LIQUID_GLASS = re.compile(
    r'name\s*=\s*"[^"]*('
    r"(?:panel|shade|notification|qs|quick_?setting|volume|dialog|background|bg_)"
    r'[^"]*)"',
    re.IGNORECASE,
)


def _aplicar_alpha_cc_em_backgrounds(xml_path: Path, paleta_rgb: dict[str, str]) -> int:
    """Força alpha 0xCC em cores que são backgrounds de painéis (por nome).

    Estratégia: procura linhas com `name="*background*"` (ou similares) cuja
    cor tenha alpha >= 0xD0 (opaco ou quase); reescreve o alpha para 0xCC.
    Preserva o RGB original. Isso gera o efeito Liquid Glass do HyperOS.
    """
    texto = xml_path.read_text(encoding="utf-8")
    regex_linha = re.compile(
        r'(name\s*=\s*"[^"]*'
        r"(?:panel|shade|notification|qs|quick_?setting|volume|dialog|background|bg_)"
        r'[^"]*"[^>]*>\s*)(#[Ff][0-9a-fA-F]{7}|#[dDeEfF][0-9a-fA-F]{7})'
    )
    substituidos = [0]

    def trocar(m: re.Match[str]) -> str:
        prefixo = m.group(1)
        cor = m.group(2)
        rgb = cor[3:].upper()
        substituidos[0] += 1
        return f"{prefixo}#CC{rgb}"

    novo = regex_linha.sub(trocar, texto)
    if substituidos[0] > 0:
        xml_path.write_text(novo, encoding="utf-8")
    return substituidos[0]


def aplicar(
    work_dir: Path,
    paleta_json: Path = Path("dracula_palette.json"),
    liquid_glass: bool = True,
    dry_run: bool = False,
) -> list[Path]:
    """Aplica paleta Dracula em todos os XMLs com cores dos containers de UI.

    Args:
        work_dir: diretório de trabalho gerado por `unpack_mtz.descompactar`.
        paleta_json: caminho para `dracula_palette.json`.
        liquid_glass: se True, força alpha 0xCC em backgrounds de painéis.
        dry_run: se True, apenas imprime o que seria alterado.

    Returns:
        Lista de arquivos modificados.
    """
    paleta = json.loads(paleta_json.read_text(encoding="utf-8"))
    paleta_rgb = paleta["rgb"]

    modificados: list[Path] = []

    for container in CONTAINERS_ALVO:
        pasta = work_dir / container
        if not pasta.is_dir():
            log.warning("Container ausente: %s", container)
            continue

        for xml in pasta.rglob("*.xml"):
            cores = extrair_cores_do_xml(xml)
            if not cores:
                continue
            mapa = mapear_cores_para_dracula(cores, paleta_rgb)
            if not mapa:
                continue

            if dry_run:
                log.info("[dry-run] %s: %d cores seriam mapeadas", xml, len(mapa))
                continue

            n = substituir_cores(xml, mapa)
            if n > 0:
                modificados.append(xml)

            if liquid_glass:
                extras = _aplicar_alpha_cc_em_backgrounds(xml, paleta_rgb)
                if extras > 0 and xml not in modificados:
                    modificados.append(xml)
                if extras > 0:
                    log.info(
                        "[liquid-glass] %s: alpha 0xCC forcado em %d backgrounds",
                        xml.name,
                        extras,
                    )

    log.info("systemui_patcher: %d arquivos modificados", len(modificados))
    return modificados


def main() -> None:
    import argparse

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Injeta paleta Dracula no SystemUI.")
    parser.add_argument("work_dir", type=Path)
    parser.add_argument("--paleta", type=Path, default=Path("dracula_palette.json"))
    parser.add_argument("--no-liquid-glass", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    modificados = aplicar(
        args.work_dir,
        paleta_json=args.paleta,
        liquid_glass=not args.no_liquid_glass,
        dry_run=args.dry_run,
    )
    print(f"Arquivos modificados: {len(modificados)}")
    for m in modificados[:10]:
        print(f"  {m}")
    if len(modificados) > 10:
        print(f"  ... mais {len(modificados) - 10}")


if __name__ == "__main__":
    main()


# "Lux in tenebris lucet." -- a luz brilha nas trevas.
