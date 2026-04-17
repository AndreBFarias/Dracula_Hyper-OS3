"""Substitui ícones do launcher HyperOS pelos PNGs portados do Dracula_OS-Theme.

Os ícones ficam no container `icons/` do .mtz, distribuídos em subpastas por
densidade DPI (`res/drawable-hdpi/`, `res/drawable-xhdpi/`, `res/drawable-xxhdpi/`).
Cada PNG é nomeado com o pacote Android (ex.: `com.google.android.apps.maps.png`).

Este injetor copia os PNGs de `incoming_assets/icons_app/` (output de HYP-3)
sobrescrevendo os equivalentes em todas as densidades do container `icons/`.
"""

from __future__ import annotations

import logging
import shutil
from pathlib import Path

log = logging.getLogger(__name__)

DENSIDADES = ("drawable-hdpi", "drawable-xhdpi", "drawable-xxhdpi")


def _listar_pngs(diretorio: Path) -> list[Path]:
    return sorted(diretorio.glob("*.png"))


def aplicar(
    work_dir: Path,
    icones_dir: Path = Path("incoming_assets/icons_app"),
    dry_run: bool = False,
) -> list[Path]:
    """Substitui ícones em `work_dir/icons/res/drawable-*/` pelos PNGs portados.

    Args:
        work_dir: diretório de trabalho gerado por `unpack_mtz.descompactar`.
        icones_dir: pasta com PNGs nomeados por pacote Android.
        dry_run: se True, apenas lista o que seria substituído.

    Returns:
        Lista de arquivos sobrescritos (absolutos em `work_dir`).
    """
    container = work_dir / "icons"
    if not container.is_dir():
        log.warning("Container icons/ ausente em %s", work_dir)
        return []

    if not icones_dir.is_dir():
        log.warning("Pasta de ícones portados ausente: %s", icones_dir)
        return []

    pngs_origem = _listar_pngs(icones_dir)
    if not pngs_origem:
        log.warning("Nenhum PNG em %s — rode HYP-3 primeiro", icones_dir)
        return []

    modificados: list[Path] = []
    sem_alvo: list[str] = []

    for png in pngs_origem:
        alvos_encontrados = 0
        for densidade in DENSIDADES:
            alvo = container / "res" / densidade / png.name
            if not alvo.is_file():
                continue
            alvos_encontrados += 1
            if dry_run:
                log.info("[dry-run] substituiria %s", alvo)
            else:
                shutil.copy2(png, alvo)
                modificados.append(alvo)
                log.debug("Substituído: %s", alvo)
        if alvos_encontrados == 0:
            sem_alvo.append(png.name)

    if sem_alvo:
        log.info(
            "%d PNGs portados sem alvo no container icons/: %s...",
            len(sem_alvo),
            ", ".join(sem_alvo[:5]),
        )
    log.info(
        "miui_home_patcher: %d ícones substituídos em %d densidades",
        len(modificados),
        len(DENSIDADES),
    )
    return modificados


def main() -> None:
    import argparse

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Substitui ícones do launcher.")
    parser.add_argument("work_dir", type=Path)
    parser.add_argument(
        "--icones",
        type=Path,
        default=Path("incoming_assets/icons_app"),
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    modificados = aplicar(args.work_dir, args.icones, dry_run=args.dry_run)
    print(f"Ícones substituídos: {len(modificados)}")


if __name__ == "__main__":
    main()


# "Ars longa, vita brevis." -- a arte e longa, a vida e breve.
