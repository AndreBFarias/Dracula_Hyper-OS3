"""Unpack de .mtz com fallback automatico para bypass em temas protegidos.

Caminho feliz: `zipfile.ZipFile.extractall` na base aberta (Hyper Glass).
Caminho degradado: delega para `bypass_mtz.bypass_unpack` quando detectamos
temas protegidos (Jiyan-style com headers locais zerados).
"""

from __future__ import annotations

import logging
import zipfile
from pathlib import Path

from src.core.bypass_mtz import bypass_unpack

log = logging.getLogger(__name__)


def unpack_mtz(mtz_path: Path, destino: Path) -> dict[str, object]:
    """Extrai um .mtz para `destino` retornando relatorio.

    Retorna dicionario com chaves:
      - `metodo`: "zipfile" ou "bypass"
      - `extraidos`: contagem
      - `falhados`: lista de (nome, motivo)
      - `crc_invalido`: lista de nomes (apenas no modo bypass)
    """
    destino.mkdir(parents=True, exist_ok=True)

    try:
        with zipfile.ZipFile(mtz_path, "r") as zf:
            infos = [i for i in zf.infolist() if not i.is_dir()]
            zf.extractall(destino)
        log.info("Extraído via zipfile padrão: %d arquivos", len(infos))
        return {
            "metodo": "zipfile",
            "extraidos": len(infos),
            "falhados": [],
            "crc_invalido": [],
        }
    except zipfile.BadZipFile as e:
        log.warning("zipfile padrão falhou (%s); caindo para bypass", e)
    except RuntimeError as e:
        log.warning("zipfile padrão falhou (%s); caindo para bypass", e)

    relatorio = bypass_unpack(mtz_path, destino)
    relatorio["metodo"] = "bypass"
    return relatorio


def main() -> None:
    import argparse

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Unpack de .mtz com fallback.")
    parser.add_argument("mtz", type=Path)
    parser.add_argument("destino", type=Path)
    args = parser.parse_args()

    rel = unpack_mtz(args.mtz, args.destino)
    print(
        f"Método: {rel['metodo']}  ·  Extraídos: {rel['extraidos']}  ·  "
        f"Falhados: {len(rel['falhados'])}"
    )


if __name__ == "__main__":
    main()


# "Si fractum non sit, noli id reficere." -- se nao esta quebrado, nao conserte.
