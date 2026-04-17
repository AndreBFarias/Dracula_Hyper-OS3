"""Testes do script de portar ícones."""

from __future__ import annotations

import io
from pathlib import Path

import pytest
from PIL import Image

import scripts.portar_icones_do_linux as portar


def _png_bytes(tamanho: int = 256, cor: tuple[int, int, int, int] = (189, 147, 249, 255)) -> bytes:
    img = Image.new("RGBA", (tamanho, tamanho), cor)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_ler_mapa_extrai_pares(tmp_path: Path) -> None:
    md = tmp_path / "mapa.md"
    md.write_text(
        """# Cabecalho
texto livre
```
chrome                         → com.android.chrome
firefox                        → org.mozilla.firefox
# comentario dentro
spotify                        → com.spotify.music
```

mais texto
""",
        encoding="utf-8",
    )
    pares = portar.ler_mapa(md)
    assert ("chrome", "com.android.chrome") in pares
    assert ("firefox", "org.mozilla.firefox") in pares
    assert ("spotify", "com.spotify.music") in pares
    assert len(pares) == 3


def test_portar_um_redimensiona_para_192(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    origem_dir = tmp_path / "src"
    destino_dir = tmp_path / "dest"
    origem_dir.mkdir()
    (origem_dir / "chrome.png").write_bytes(_png_bytes(256))

    monkeypatch.setattr(portar, "DRACULA_ICONS_256", origem_dir)
    monkeypatch.setattr(portar, "DESTINO", destino_dir)

    destino = portar.portar_um("chrome", "com.android.chrome")
    assert destino is not None
    assert destino.is_file()
    with Image.open(destino) as img:
        assert img.size == (192, 192)


def test_portar_um_sem_fonte_retorna_none(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(portar, "DRACULA_ICONS_256", tmp_path)
    monkeypatch.setattr(portar, "DESTINO", tmp_path / "out")
    assert portar.portar_um("inexistente", "com.algo") is None


def test_portar_todos_integra(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    origem_dir = tmp_path / "src"
    destino_dir = tmp_path / "dest"
    origem_dir.mkdir()
    (origem_dir / "chrome.png").write_bytes(_png_bytes())
    (origem_dir / "spotify.png").write_bytes(_png_bytes())

    mapa_md = tmp_path / "MAPA_ANDROID.md"
    mapa_md.write_text(
        "```\n"
        "chrome                         → com.android.chrome\n"
        "spotify                        → com.spotify.music\n"
        "inexistente                    → com.foo.bar\n"
        "```\n",
        encoding="utf-8",
    )

    monkeypatch.setattr(portar, "DRACULA_ICONS_256", origem_dir)
    monkeypatch.setattr(portar, "DESTINO", destino_dir)
    monkeypatch.setattr(portar, "MAPA_MD", mapa_md)

    resultado = portar.portar_todos()
    assert len(resultado["portados"]) == 2
    assert len(resultado["faltantes"]) == 1
    assert (destino_dir / "com.android.chrome.png").is_file()
    assert (destino_dir / "com.spotify.music.png").is_file()


def test_dry_run_nao_cria_arquivos(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    origem_dir = tmp_path / "src"
    destino_dir = tmp_path / "dest"
    origem_dir.mkdir()
    (origem_dir / "chrome.png").write_bytes(_png_bytes())

    monkeypatch.setattr(portar, "DRACULA_ICONS_256", origem_dir)
    monkeypatch.setattr(portar, "DESTINO", destino_dir)

    portar.portar_um("chrome", "com.android.chrome", dry_run=True)
    assert not (destino_dir / "com.android.chrome.png").exists()
