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


def _hex_para_rgb(cor: str) -> tuple[int, int, int, int]:
    """Decodifica `#AARRGGBB`, `#RRGGBB`, `0xAARRGGBB` em (a, r, g, b).

    Alpha padrão `0xFF` se ausente. Case-insensitive.
    """
    s = cor.strip().lstrip("#").lower()
    if s.startswith("0x"):
        s = s[2:]
    if len(s) == 6:
        a, r, g, b = 255, int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
    elif len(s) == 8:
        a = int(s[0:2], 16)
        r = int(s[2:4], 16)
        g = int(s[4:6], 16)
        b = int(s[6:8], 16)
    else:
        raise ValueError(f"Formato de cor inválido: {cor}")
    return a, r, g, b


def _categoria_por_rgb(r: int, g: int, b: int) -> str:
    """Classifica um triple RGB em categoria da paleta Dracula.

    Retorna uma chave válida do `dracula_palette.rgb` (`background`,
    `current_line`, `foreground`, `purple`, `pink`, `green`, `yellow`,
    `cyan`, `orange`, `red`, `comment`). A classificação é empírica e
    cobre os casos comuns em theme_values de HyperOS.
    """
    soma = r + g + b
    dif_max = max(r, g, b) - min(r, g, b)

    if dif_max < 25:
        if soma < 180:
            return "background"
        if soma < 450:
            return "current_line"
        return "foreground"

    if b > r and b > g:
        if g > 150 and b > 200:
            return "cyan"
        return "purple"
    if g > r and g > b:
        return "green"
    if r > g and r > b:
        if g > 120 and b < 120:
            return "orange"
        if g < 100 and b > 100:
            return "pink"
        return "red"
    if r > 200 and g > 200 and b < 150:
        return "yellow"
    if r < 150 and g < 150 and b > 120:
        return "comment"
    return "current_line"


def mapear_cores_para_dracula(
    cores: list[str],
    paleta_rgb: dict[str, str],
    forcar_alpha: str | None = None,
    categoria_fixa: str | None = None,
) -> dict[str, str]:
    """Gera mapa `{cor_original: cor_dracula}` preservando alpha.

    Args:
        cores: lista de cores no formato `#AARRGGBB`, `#RRGGBB` ou `0x...`.
        paleta_rgb: `dracula_palette.json["rgb"]`, ex.: `{"background": "#282a36", ...}`.
        forcar_alpha: se fornecido (ex.: `"CC"` para Liquid Glass 80%),
            sobrescreve o alpha original em TODAS as cores mapeadas. Use com
            cautela — transforma opacos em translúcidos.
        categoria_fixa: se fornecido, aplica essa categoria a todas as cores
            (bypass da classificação heurística).

    Returns:
        Dict com chaves e valores em `#AARRGGBB` (caixa alta).
    """
    mapa: dict[str, str] = {}
    for cor in cores:
        try:
            a, r, g, b = _hex_para_rgb(cor)
        except ValueError:
            continue
        categoria = categoria_fixa or _categoria_por_rgb(r, g, b)
        cor_nova_rgb = paleta_rgb.get(categoria)
        if cor_nova_rgb is None:
            continue
        rgb_hex = cor_nova_rgb.lstrip("#").upper()
        alpha = (forcar_alpha or f"{a:02X}").upper()
        prefixo = "0x" if cor.lower().startswith("0x") else "#"
        chave = _normalizar(cor)
        valor = f"{prefixo}{alpha}{rgb_hex}"
        mapa[chave] = valor
    return mapa


def extrair_cores_do_xml(xml_path: Path) -> list[str]:
    """Retorna lista de cores únicas (formato `#AARRGGBB` ou `0x...`) no XML."""
    texto = xml_path.read_text(encoding="utf-8", errors="ignore")
    encontradas: set[str] = set()
    for regex in (REGEX_COR_HEX, REGEX_COR_ARGB):
        for match in regex.finditer(texto):
            encontradas.add(_normalizar(match.group(0)))
    return sorted(encontradas)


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
