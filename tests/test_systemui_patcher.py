"""Testes do systemui_patcher."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.injectors.systemui_patcher import aplicar


@pytest.fixture
def paleta_tmp(tmp_path: Path) -> Path:
    paleta = tmp_path / "paleta.json"
    paleta.write_text(
        json.dumps(
            {
                "rgb": {
                    "background": "#282a36",
                    "current_line": "#44475a",
                    "foreground": "#f8f8f2",
                    "purple": "#bd93f9",
                    "pink": "#ff79c6",
                    "green": "#50fa7b",
                    "red": "#ff5555",
                    "orange": "#ffb86c",
                    "yellow": "#f1fa8c",
                    "cyan": "#8be9fd",
                    "comment": "#6272a4",
                }
            }
        ),
        encoding="utf-8",
    )
    return paleta


@pytest.fixture
def work_dir_minimo(tmp_path: Path) -> Path:
    container = tmp_path / "com.android.systemui"
    container.mkdir()
    xml = container / "theme_values.xml"
    xml.write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<MIUI_Theme_Values template="LightTemplate">\n'
        '  <color name="shade_solid_background_color">#FF000000</color>\n'
        '  <color name="system_accent_color">#FF3482FF</color>\n'
        '  <color name="system_on_surface_light">#FFFFFFFF</color>\n'
        '</MIUI_Theme_Values>\n',
        encoding="utf-8",
    )
    return tmp_path


def test_aplicar_substitui_cores(work_dir_minimo: Path, paleta_tmp: Path) -> None:
    modificados = aplicar(
        work_dir_minimo, paleta_json=paleta_tmp, liquid_glass=False
    )
    assert len(modificados) == 1
    texto = modificados[0].read_text(encoding="utf-8")
    assert "#FF282A36" in texto  # preto → background
    assert "#FFBD93F9" in texto  # azul acento → purple
    assert "#FFF8F8F2" in texto  # branco → foreground


def test_liquid_glass_forca_alpha_cc(
    work_dir_minimo: Path, paleta_tmp: Path
) -> None:
    aplicar(work_dir_minimo, paleta_json=paleta_tmp, liquid_glass=True)
    xml = work_dir_minimo / "com.android.systemui" / "theme_values.xml"
    texto = xml.read_text(encoding="utf-8")
    assert "#CC282A36" in texto  # shade_solid_background → alpha CC forçado


def test_dry_run_nao_modifica(work_dir_minimo: Path, paleta_tmp: Path) -> None:
    xml = work_dir_minimo / "com.android.systemui" / "theme_values.xml"
    original = xml.read_text(encoding="utf-8")
    modificados = aplicar(work_dir_minimo, paleta_json=paleta_tmp, dry_run=True)
    assert modificados == []
    assert xml.read_text(encoding="utf-8") == original


def test_container_ausente_nao_crasha(tmp_path: Path, paleta_tmp: Path) -> None:
    modificados = aplicar(tmp_path, paleta_json=paleta_tmp)
    assert modificados == []
