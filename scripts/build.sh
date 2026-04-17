#!/usr/bin/env bash
# Wrapper do builder Dracula_Hyper-OS3.
# Cria venv em .venv/ se ausente, instala dependencias e chama a CLI.
# Uso:
#   ./scripts/build.sh --setup        (apenas instala)
#   ./scripts/build.sh build          (pipeline completo)
#   ./scripts/build.sh dissect <mtz>
#   ./scripts/build.sh --help

set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."

VENV=".venv"
PY="${PYTHON:-python3}"

log() { printf '[build] %s\n' "$*"; }

preparar_venv() {
    if [[ ! -d "$VENV" ]]; then
        log "Criando venv em $VENV..."
        "$PY" -m venv "$VENV"
    fi
    # shellcheck disable=SC1091
    source "$VENV/bin/activate"
    if [[ ! -f "$VENV/.installed" || "requirements.txt" -nt "$VENV/.installed" ]]; then
        log "Instalando dependencias..."
        pip install -q --upgrade pip
        pip install -q -r requirements.txt
        touch "$VENV/.installed"
    fi
}

if [[ $# -ge 1 && "$1" == "--setup" ]]; then
    preparar_venv
    log "Setup concluido. Ative com: source $VENV/bin/activate"
    exit 0
fi

preparar_venv
exec python3 -m src.cli_main "$@"
