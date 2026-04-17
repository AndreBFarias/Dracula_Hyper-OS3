"""Testes do lockscreen_patcher."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from src.injectors.lockscreen_patcher import aplicar


@pytest.fixture
def paleta_tmp(tmp_path: Path) -> Path:
    p = tmp_path / "paleta.json"
    p.write_text(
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
    return p


def test_substitui_cores_no_lockscreen(
    tmp_path: Path, paleta_tmp: Path
) -> None:
    lock = tmp_path / "lockscreen"
    (lock / "advance").mkdir(parents=True)
    xml = lock / "advance" / "manifest.xml"
    xml.write_text(
        '<?xml version="1.0"?>'
        '<Lockscreen>'
        '<Color value="#FF000000"/>'
        '<Color value="#FFFFFFFF"/>'
        "</Lockscreen>",
        encoding="utf-8",
    )
    modificados = aplicar(tmp_path, paleta_json=paleta_tmp)
    assert len(modificados) == 1
    texto = xml.read_text(encoding="utf-8")
    assert "#FF282A36" in texto
    assert "#FFF8F8F2" in texto


def test_container_ausente_nao_crasha(tmp_path: Path, paleta_tmp: Path) -> None:
    modificados = aplicar(tmp_path, paleta_json=paleta_tmp)
    assert modificados == []


def test_dry_run_nao_modifica(tmp_path: Path, paleta_tmp: Path) -> None:
    lock = tmp_path / "lockscreen"
    lock.mkdir()
    xml = lock / "a.xml"
    original = '<?xml version="1.0"?><r><c>#FF000000</c></r>'
    xml.write_text(original, encoding="utf-8")
    modificados = aplicar(tmp_path, paleta_json=paleta_tmp, dry_run=True)
    assert modificados == []
    assert xml.read_text(encoding="utf-8") == original
