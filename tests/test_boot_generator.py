"""Testes do boot_generator."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pytest
from PIL import Image

from src.injectors.boot_generator import gerar_bootanimation


def _criar_gif(caminho: Path, num_frames: int, tamanho: int = 64) -> None:
    frames = [
        Image.new("RGB", (tamanho, tamanho), (i * 30 % 255, 100, 200))
        for i in range(num_frames)
    ]
    frames[0].save(
        caminho,
        save_all=True,
        append_images=frames[1:],
        duration=100,
        loop=0,
    )


def test_gif_de_3_frames_gera_bootanimation(tmp_path: Path) -> None:
    gif = tmp_path / "in.gif"
    _criar_gif(gif, num_frames=3)
    saida = tmp_path / "bootanimation.zip"

    gerar_bootanimation(gif, saida, fps=30)

    assert saida.is_file()
    with zipfile.ZipFile(saida, "r") as zf:
        nomes = zf.namelist()
        assert "desc.txt" in nomes
        assert "part0/0001.png" in nomes
        assert "part0/0002.png" in nomes
        assert "part0/0003.png" in nomes
        for info in zf.infolist():
            assert info.compress_type == zipfile.ZIP_STORED
        desc = zf.read("desc.txt").decode("utf-8")
        assert "64 64 30" in desc
        assert "p 0 0 part0" in desc


def test_fps_customizavel(tmp_path: Path) -> None:
    gif = tmp_path / "in.gif"
    _criar_gif(gif, num_frames=2)
    saida = tmp_path / "b.zip"
    gerar_bootanimation(gif, saida, fps=60)
    with zipfile.ZipFile(saida, "r") as zf:
        desc = zf.read("desc.txt").decode("utf-8")
        assert "64 64 60" in desc


def test_limite_frames(tmp_path: Path) -> None:
    gif = tmp_path / "in.gif"
    _criar_gif(gif, num_frames=10)
    saida = tmp_path / "b.zip"
    gerar_bootanimation(gif, saida, fps=30, limite_frames=5)
    with zipfile.ZipFile(saida, "r") as zf:
        pngs = [n for n in zf.namelist() if n.startswith("part0/")]
        assert len(pngs) == 5


def test_gif_vazio_falha(tmp_path: Path) -> None:
    gif = tmp_path / "vazio.gif"
    img = Image.new("RGB", (32, 32))
    img.save(gif)
    saida = tmp_path / "b.zip"
    gerar_bootanimation(gif, saida)
    assert saida.is_file()


def test_png_resultante_e_decodificavel(tmp_path: Path) -> None:
    gif = tmp_path / "in.gif"
    _criar_gif(gif, num_frames=1, tamanho=32)
    saida = tmp_path / "b.zip"
    gerar_bootanimation(gif, saida)
    with zipfile.ZipFile(saida, "r") as zf:
        png_bytes = zf.read("part0/0001.png")
    img = Image.open(io.BytesIO(png_bytes))
    assert img.size == (32, 32)
