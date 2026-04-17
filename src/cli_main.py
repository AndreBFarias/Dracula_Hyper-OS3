"""CLI principal do Dracula_Hyper-OS3.

Unifica o pipeline (unpack -> injetores -> pack) e fornece utilitarios
em uma interface Click com feedback Rich.

Entrada:
    python3 -m src.cli_main --help
    python3 -m src.cli_main build
    python3 -m src.cli_main dissect base_mtz/Base_HyperOS3_Limpa.mtz
"""

from __future__ import annotations

import hashlib
import logging
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import click
from rich.console import Console
from rich.logging import RichHandler
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.table import Table

from src.core.pack_and_sign import empacotar
from src.core.unpack_mtz import descompactar
from src.injectors import (
    boot_generator,
    lockscreen_patcher,
    miui_home_patcher,
    systemui_patcher,
)

console = Console()


def _configurar_logging(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(message)s",
        handlers=[RichHandler(console=console, show_time=False, show_path=False)],
    )


@click.group(
    context_settings={"help_option_names": ["-h", "--help"]},
    help="Dracula_Hyper-OS3 — builder de temas HyperOS 3 com paleta Dracula.",
)
@click.option("--verbose", "-v", is_flag=True, help="Log detalhado (DEBUG).")
@click.version_option("0.1.0", prog_name="Dracula_Hyper-OS3")
@click.pass_context
def cli(ctx: click.Context, verbose: bool) -> None:
    _configurar_logging(verbose)
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose


@cli.command(help="Pipeline completo: unpack -> injetores -> pack.")
@click.option(
    "--mtz-base",
    type=click.Path(exists=True, path_type=Path),
    default=Path("base_mtz/Base_HyperOS3_Limpa.mtz"),
    show_default=True,
    help="Arquivo .mtz base aberto.",
)
@click.option(
    "--saida",
    type=click.Path(path_type=Path),
    default=Path("output/Dracula_HyperOS3.mtz"),
    show_default=True,
    help="Destino do .mtz final.",
)
@click.option(
    "--work",
    type=click.Path(path_type=Path),
    default=Path("work/dracula_build"),
    show_default=True,
    help="Diretorio de trabalho temporario.",
)
@click.option(
    "--paleta",
    type=click.Path(exists=True, path_type=Path),
    default=Path("dracula_palette.json"),
    show_default=True,
)
@click.option(
    "--icones",
    type=click.Path(path_type=Path),
    default=Path("incoming_assets/icons_app"),
    show_default=True,
    help="Pasta com PNGs portados do Dracula_OS-Theme.",
)
@click.option(
    "--boot-gif",
    type=click.Path(path_type=Path),
    default=None,
    help="GIF para gerar bootanimation.zip (opcional).",
)
@click.option("--no-liquid-glass", is_flag=True, help="Desabilita alpha 0xCC.")
@click.option("--dry-run", is_flag=True, help="Nao grava o .mtz final.")
def build(
    mtz_base: Path,
    saida: Path,
    work: Path,
    paleta: Path,
    icones: Path,
    boot_gif: Path | None,
    no_liquid_glass: bool,
    dry_run: bool,
) -> None:
    if work.exists():
        shutil.rmtree(work)
    saida.parent.mkdir(parents=True, exist_ok=True)

    console.print(
        Panel.fit(
            f"[bold magenta]Base[/]: {mtz_base}\n"
            f"[bold cyan]Paleta[/]: {paleta}\n"
            f"[bold green]Saida[/]: {saida if not dry_run else '[dry-run, nao grava]'}",
            title="Dracula_Hyper-OS3 build",
            border_style="magenta",
        )
    )

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TimeElapsedColumn(),
        console=console,
    ) as prog:
        etapas = prog.add_task("Pipeline", total=5)

        prog.update(etapas, description="[1/5] Descompactando base...")
        descompactar(mtz_base, work)
        prog.advance(etapas)

        prog.update(etapas, description="[2/5] Injetando SystemUI (Liquid Glass)...")
        sysui = systemui_patcher.aplicar(
            work, paleta_json=paleta, liquid_glass=not no_liquid_glass
        )
        prog.advance(etapas)

        prog.update(etapas, description="[3/5] Substituindo icones...")
        home_mod = miui_home_patcher.aplicar(work, icones_dir=icones)
        prog.advance(etapas)

        prog.update(etapas, description="[4/5] Injetando lockscreen...")
        lock = lockscreen_patcher.aplicar(work, paleta_json=paleta)
        prog.advance(etapas)

        if boot_gif and boot_gif.is_file():
            prog.update(etapas, description="[5/5] Gerando bootanimation...")
            bootzip = work / "bootanimation.zip"
            boot_generator.gerar_bootanimation(boot_gif, bootzip)
        else:
            prog.update(etapas, description="[5/5] (sem boot GIF)")
        prog.advance(etapas)

    tabela = Table(title="Resumo da injecao", show_header=True, header_style="bold magenta")
    tabela.add_column("Modulo", style="cyan")
    tabela.add_column("Arquivos alterados", justify="right", style="green")
    tabela.add_row("SystemUI + Liquid Glass", str(len(sysui)))
    tabela.add_row("Icones (todas densidades)", str(len(home_mod)))
    tabela.add_row("Lockscreen", str(len(lock)))
    console.print(tabela)

    if dry_run:
        console.print("[yellow]dry-run ativo; .mtz final NAO foi gerado.[/]")
        return

    empacotar(work, saida)
    tamanho_mb = saida.stat().st_size / (1024 * 1024)
    console.print(
        f"[bold green][OK][/] Tema Dracula gerado: "
        f"[underline]{saida}[/] ({tamanho_mb:.2f} MB)"
    )


@cli.command(help="Inspeciona estrutura interna de um .mtz.")
@click.argument("mtz", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--saida",
    type=click.Path(path_type=Path),
    default=Path("docs/MTZ_SPEC.md"),
    show_default=True,
)
def dissect(mtz: Path, saida: Path) -> None:
    resultado = subprocess.run(
        ["python3", "scripts/dissecar_mtz.py", str(mtz), str(saida)],
        capture_output=True,
        text=True,
    )
    if resultado.returncode != 0:
        console.print(f"[red]Erro:[/] {resultado.stderr}")
        sys.exit(resultado.returncode)
    console.print(f"[green]Relatorio:[/] {saida}")
    console.print(resultado.stdout)


@cli.command("baixar-base", help="Baixa tema HyperOS 3 aberto para usar como base.")
@click.option("--so-hyper-glass", is_flag=True, help="Baixa apenas o Hyper Glass.")
def baixar_base(so_hyper_glass: bool) -> None:
    args = ["python3", "scripts/baixar_temas_hyperos.py"]
    if so_hyper_glass:
        args.append("--so-hyper-glass")
    resultado = subprocess.run(args)
    sys.exit(resultado.returncode)


@cli.command(help="Compara dois .mtz estruturalmente (arquivos, tamanhos, SHA256).")
@click.argument("mtz_a", type=click.Path(exists=True, path_type=Path))
@click.argument("mtz_b", type=click.Path(exists=True, path_type=Path))
def diff(mtz_a: Path, mtz_b: Path) -> None:
    def inventario(mtz: Path) -> dict[str, tuple[int, str]]:
        with zipfile.ZipFile(mtz, "r") as zf:
            return {
                info.filename: (info.file_size, f"{info.CRC:08x}")
                for info in zf.infolist()
            }

    a = inventario(mtz_a)
    b = inventario(mtz_b)
    so_a = sorted(set(a) - set(b))
    so_b = sorted(set(b) - set(a))
    em_ambos = sorted(set(a) & set(b))
    alterados = [n for n in em_ambos if a[n] != b[n]]

    tabela = Table(title=f"Diff: {mtz_a.name}  vs  {mtz_b.name}")
    tabela.add_column("Categoria", style="cyan")
    tabela.add_column("Qtd", justify="right", style="green")
    tabela.add_row("Apenas em A", str(len(so_a)))
    tabela.add_row("Apenas em B", str(len(so_b)))
    tabela.add_row("Em ambos", str(len(em_ambos)))
    tabela.add_row("Alterados", str(len(alterados)))
    console.print(tabela)

    if alterados:
        sub = Table(title="Alterados (primeiros 15)", show_header=True)
        sub.add_column("Arquivo", style="yellow")
        sub.add_column("Tam A", justify="right")
        sub.add_column("Tam B", justify="right")
        sub.add_column("CRC A", style="dim")
        sub.add_column("CRC B", style="dim")
        for n in alterados[:15]:
            ta, ca = a[n]
            tb, cb = b[n]
            sub.add_row(n, str(ta), str(tb), ca, cb)
        console.print(sub)


@cli.command(help="Envia um .mtz para /sdcard/Themes/ via ADB (dispositivo ou emulador).")
@click.argument("mtz", type=click.Path(exists=True, path_type=Path))
def apply(mtz: Path) -> None:
    check = subprocess.run(["adb", "devices"], capture_output=True, text=True)
    if "device" not in check.stdout.split("\n", 1)[1] if check.stdout else "":
        console.print("[yellow]Nenhum dispositivo ADB conectado.[/]")
        console.print(
            "Opcoes:\n"
            "  1. Conecte um Xiaomi via USB com depuracao USB.\n"
            "  2. Inicie o emulador: "
            "[cyan]$ANDROID_HOME/emulator/emulator -avd dracula_hyperos3_test[/]"
        )
        sys.exit(1)

    destino = f"/sdcard/Themes/{mtz.name}"
    subprocess.run(["adb", "shell", "mkdir", "-p", "/sdcard/Themes"])
    resultado = subprocess.run(
        ["adb", "push", str(mtz), destino], capture_output=True, text=True
    )
    if resultado.returncode != 0:
        console.print(f"[red]Falha no push:[/] {resultado.stderr}")
        sys.exit(resultado.returncode)
    console.print(f"[green][OK][/] Enviado para {destino}")
    console.print(
        "No dispositivo: abra Personalizacao -> Temas -> Meus temas -> "
        "selecione o arquivo -> Aplicar."
    )


@cli.command(help="Abre o mockup HTML Dracula (launcher generico) no navegador.")
def preview() -> None:
    mockup = Path("output/mockup.html")
    if not mockup.is_file():
        console.print("[yellow]Gerando mockup antes de abrir...[/]")
        subprocess.run(["python3", "scripts/gerar_mockup_html.py"], check=True)
    subprocess.Popen(["xdg-open", str(mockup)])
    console.print(f"[green]Abrindo[/] {mockup}")


@cli.command(
    "preview-mtz",
    help="Gera preview HTML de um .mtz real (cores extraidas, wallpapers, icones).",
)
@click.argument("mtz", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--saida",
    type=click.Path(path_type=Path),
    default=Path("output/preview_mtz.html"),
    show_default=True,
)
@click.option("--abrir/--no-abrir", default=True, help="Abre no navegador.")
def preview_mtz(mtz: Path, saida: Path, abrir: bool) -> None:
    resultado = subprocess.run(
        ["python3", "scripts/gerar_preview_mtz.py", str(mtz), "--saida", str(saida)],
        capture_output=True,
        text=True,
    )
    if resultado.returncode != 0:
        console.print(f"[red]Erro:[/] {resultado.stderr}")
        sys.exit(resultado.returncode)
    console.print(f"[green]Preview gerado:[/] {saida}")
    if abrir:
        subprocess.Popen(["xdg-open", str(saida)])
        console.print("[cyan]Abrindo no navegador...[/]")


@cli.command("portar-icones", help="Copia PNGs do Dracula_OS-Theme (Linux) para o projeto.")
def portar_icones() -> None:
    script = Path("scripts/portar_icones_do_linux.py")
    if not script.is_file():
        console.print(
            "[yellow]Script ainda nao implementado (pendente de HYP-3).[/]"
        )
        console.print(
            "Veja [cyan]sprints/SPRINT-HYP-3-portar-icones.md[/] para detalhes."
        )
        sys.exit(1)
    resultado = subprocess.run(["python3", str(script)])
    sys.exit(resultado.returncode)


@cli.command(help="Mostra SHA256 e metadata de um .mtz.")
@click.argument("mtz", type=click.Path(exists=True, path_type=Path))
def info(mtz: Path) -> None:
    h = hashlib.sha256(mtz.read_bytes()).hexdigest()
    tamanho = mtz.stat().st_size
    with zipfile.ZipFile(mtz, "r") as zf:
        total = len(zf.infolist())
        stored = sum(1 for i in zf.infolist() if i.compress_type == zipfile.ZIP_STORED)

    tabela = Table(title=f"Metadata: {mtz.name}", show_header=False)
    tabela.add_column("Campo", style="cyan", no_wrap=True)
    tabela.add_column("Valor", style="green")
    tabela.add_row("Caminho", str(mtz))
    tabela.add_row("Tamanho", f"{tamanho:,} bytes ({tamanho / 1024 / 1024:.2f} MB)")
    tabela.add_row("SHA256", h)
    tabela.add_row("Entradas ZIP", str(total))
    tabela.add_row("STORED", f"{stored}/{total}")
    console.print(tabela)


def main() -> None:
    cli(obj={})


if __name__ == "__main__":
    main()


# "Forja-te e vai." -- se faz o caminho caminhando.
