#!/usr/bin/env bash
# Baixa e instala o MIUI New Theme Editor oficial Xiaomi via Wine.
# Fonte: https://zhuti.designer.intl.xiaomi.com/tutorial/guide/
#
# Uso: bash scripts/baixar_theme_editor.sh

set -euo pipefail

DESTINO="${DESTINO:-$HOME/.local/share/miui-theme-editor}"
URL_TUTORIAL="https://zhuti.designer.intl.xiaomi.com/tutorial/guide/"

log() { echo "[theme-editor] $*"; }

verificar_wine() {
    if ! command -v wine >/dev/null 2>&1; then
        cat <<EOF >&2
ERRO: Wine nao instalado.

Instale com:
    sudo apt update && sudo apt install -y wine winetricks

Ou via distro package manager correspondente. Depois rode este script novamente.
EOF
        exit 1
    fi
    log "Wine: $(wine --version)"
}

baixar_editor() {
    mkdir -p "$DESTINO"
    if [[ -f "$DESTINO/MIUINewThemeEditor.exe" ]]; then
        log "Editor ja instalado em $DESTINO"
        return
    fi
    log "URL do tutorial: $URL_TUTORIAL"
    log "AVISO: a URL de download muda. Acesse o tutorial e baixe manualmente o zip para $DESTINO"
    log "Apos baixar, extraia o conteudo em $DESTINO (deve conter MIUINewThemeEditor.exe)"
    log "Depois rode este script novamente para lancar o editor via Wine."
    if [[ ! -d "$DESTINO" ]]; then
        exit 1
    fi
    if ! ls "$DESTINO"/*.exe >/dev/null 2>&1; then
        log "Nenhum .exe encontrado em $DESTINO. Download manual necessario."
        exit 1
    fi
}

lancar() {
    local exe
    exe=$(ls "$DESTINO"/MIUINewThemeEditor.exe 2>/dev/null || ls "$DESTINO"/*.exe | head -1)
    if [[ -z "$exe" ]]; then
        log "Executavel nao encontrado em $DESTINO"
        exit 1
    fi
    log "Lancando $exe via Wine..."
    log "Apos criar um tema vazio no editor, exporte para base_mtz/candidatos/template_xiaomi.mtz"
    cd "$DESTINO"
    wine "$exe"
}

main() {
    verificar_wine
    baixar_editor
    lancar
}

main "$@"

# "Qui quaerit, invenit." -- quem busca, encontra.
