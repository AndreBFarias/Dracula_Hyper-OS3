#!/usr/bin/env bash
# Instala Android cmdline-tools, SDK, imagem de sistema e cria AVD para teste de temas .mtz.
# Idempotente: pode ser executado multiplas vezes sem efeito colateral.
#
# Requisitos: java (openjdk-17 ou superior), curl, unzip, ~5 GB livres em disco.
# Uso: bash scripts/emulador/setup_avd.sh

set -euo pipefail

ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/sdk}"
CMDLINE_VERSION="14742923"
CMDLINE_ZIP="commandlinetools-linux-${CMDLINE_VERSION}_latest.zip"
CMDLINE_URL="https://dl.google.com/android/repository/${CMDLINE_ZIP}"
API_LEVEL="34"
AVD_NAME="dracula_hyperos3_test"

log() { echo "[setup-avd] $*"; }

verificar_deps() {
    for cmd in java curl unzip; do
        if ! command -v "$cmd" >/dev/null 2>&1; then
            echo "ERRO: $cmd nao encontrado no PATH" >&2
            exit 1
        fi
    done
    if ! java -version 2>&1 | grep -qE "version \"(17|18|19|2[0-9])\."; then
        log "AVISO: Java < 17 detectado; sdkmanager pode falhar"
    fi
}

instalar_cmdline_tools() {
    local destino="$ANDROID_HOME/cmdline-tools/latest"
    if [[ -x "$destino/bin/sdkmanager" ]]; then
        log "cmdline-tools ja instalado em $destino"
        return
    fi
    log "Baixando $CMDLINE_ZIP (~180 MB)..."
    local tmp
    tmp=$(mktemp -d)
    curl -L -o "$tmp/$CMDLINE_ZIP" "$CMDLINE_URL"
    unzip -q "$tmp/$CMDLINE_ZIP" -d "$tmp/extracted"
    mkdir -p "$ANDROID_HOME/cmdline-tools"
    mv "$tmp/extracted/cmdline-tools" "$destino"
    rm -rf "$tmp"
    log "cmdline-tools instalado em $destino"
}

aceitar_licencas_e_instalar_pacotes() {
    export ANDROID_HOME
    export PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
    log "Aceitando licencas..."
    yes | sdkmanager --licenses >/dev/null 2>&1 || true
    log "Instalando platform-tools, emulator, platforms, system-image (API ${API_LEVEL})..."
    sdkmanager \
        "platform-tools" \
        "emulator" \
        "platforms;android-${API_LEVEL}" \
        "system-images;android-${API_LEVEL};google_apis;x86_64"
}

criar_avd() {
    export PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
    if avdmanager list avd | grep -q "Name: $AVD_NAME"; then
        log "AVD $AVD_NAME ja existe"
        return
    fi
    log "Criando AVD $AVD_NAME..."
    echo "no" | avdmanager create avd \
        -n "$AVD_NAME" \
        -k "system-images;android-${API_LEVEL};google_apis;x86_64" \
        -d "pixel_7"
    log "AVD criado"
}

main() {
    verificar_deps
    instalar_cmdline_tools
    aceitar_licencas_e_instalar_pacotes
    criar_avd
    cat <<EOF

[OK] Setup concluido.

ANDROID_HOME=$ANDROID_HOME
AVD: $AVD_NAME

Adicione ao seu ~/.bashrc ou ~/.zshrc:
    export ANDROID_HOME="$ANDROID_HOME"
    export PATH="\$ANDROID_HOME/cmdline-tools/latest/bin:\$ANDROID_HOME/platform-tools:\$ANDROID_HOME/emulator:\$PATH"

Para iniciar o emulador:
    \$ANDROID_HOME/emulator/emulator -avd $AVD_NAME

Para instalar MTZ Tester:
    bash scripts/emulador/instalar_mtz_tester.sh
EOF
}

main "$@"

# "Festina lente." -- apressa-te lentamente.
