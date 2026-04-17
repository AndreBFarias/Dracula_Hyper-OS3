#!/usr/bin/env python3
"""Porta icones PNG do Dracula_OS-Theme (Linux) para incoming_assets Android.

Le `docs/MAPA_ANDROID.md` para obter os pares `linux_nome -> android_package`,
copia o PNG 256x256 correspondente de
`~/Desenvolvimento/Dracula_OS-Theme/dist/icons/Dracula-Icones/256x256/apps/`
e redimensiona para 192x192 (padrao MIUI/HyperOS), salvando em
`incoming_assets/icons_app/<android_package>.png`.

Uso:
    python3 scripts/portar_icones_do_linux.py
    python3 scripts/portar_icones_do_linux.py --dry-run
"""

from __future__ import annotations

import argparse
import logging
import re
import sys
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parent.parent
MAPA_MD = REPO / "docs" / "MAPA_ANDROID.md"
DESTINO = REPO / "incoming_assets" / "icons_app"
DRACULA_ICONS_256 = (
    Path.home()
    / "Desenvolvimento"
    / "Dracula_OS-Theme"
    / "dist"
    / "icons"
    / "Dracula-Icones"
    / "256x256"
    / "apps"
)

TAMANHO_DESTINO = (192, 192)

# Linha do mapa: "linux_nome               → android.package"
# Aceita arrow unicode (→) ou ASCII (->).
REGEX_LINHA = re.compile(
    r"^\s*([A-Za-z0-9._\-]+)\s*(?:→|->)\s*([A-Za-z0-9._]+)\s*$"
)

log = logging.getLogger(__name__)


def ler_mapa(md: Path) -> list[tuple[str, str]]:
    """Extrai pares `(linux, android)` do markdown, pulando cabecalhos e comentarios."""
    if not md.is_file():
        return []
    pares: list[tuple[str, str]] = []
    for linha in md.read_text(encoding="utf-8").splitlines():
        stripped = linha.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("```") or stripped.startswith(">"):
            continue
        match = REGEX_LINHA.match(linha)
        if match:
            pares.append((match.group(1), match.group(2)))
    return pares


def portar_um(
    linux_nome: str, android_pkg: str, dry_run: bool = False
) -> Path | None:
    """Copia e redimensiona um icone. Retorna Path do destino ou None se falhar."""
    origem = DRACULA_ICONS_256 / f"{linux_nome}.png"
    if not origem.is_file():
        log.debug("fonte ausente: %s", origem)
        return None
    destino = DESTINO / f"{android_pkg}.png"
    if dry_run:
        log.info("[dry-run] %s -> %s", origem.name, destino)
        return destino
    destino.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(origem) as img:
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        if img.size != TAMANHO_DESTINO:
            img = img.resize(TAMANHO_DESTINO, Image.Resampling.LANCZOS)
        img.save(destino, format="PNG", optimize=True)
    return destino


def portar_todos(dry_run: bool = False) -> dict[str, list[str]]:
    """Porta todos os mapeamentos de `MAPA_MD`. Retorna relatorio."""
    pares = ler_mapa(MAPA_MD)
    relatorio: dict[str, list[str]] = {"portados": [], "faltantes": []}
    for linux_nome, android_pkg in pares:
        destino = portar_um(linux_nome, android_pkg, dry_run=dry_run)
        if destino is not None:
            relatorio["portados"].append(android_pkg)
        else:
            relatorio["faltantes"].append(f"{linux_nome} -> {android_pkg}")
    return relatorio


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Porta icones Dracula -> Android.")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if not DRACULA_ICONS_256.is_dir():
        log.error(
            "Fonte nao encontrada: %s. Clone Dracula_OS-Theme em ~/Desenvolvimento/",
            DRACULA_ICONS_256,
        )
        return 1

    rel = portar_todos(dry_run=args.dry_run)
    print(
        f"\nPortados: {len(rel['portados'])}  ·  "
        f"Faltantes (icone Dracula inexistente): {len(rel['faltantes'])}"
    )
    if rel["faltantes"]:
        print("\nFaltantes (considere adicionar ao Dracula_OS-Theme ou remover do MAPA):")
        for f in rel["faltantes"][:20]:
            print(f"  - {f}")
        if len(rel["faltantes"]) > 20:
            print(f"  ... mais {len(rel['faltantes']) - 20}")
    return 0


if __name__ == "__main__":
    sys.exit(main())


# "Ex parvis magna." -- das pequenas coisas, as grandes.
