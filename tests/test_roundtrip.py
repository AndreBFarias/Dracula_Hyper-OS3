"""Testes de roundtrip unpack → pack → unpack no tema base limpo."""

from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

import pytest

from src.core.pack_and_sign import empacotar
from src.core.unpack_mtz import descompactar

BASE_LIMPA = Path("base_mtz/Base_HyperOS3_Limpa.mtz")


def _sha256(arquivo: Path) -> str:
    h = hashlib.sha256()
    with arquivo.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


@pytest.mark.skipif(not BASE_LIMPA.is_file(), reason="base limpa ausente")
def test_unpack_gera_containers(tmp_path: Path) -> None:
    destino = tmp_path / "work"
    descompactar(BASE_LIMPA, destino)
    assert (destino / "description.xml").is_file()
    assert (destino / "com.android.systemui").is_dir()
    assert (destino / "com.android.systemui" / "theme_values.xml").is_file()
    assert (destino / "icons").is_dir()
    containers = (destino / ".containers").read_text().strip().splitlines()
    assert len(containers) >= 15


@pytest.mark.skipif(not BASE_LIMPA.is_file(), reason="base limpa ausente")
def test_unpack_pack_unpack_preserva_arquivos(tmp_path: Path) -> None:
    work1 = tmp_path / "work1"
    descompactar(BASE_LIMPA, work1)

    mtz_novo = tmp_path / "roundtrip.mtz"
    empacotar(work1, mtz_novo)
    assert mtz_novo.is_file()

    work2 = tmp_path / "work2"
    descompactar(mtz_novo, work2)

    ignorar = {".containers"}
    arquivos_1 = {
        p.relative_to(work1)
        for p in work1.rglob("*")
        if p.is_file() and p.name not in ignorar
    }
    arquivos_2 = {
        p.relative_to(work2)
        for p in work2.rglob("*")
        if p.is_file() and p.name not in ignorar
    }
    assert arquivos_1 == arquivos_2, (
        f"diferenca: apenas em 1: {arquivos_1 - arquivos_2}, "
        f"apenas em 2: {arquivos_2 - arquivos_1}"
    )

    for rel in arquivos_1:
        h1 = _sha256(work1 / rel)
        h2 = _sha256(work2 / rel)
        assert h1 == h2, f"checksum diverge em {rel}: {h1} != {h2}"


@pytest.mark.skipif(not BASE_LIMPA.is_file(), reason="base limpa ausente")
def test_pack_usa_zip_stored(tmp_path: Path) -> None:
    work = tmp_path / "work"
    descompactar(BASE_LIMPA, work)
    mtz_saida = tmp_path / "stored.mtz"
    empacotar(work, mtz_saida)
    with zipfile.ZipFile(mtz_saida, "r") as zf:
        for info in zf.infolist():
            assert info.compress_type == zipfile.ZIP_STORED, (
                f"{info.filename} nao esta STORED"
            )
