"""Testes do parser XML com substituição de cores."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.core.xml_parser import (
    carregar_mapa_dracula,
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
