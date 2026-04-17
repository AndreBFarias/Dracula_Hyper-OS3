"""Testes da CLI principal."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

import pytest
from click.testing import CliRunner
from PIL import Image

from src.cli_main import cli

BASE_LIMPA = Path("base_mtz/Base_HyperOS3_Limpa.mtz")


@pytest.fixture
def runner() -> CliRunner:
    return CliRunner()


def test_help_lista_subcomandos(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    for cmd in (
        "build",
        "dissect",
        "baixar-base",
        "diff",
        "apply",
        "preview",
        "portar-icones",
        "info",
    ):
        assert cmd in result.output


def test_version(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output


@pytest.mark.skipif(not BASE_LIMPA.is_file(), reason="base limpa ausente")
def test_info_mostra_metadata(runner: CliRunner) -> None:
    result = runner.invoke(cli, ["info", str(BASE_LIMPA)])
    assert result.exit_code == 0
    assert "SHA256" in result.output
    assert "STORED" in result.output


@pytest.mark.skipif(not BASE_LIMPA.is_file(), reason="base limpa ausente")
def test_diff_entre_mtzs_identicos(runner: CliRunner, tmp_path: Path) -> None:
    copia = tmp_path / "copia.mtz"
    copia.write_bytes(BASE_LIMPA.read_bytes())
    result = runner.invoke(cli, ["diff", str(BASE_LIMPA), str(copia)])
    assert result.exit_code == 0
    assert "Apenas em A" in result.output


@pytest.mark.skipif(not BASE_LIMPA.is_file(), reason="base limpa ausente")
def test_build_dry_run_nao_gera_mtz(
    runner: CliRunner, tmp_path: Path
) -> None:
    saida = tmp_path / "out.mtz"
    work = tmp_path / "work"
    result = runner.invoke(
        cli,
        [
            "build",
            "--mtz-base",
            str(BASE_LIMPA),
            "--saida",
            str(saida),
            "--work",
            str(work),
            "--dry-run",
        ],
    )
    assert result.exit_code == 0, result.output
    assert not saida.exists()


@pytest.mark.skipif(not BASE_LIMPA.is_file(), reason="base limpa ausente")
def test_build_end_to_end_gera_mtz_valido(
    runner: CliRunner, tmp_path: Path
) -> None:
    saida = tmp_path / "dracula.mtz"
    work = tmp_path / "work"
    icones = tmp_path / "incoming_icons"
    icones.mkdir()

    img = Image.new("RGBA", (32, 32), (189, 147, 249, 255))
    img.save(icones / "com.android.settings.Settings.png")

    result = runner.invoke(
        cli,
        [
            "build",
            "--mtz-base",
            str(BASE_LIMPA),
            "--saida",
            str(saida),
            "--work",
            str(work),
            "--icones",
            str(icones),
        ],
    )
    assert result.exit_code == 0, result.output
    assert saida.is_file()
    assert saida.stat().st_size > 1024 * 1024

    with zipfile.ZipFile(saida, "r") as zf:
        for info in zf.infolist():
            assert info.compress_type == zipfile.ZIP_STORED
        assert "description.xml" in zf.namelist()


def test_dissect_em_mtz_nao_existente_falha(
    runner: CliRunner, tmp_path: Path
) -> None:
    result = runner.invoke(cli, ["dissect", str(tmp_path / "nao_existe.mtz")])
    assert result.exit_code != 0


def test_apply_sem_adb_orienta(
    runner: CliRunner, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    mtz_fake = tmp_path / "fake.mtz"
    with zipfile.ZipFile(mtz_fake, "w") as zf:
        zf.writestr("description.xml", "<theme/>")

    class FakeCompleted:
        stdout = "List of devices attached\n\n"
        stderr = ""
        returncode = 0

    import subprocess

    def fake_run(*args: object, **kwargs: object) -> FakeCompleted:
        return FakeCompleted()

    monkeypatch.setattr(subprocess, "run", fake_run)
    result = runner.invoke(cli, ["apply", str(mtz_fake)])
    assert result.exit_code != 0
    assert (
        "dispositivo" in result.output.lower()
        or "emulator" in result.output.lower()
    )
