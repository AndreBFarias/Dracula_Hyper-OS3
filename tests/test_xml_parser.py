"""Testes do parser XML com substituição de cores."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.core.xml_parser import (
    _categoria_por_rgb,
    _hex_para_rgb,
    carregar_mapa_dracula,
    extrair_cores_do_xml,
    mapear_cores_para_dracula,
    substituir_cores,
)


def test_substitui_cor_hex_simples(tmp_path: Path) -> None:
    xml = tmp_path / "a.xml"
    xml.write_text(
        '<?xml version="1.0"?><root><color name="bg">#ff000000</color></root>',
        encoding="utf-8",
    )
    n = substituir_cores(xml, {"#FF000000": "#FF282A36"})
    conteudo = xml.read_text(encoding="utf-8")
    assert n == 1
    assert "#FF282A36" in conteudo


def test_substitui_argb_prefixo_0x(tmp_path: Path) -> None:
    xml = tmp_path / "b.xml"
    xml.write_text(
        '<?xml version="1.0"?><r v="0xFF36322F"/>',
        encoding="utf-8",
    )
    n = substituir_cores(xml, {"0xFF36322F": "0xCC282A36"})
    assert n == 1
    assert "0xCC282A36" in xml.read_text(encoding="utf-8")


def test_case_insensitive(tmp_path: Path) -> None:
    xml = tmp_path / "c.xml"
    xml.write_text(
        '<?xml version="1.0"?><r><color>#Ff000000</color></r>',
        encoding="utf-8",
    )
    n = substituir_cores(xml, {"#ff000000": "#FF282A36"})
    assert n == 1


def test_nao_substitui_cor_nao_mapeada(tmp_path: Path) -> None:
    xml = tmp_path / "d.xml"
    original = '<?xml version="1.0"?><r><color>#12345678</color></r>'
    xml.write_text(original, encoding="utf-8")
    n = substituir_cores(xml, {"#FF000000": "#FF282A36"})
    assert n == 0
    assert "#12345678" in xml.read_text(encoding="utf-8")


def test_multiplas_substituicoes(tmp_path: Path) -> None:
    xml = tmp_path / "e.xml"
    xml.write_text(
        '<?xml version="1.0"?><r>'
        '<color>#FF000000</color>'
        '<color>#FFFFFFFF</color>'
        '<color>#FF000000</color>'
        "</r>",
        encoding="utf-8",
    )
    n = substituir_cores(
        xml,
        {"#FF000000": "#FF282A36", "#FFFFFFFF": "#FFF8F8F2"},
    )
    assert n == 3
    texto = xml.read_text(encoding="utf-8")
    assert texto.count("#FF282A36") == 2
    assert "#FFF8F8F2" in texto


def test_substitui_em_atributo(tmp_path: Path) -> None:
    xml = tmp_path / "f.xml"
    xml.write_text(
        '<?xml version="1.0"?><r><node color="#FF000000"/></r>',
        encoding="utf-8",
    )
    n = substituir_cores(xml, {"#FF000000": "#FF282A36"})
    assert n == 1
    assert 'color="#FF282A36"' in xml.read_text(encoding="utf-8")


def test_carregar_mapa_dracula_usa_paleta_real(tmp_path: Path) -> None:
    paleta = tmp_path / "paleta.json"
    paleta.write_text(
        json.dumps(
            {
                "rgb": {
                    "background": "#282a36",
                    "current_line": "#44475a",
                    "foreground": "#f8f8f2",
                    "purple": "#bd93f9",
                }
            }
        ),
        encoding="utf-8",
    )
    mapa = carregar_mapa_dracula(paleta)
    assert mapa["#FF000000"] == "#FF282A36"
    assert mapa["#FFFFFFFF"] == "#FFF8F8F2"


@pytest.mark.skipif(
    not Path("dracula_palette.json").is_file(), reason="paleta real ausente"
)
def test_paleta_real_disponivel() -> None:
    mapa = carregar_mapa_dracula(Path("dracula_palette.json"))
    assert len(mapa) > 10
    for chave, valor in mapa.items():
        assert chave.startswith("#FF")
        assert valor.startswith("#FF")
        assert len(valor) == 9


def test_hex_para_rgb_formatos() -> None:
    assert _hex_para_rgb("#FF282A36") == (0xFF, 0x28, 0x2A, 0x36)
    assert _hex_para_rgb("#282A36") == (0xFF, 0x28, 0x2A, 0x36)
    assert _hex_para_rgb("0xCC282A36") == (0xCC, 0x28, 0x2A, 0x36)
    with pytest.raises(ValueError):
        _hex_para_rgb("#XYZ")


def test_categoria_preto_branco_cinza() -> None:
    assert _categoria_por_rgb(0, 0, 0) == "background"
    assert _categoria_por_rgb(20, 20, 20) == "background"
    assert _categoria_por_rgb(80, 80, 80) == "current_line"
    assert _categoria_por_rgb(240, 240, 240) == "foreground"


def test_categoria_acentos() -> None:
    assert _categoria_por_rgb(0x33, 0x82, 0xFF) == "purple"
    assert _categoria_por_rgb(0xF2, 0x24, 0x24) == "red"
    assert _categoria_por_rgb(0x43, 0xC7, 0x73) == "green"
    assert _categoria_por_rgb(0xFF, 0xB8, 0x6C) == "orange"


def test_mapear_cores_preserva_alpha() -> None:
    paleta = {"background": "#282a36", "foreground": "#f8f8f2"}
    mapa = mapear_cores_para_dracula(["#FF000000", "#99FFFFFF"], paleta)
    assert mapa["#FF000000"] == "#FF282A36"
    assert mapa["#99FFFFFF"] == "#99F8F8F2"


def test_mapear_cores_forca_alpha() -> None:
    paleta = {"background": "#282a36"}
    mapa = mapear_cores_para_dracula(
        ["#FF000000", "#80000000"], paleta, forcar_alpha="CC"
    )
    assert mapa["#FF000000"] == "#CC282A36"
    assert mapa["#80000000"] == "#CC282A36"


def test_extrair_cores_do_xml(tmp_path: Path) -> None:
    xml = tmp_path / "x.xml"
    xml.write_text(
        '<?xml version="1.0"?><r>'
        "<color>#FF282A36</color>"
        "<color>#FF282A36</color>"
        '<color value="0xCCBD93F9">texto</color>'
        "</r>",
        encoding="utf-8",
    )
    cores = extrair_cores_do_xml(xml)
    assert "#FF282A36" in cores
    assert "0xCCBD93F9" in cores
    assert len(cores) == 2
