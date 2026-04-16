#!/usr/bin/env bash
# Instala o APK do MTZ Tester no emulador Android para validar .mtz.
#
# Fontes possiveis (em ordem de preferencia):
#   1. APKMirror (manual download, URL configuravel)
#   2. URL customizada via variavel MTZ_TESTER_APK
#
# O pacote alvo e com.arteneta.miuithemetester; o APK nao esta disponivel em
# repositorios publicos automatizados (Google Play exige conta + dispositivo).
#
# Uso:
#   MTZ_TESTER_APK=/caminho/para/apk.apk bash scripts/emulador/instalar_mtz_tester.sh
#   (ou baixar manualmente e salvar em scripts/emulador/mtz_tester.apk)

set -euo pipefail

ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/sdk}"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"

APK_PADRAO="$(dirname "$0")/mtz_tester.apk"
APK="${MTZ_TESTER_APK:-$APK_PADRAO}"

log() { echo "[instalar-mtz-tester] $*"; }

verificar_emulador_rodando() {
    if ! adb devices | grep -q "emulator.*device$"; then
        echo "ERRO: nenhum emulador rodando. Inicie com:" >&2
        echo "  \$ANDROID_HOME/emulator/emulator -avd dracula_hyperos3_test" >&2
        exit 1
    fi
}

verificar_apk() {
    if [[ ! -f "$APK" ]]; then
        cat <<EOF >&2
ERRO: APK nao encontrado em $APK

Opcoes:
  1. Baixar manualmente de https://www.apkmirror.com/apk/arteneta/miui-theme-tester/
     e salvar em $APK_PADRAO
  2. Exportar variavel: MTZ_TESTER_APK=/caminho/customizado.apk

Uma vez baixado, execute este script novamente.
EOF
        exit 1
    fi
}

instalar() {
    log "Instalando $APK no emulador..."
    adb install -r "$APK"
    log "APK instalado"
}

main() {
    verificar_emulador_rodando
    verificar_apk
    instalar
}

main "$@"

# "Una hirundo non facit ver." -- uma andorinha so nao faz verao.
