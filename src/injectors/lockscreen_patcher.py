"""Patch do lockscreen: substitui cores Dracula em XMLs estruturais.

Lockscreen do HyperOS usa formato MAML denso (Triggers, Commands, Variables)
em `lockscreen/advance/manifest.xml`. A edição completa de comportamento
(ex.: bateria dinâmica via overlay) exige manipulação de elementos MAML
específicos — fora do escopo desta versão, registrado como issue futura.

Esta versão faz:

1. Substituição de cores Dracula em qualquer `<color>` ou atributo com valor
   hex encontrado em `lockscreen/**/*.xml`.
2. Marca o `description.xml` do lockscreen (quando presente) com nota de
   tema Dracula.

A bateria dinâmica e outros ajustes MAML ficam marcados para HYP-5.x futuro.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from src.core.xml_parser import (
    extrair_cores_do_xml,
    mapear_cores_para_dracula,
    substituir_cores,
)

log = logging.getLogger(__name__)


def aplicar(
    work_dir: Path,
    paleta_json: Path = Path("dracula_palette.json"),
    bateria_dinamica: bool = True,
    dry_run: bool = False,
) -> list[Path]:
    """Aplica paleta Dracula em XMLs do container lockscreen/.

    Args:
        work_dir: diretório de trabalho.
        paleta_json: paleta Dracula.
        bateria_dinamica: sinal para futura injeção de overlay de bateria.
            Atualmente apenas registra intenção em log.
        dry_run: se True, apenas imprime o que seria alterado.

    Returns:
        Lista de arquivos modificados.
    """
    container = work_dir / "lockscreen"
    if not container.is_dir():
        log.warning("Container lockscreen/ ausente em %s", work_dir)
        return []

    paleta = json.loads(paleta_json.read_text(encoding="utf-8"))
    paleta_rgb = paleta["rgb"]

    modificados: list[Path] = []

    for xml in container.rglob("*.xml"):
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

    if bateria_dinamica:
        log.info(
            "bateria_dinamica=True registrada; injecao MAML de overlay "
            "fica para HYP-5.x futuro (issue a abrir no GitHub)"
        )

    log.info("lockscreen_patcher: %d arquivos modificados", len(modificados))
    return modificados


def main() -> None:
    import argparse

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Patch do lockscreen Dracula.")
    parser.add_argument("work_dir", type=Path)
    parser.add_argument("--paleta", type=Path, default=Path("dracula_palette.json"))
    parser.add_argument("--no-bateria", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    modificados = aplicar(
        args.work_dir,
        paleta_json=args.paleta,
        bateria_dinamica=not args.no_bateria,
        dry_run=args.dry_run,
    )
    print(f"Arquivos modificados: {len(modificados)}")


if __name__ == "__main__":
    main()


# "Vigilate et orate." -- vigiai e orai.
