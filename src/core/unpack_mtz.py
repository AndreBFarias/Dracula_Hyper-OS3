"""Unpack de .mtz com descida em ZIPs aninhados.

O `.mtz` do HyperOS tem estrutura de dois níveis: o arquivo raiz é um ZIP que
contém outros ZIPs (sem extensão) como `com.android.systemui`, `icons`,
`lockscreen`, etc. Para permitir edição livre de XMLs internos, descompactamos
cada container em uma subpasta de mesmo nome.

Fluxo:
    base.mtz
    └── unpack → work/base/
        ├── description.xml
        ├── wallpaper/
        ├── preview/
        ├── com.android.systemui/   (era ZIP, agora pasta)
        ├── icons/                  (era ZIP, agora pasta)
        └── ...

Caminho feliz: `zipfile.ZipFile.extractall`. Fallback: `bypass_mtz` para .mtz
protegidos (Jiyan-style).
"""

from __future__ import annotations

import logging
import zipfile
from pathlib import Path

from src.core.bypass_mtz import bypass_unpack

log = logging.getLogger(__name__)


def _e_zip(arquivo: Path) -> bool:
    """Retorna True se os 4 primeiros bytes forem a assinatura de ZIP."""
    if not arquivo.is_file() or arquivo.stat().st_size < 4:
        return False
    with arquivo.open("rb") as f:
        return f.read(4) == b"PK\x03\x04"


def _descer_em_containers(destino: Path) -> list[str]:
    """Descompacta cada arquivo raiz que for ZIP em subpasta homônima.

    Retorna lista de nomes descompactados para que `pack` saiba quais reempacotar.
    """
    containers: list[str] = []
    for item in sorted(destino.iterdir()):
        if not _e_zip(item):
            continue
        subpasta = destino / f".__tmp_{item.name}"
        subpasta.mkdir(exist_ok=True)
        try:
            with zipfile.ZipFile(item, "r") as zf:
                zf.extractall(subpasta)
        except zipfile.BadZipFile as e:
            log.warning("Container %s não descompactado: %s", item.name, e)
            subpasta.rmdir()
            continue
        item.unlink()
        subpasta.rename(destino / item.name)
        containers.append(item.name)
        log.debug("Container %s descompactado em subpasta", item.name)
    return containers


def descompactar(mtz_path: Path, destino: Path) -> Path:
    """Descompacta um .mtz em `destino`, descendo em ZIPs aninhados.

    Retorna o caminho de `destino`. Os containers ficam como subpastas.
    Um manifesto `.containers` lista os containers extraídos (usado no pack).
    """
    destino.mkdir(parents=True, exist_ok=True)
    metodo = "zipfile"
    try:
        with zipfile.ZipFile(mtz_path, "r") as zf:
            zf.extractall(destino)
    except (zipfile.BadZipFile, RuntimeError) as e:
        log.warning("zipfile padrão falhou (%s); caindo para bypass", e)
        bypass_unpack(mtz_path, destino)
        metodo = "bypass"

    containers = _descer_em_containers(destino)
    manifesto = destino / ".containers"
    manifesto.write_text("\n".join(containers) + "\n", encoding="utf-8")
    log.info(
        "Extraído via %s: %d containers aninhados em %s",
        metodo,
        len(containers),
        destino,
    )
    return destino


def unpack_mtz(mtz_path: Path, destino: Path) -> dict[str, object]:
    """Wrapper com relatório para uso em CLI."""
    descompactar(mtz_path, destino)
    containers = (destino / ".containers").read_text().strip().splitlines()
    return {
        "metodo": "zipfile-com-descida",
        "destino": str(destino),
        "containers": containers,
        "extraidos": len([p for p in destino.rglob("*") if p.is_file()]),
    }


def main() -> None:
    import argparse

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Descompacta .mtz em diretório.")
    parser.add_argument("mtz", type=Path)
    parser.add_argument("destino", type=Path)
    args = parser.parse_args()

    rel = unpack_mtz(args.mtz, args.destino)
    print(
        f"Destino: {rel['destino']}  ·  Containers: {len(rel['containers'])}  ·  "
        f"Arquivos totais: {rel['extraidos']}"
    )


if __name__ == "__main__":
    main()


# "Omne trium perfectum." -- todo conjunto de três é perfeito.
