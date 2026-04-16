#!/usr/bin/env bash
# Aplica um .mtz no emulador Android rodando e captura screenshot.
#
# Uso: bash scripts/emulador/aplicar_tema.sh caminho/para/tema.mtz

set -euo pipefail

ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/sdk}"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"

if [[ $# -lt 1 ]]; then
    echo "Uso: $0 <arquivo.mtz>" >&2
    exit 2
fi

MTZ="$1"
if [[ ! -f "$MTZ" ]]; then
    echo "ERRO: arquivo $MTZ nao encontrado" >&2
    exit 1
fi

NOME_MTZ=$(basename "$MTZ")
OUTPUT_DIR="output/emulador"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
SCREENSHOT="$OUTPUT_DIR/${TIMESTAMP}_${NOME_MTZ%.mtz}.png"

log() { echo "[aplicar-tema] $*"; }

verificar_emulador() {
    if ! adb devices | grep -q "emulator.*device$"; then
        echo "ERRO: nenhum emulador rodando" >&2
        exit 1
    fi
}

push_tema() {
    log "Pushing $MTZ para /sdcard/Themes/"
    adb shell mkdir -p /sdcard/Themes
    adb push "$MTZ" "/sdcard/Themes/$NOME_MTZ" >/dev/null
    log "Push concluido"
}

abrir_no_tester() {
    log "Abrindo MTZ Tester com $NOME_MTZ..."
    adb shell am start \
        -a android.intent.action.VIEW \
        -d "file:///sdcard/Themes/$NOME_MTZ" \
        -t "application/zip" \
        -n com.arteneta.miuithemetester/.MainActivity 2>/dev/null || \
    adb shell am start -n com.arteneta.miuithemetester/.MainActivity
    sleep 3
}

capturar_screenshot() {
    mkdir -p "$OUTPUT_DIR"
    log "Capturando screenshot em $SCREENSHOT..."
    adb shell screencap -p /sdcard/screen.png
    adb pull /sdcard/screen.png "$SCREENSHOT" >/dev/null
    adb shell rm /sdcard/screen.png
    log "Screenshot salvo: $SCREENSHOT"
}

main() {
    verificar_emulador
    push_tema
    abrir_no_tester
    capturar_screenshot
    log "Concluido. Abra o screenshot para validar visualmente:"
    echo "  $SCREENSHOT"
}

main "$@"

# "Oculi plus vident quam oculus." -- varios olhos veem mais que um so.
