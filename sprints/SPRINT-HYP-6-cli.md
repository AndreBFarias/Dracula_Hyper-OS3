# SPRINT HYP-6 — CLI Rich + Click

**Status**: Pendente
**Prioridade**: Média
**Estimativa**: 3-4 horas
**Depende de**: HYP-4, HYP-5

---

## Contexto

Os módulos `src/core/` e `src/injectors/` são chamáveis diretamente via Python, mas o fluxo típico (dissecar → portar ícones → injetar → empacotar) envolve 5-7 chamadas encadeadas. Uma CLI unifica esses passos em subcomandos legíveis com feedback visual bonito (Rich).

Esta sprint entrega a porta de entrada para usuários que clonam o repositório.

## Escopo

1. `src/cli_main.py` — CLI Click com subcomandos e feedback Rich.
2. Subcomandos:
   - `build` — pipeline completo (unpack → injetores → pack).
   - `dissect <mtz>` — chama `scripts/dissecar_mtz.py`.
   - `portar-icones` — chama `scripts/portar_icones_do_linux.py`.
   - `diff <mtz_base> <mtz_gerado>` — diff estrutural entre dois MTZs.
   - `apply <mtz>` — push ao dispositivo via ADB, se detectado.
   - `preview` — abre mockup HTML no navegador (`xdg-open output/mockup.html`).
3. `scripts/build.sh` — wrapper shell que cria venv se ausente, instala deps, chama `python3 -m src.cli_main`.

## Pré-requisitos

- HYP-4 concluída (core disponível).
- HYP-5 concluída (injetores disponíveis).
- `rich` e `click` em `requirements.txt` (já está).

## Entregas

### `src/cli_main.py`

```python
import click
from rich.console import Console
from rich.progress import Progress

console = Console()

@click.group()
def cli():
    """Dracula_Hyper-OS3 — Builder de temas HyperOS 3."""
    pass

@cli.command()
@click.option("--mtz-base", default="base_mtz/Jiyan_Minimal_Base.mtz")
@click.option("--saida", default="output/Dracula_HyperOS3.mtz")
@click.option("--dry-run", is_flag=True)
def build(mtz_base, saida, dry_run):
    """Pipeline completo: unpack → injetores → pack."""
    with Progress() as prog:
        task = prog.add_task("Descompactando...", total=None)
        # ...
        prog.update(task, description="Aplicando SystemUI...")
        # ...
    console.print(f"[green]OK[/] Tema gerado em {saida}")

@cli.command()
@click.argument("mtz")
def dissect(mtz):
    """Inspeciona estrutura interna do .mtz."""
    import subprocess
    subprocess.run(["python3", "scripts/dissecar_mtz.py", mtz, "docs/MTZ_SPEC.md"])

# ... outros subcomandos
```

### `scripts/build.sh`

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ ! -d venv ]]; then
    python3 -m venv venv
    . venv/bin/activate
    pip install -q -r requirements.txt
else
    . venv/bin/activate
fi
python3 -m src.cli_main "$@"
```

### Help bonito

```
$ python3 -m src.cli_main --help
Usage: python -m src.cli_main [OPTIONS] COMMAND [ARGS]...

  Dracula_Hyper-OS3 — Builder de temas HyperOS 3.

Commands:
  apply           Envia o .mtz para o dispositivo via ADB.
  build           Pipeline completo: unpack → injetores → pack.
  diff            Compara dois .mtz estruturalmente.
  dissect         Inspeciona estrutura interna de um .mtz.
  portar-icones   Copia ícones do Dracula_OS-Theme.
  preview         Abre mockup HTML no navegador.
```

## Verificação

- `python3 -m src.cli_main --help` lista os 6 subcomandos com descrições.
- `python3 -m src.cli_main build --dry-run` executa sem gravar arquivo final e imprime log dos passos.
- `./scripts/build.sh build` funciona a partir do zero (sem venv pré-existente).
- Output tem cores, progress bars e tabelas (Rich aplicado corretamente).

## Riscos e mitigações

| Risco | Mitigação |
|---|---|
| Click e Rich terem conflitos de terminal | Usar `console.print` em vez de `print()`; testar em tmux/ssh |
| ADB não detectado em `apply` | Fallback: imprimir instruções manuais |
| Usuários confundirem `build` com `make` | Documentar claramente no README que `build` gera `.mtz`, não binário |

## Referências

- Click docs — subcomandos com `@click.group()`.
- Rich docs — `Progress`, `Table`, `Console`.
- `src/cli_main.py` do Conversor-Video-Para-ASCII como template de estilo.
