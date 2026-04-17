"""Parser XML com substituição de cores ARGB/hex preservando formato.

Usado para injetar a paleta Dracula nos `theme_values.xml` e `manifest.xml`
dos containers HyperOS. Usa `lxml` com modo que preserva comentários, ordem
de atributos e whitespace razoavelmente. A substituição é textual dentro de
elementos `<color>` e de atributos `color=`/`value=` que contenham hex.
"""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path

from lxml import etree

log = logging.getLogger(__name__)

REGEX_COR_HEX = re.compile(r"#[0-9a-fA-F]{6,8}")
REGEX_COR_ARGB = re.compile(r"0x[0-9a-fA-F]{6,8}")


def _normalizar(hex_str: str) -> str:
    """Padroniza para caixa alta, preserva prefixo `#` ou `0x`."""
    if hex_str.startswith("#"):
        return "#" + hex_str[1:].upper()
    if hex_str.lower().startswith("0x"):
        return "0x" + hex_str[2:].upper()
    return hex_str.upper()


def _construir_mapa_case_insensitive(mapa: dict[str, str]) -> dict[str, str]:
    """Aceita chaves em qualquer caixa; internamente usa caixa alta."""
    return {_normalizar(k): _normalizar(v) for k, v in mapa.items()}


def substituir_cores(xml_path: Path, mapa_hex: dict[str, str]) -> int:
    """Substitui cores ARGB/hex no XML in-place.

    Args:
        xml_path: arquivo XML a modificar.
        mapa_hex: `{"#ff000000": "#ff282a36", "0xFF36322F": "0xCC282A36"}`.
            Chaves aceitam `#RRGGBB`, `#AARRGGBB`, `0xRRGGBB`, `0xAARRGGBB`
            em qualquer caixa. Valores seguem o mesmo formato.

    Returns:
        Número total de substituições realizadas.
    """
    mapa_norm = _construir_mapa_case_insensitive(mapa_hex)
    parser = etree.XMLParser(remove_blank_text=False, strip_cdata=False)
    arvore = etree.parse(str(xml_path), parser)
    raiz = arvore.getroot()

    contagem_total = 0

    def substituir_texto(texto: str | None) -> tuple[str | None, int]:
        if texto is None:
            return None, 0
        resultado = texto
        quantas = 0
        for regex in (REGEX_COR_HEX, REGEX_COR_ARGB):
            def trocar(m: re.Match[str]) -> str:
                nonlocal quantas
                chave = _normalizar(m.group(0))
                novo = mapa_norm.get(chave)
                if novo is None:
                    return m.group(0)
                quantas += 1
                return novo
            resultado = regex.sub(trocar, resultado)
        return resultado, quantas

    for elemento in raiz.iter():
        texto_novo, n = substituir_texto(elemento.text)
        if n > 0:
            elemento.text = texto_novo
            contagem_total += n
        for chave_attr, valor_attr in list(elemento.attrib.items()):
            valor_novo, n = substituir_texto(valor_attr)
            if n > 0:
                elemento.attrib[chave_attr] = valor_novo
                contagem_total += n

    if contagem_total > 0:
        arvore.write(
            str(xml_path),
            encoding="UTF-8",
            xml_declaration=True,
            standalone=False,
        )
        log.info("%s: %d cores substituidas", xml_path.name, contagem_total)
    else:
        log.debug("%s: nenhuma cor do mapa foi encontrada", xml_path.name)
    return contagem_total


def carregar_mapa_dracula(paleta_json: Path, fator_alpha: str = "FF") -> dict[str, str]:
    """Constrói um mapa {cor_mui_comum → cor_dracula} a partir de heurística.

    Heurística atual: cores pretas/cinzas escuras mapeiam para `background`,
    cinzas claros para `current_line`, brancos para `foreground`, acentos
    azuis/roxos para `purple`/`pink`. Pode ser customizado pelo chamador.

    Returns mapa em ARGB 8 dígitos (com prefixo `#`).
    """
    dados = json.loads(paleta_json.read_text(encoding="utf-8"))
    rgb = dados["rgb"]

    def argb(chave: str, alpha: str = fator_alpha) -> str:
        rgb_hex = rgb[chave].lstrip("#").upper()
        return f"#{alpha.upper()}{rgb_hex}"

    bg = argb("background")
    cl = argb("current_line")
    fg = argb("foreground")
    purple = argb("purple")

    return {
        "#FF000000": bg,
        "#FF111111": bg,
        "#FF1A1A1A": bg,
        "#FF202020": bg,
        "#FF222222": bg,
        "#FF282828": bg,
        "#FF2B2B2B": bg,
        "#FF303030": bg,
        "#FF333333": cl,
        "#FF3A3A3A": cl,
        "#FF404040": cl,
        "#FF454545": cl,
        "#FF525252": cl,
        "#FFFFFFFF": fg,
        "#FFF0F0F0": fg,
        "#FFE0E0E0": fg,
        "#FF007AFF": purple,
        "#FF0A84FF": purple,
        "#FF4285F4": purple,
    }


def main() -> None:
    import argparse

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Substitui cores em XML.")
    parser.add_argument("xml_path", type=Path)
    parser.add_argument("--paleta", type=Path, default=Path("dracula_palette.json"))
    parser.add_argument("--alpha", default="FF", help="alpha em hex (FF/CC/80)")
    args = parser.parse_args()

    mapa = carregar_mapa_dracula(args.paleta, fator_alpha=args.alpha)
    n = substituir_cores(args.xml_path, mapa)
    print(f"{args.xml_path}: {n} substituicoes")


if __name__ == "__main__":
    main()


# "Verba volant, scripta manent." -- palavras voam, escritos permanecem.
