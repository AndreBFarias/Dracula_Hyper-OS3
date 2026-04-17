"""Testes do miui_home_patcher."""

from __future__ import annotations

from pathlib import Path

import pytest
from PIL import Image

from src.injectors.miui_home_patcher import DENSIDADES, aplicar


def _png_valido(tamanho: int = 32) -> bytes:
    import io

    img = Image.new("RGBA", (tamanho, tamanho), (189, 147, 249, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture
def cenario(tmp_path: Path) -> tuple[Path, Path]:
    work = tmp_path / "work"
    icones = tmp_path / "incoming"
    for densidade in DENSIDADES:
        (work / "icons" / "res" / densidade).mkdir(parents=True)
    alvos = ["com.google.android.apps.maps.png", "com.android.settings.png"]
    for densidade in DENSIDADES:
        for nome in alvos:
            (work / "icons" / "res" / densidade / nome).write_bytes(_png_valido(24))

    icones.mkdir()
    for nome in alvos:
        (icones / nome).write_bytes(_png_valido(48))
    (icones / "com.dracula.inexistente.png").write_bytes(_png_valido(48))
    return work, icones


def test_substitui_icones_em_todas_densidades(cenario: tuple[Path, Path]) -> None:
    work, icones = cenario
    modificados = aplicar(work, icones)
    assert len(modificados) == 2 * len(DENSIDADES)

    for densidade in DENSIDADES:
        caminho = work / "icons" / "res" / densidade / "com.android.settings.png"
        assert caminho.read_bytes() == (icones / "com.android.settings.png").read_bytes()


def test_png_sem_alvo_e_ignorado(cenario: tuple[Path, Path]) -> None:
    work, icones = cenario
    modificados = aplicar(work, icones)
    nomes_modificados = {m.name for m in modificados}
    assert "com.dracula.inexistente.png" not in nomes_modificados


def test_dry_run_nao_substitui(cenario: tuple[Path, Path]) -> None:
    work, icones = cenario
    original = (work / "icons" / "res" / "drawable-hdpi" / "com.android.settings.png").read_bytes()
    modificados = aplicar(work, icones, dry_run=True)
    assert modificados == []
    atual = (work / "icons" / "res" / "drawable-hdpi" / "com.android.settings.png").read_bytes()
    assert atual == original


def test_pasta_icones_ausente_nao_crasha(tmp_path: Path) -> None:
    (tmp_path / "icons").mkdir()
    modificados = aplicar(tmp_path, tmp_path / "vazio")
    assert modificados == []
