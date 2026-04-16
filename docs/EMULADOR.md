# Validação de temas `.mtz` via emulador Android

Este fluxo permite validar a estrutura de um `.mtz` gerado pelo builder sem precisar de um dispositivo Xiaomi físico. **Limitação**: o emulador roda Android padrão (AOSP/Google), não HyperOS — valida ~80% do comportamento (estrutura do pacote, aplicação de ícones, paleta XML). Comportamento específico do HyperOS (Liquid Glass no systemui, lockscreen dinâmico MIUI) requer dispositivo real.

## Dependências

- Java 17 ou superior
- `curl`, `unzip`
- `adb` (já disponível no Ubuntu via `android-tools-adb`)
- ~5 GB livres em disco para SDK + imagem de sistema

## Setup inicial (uma vez)

```bash
bash scripts/emulador/setup_avd.sh
```

O script:

1. Baixa `commandlinetools-linux` (~180 MB) em `~/Android/sdk/cmdline-tools/latest/`.
2. Aceita licenças do SDK (automático, sem interação).
3. Instala `platform-tools`, `emulator`, `platforms;android-34`, `system-images;android-34;google_apis;x86_64`.
4. Cria AVD `dracula_hyperos3_test` (Pixel 7, API 34).

Ao final, adicione ao `~/.bashrc` / `~/.zshrc`:

```bash
export ANDROID_HOME="$HOME/Android/sdk"
export PATH="$ANDROID_HOME/cmdline-tools/latest/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
```

## APK do MTZ Tester

O app `com.arteneta.miuithemetester` não é distribuído via repositórios automatizados (Google Play exige conta + dispositivo). Baixe manualmente:

- [APKMirror](https://www.apkmirror.com/apk/arteneta/miui-theme-tester/)
- Salve em `scripts/emulador/mtz_tester.apk`

Depois:

```bash
# Iniciar emulador (terminal separado, mantem aberto)
$ANDROID_HOME/emulator/emulator -avd dracula_hyperos3_test &

# Instalar o APK
bash scripts/emulador/instalar_mtz_tester.sh
```

## Fluxo de teste de um `.mtz`

```bash
bash scripts/emulador/aplicar_tema.sh base_mtz/Base_HyperOS3_Limpa.mtz
```

O script:

1. Verifica que o emulador está rodando (`adb devices`).
2. Faz `adb push` do `.mtz` para `/sdcard/Themes/`.
3. Abre o MTZ Tester com intent apontando para o arquivo.
4. Aguarda 3 segundos e faz `adb shell screencap`.
5. Salva screenshot em `output/emulador/<timestamp>_<nome>.png`.

Abra o screenshot para inspeção visual.

## O que validar

Com o `.mtz` aplicado via MTZ Tester, verificar:

- **Paleta**: cores Dracula presentes na interface (background #282a36, acento #bd93f9).
- **Ícones**: PNGs portados do Dracula_OS-Theme renderizam no launcher.
- **SystemUI**: painéis com transparência (alpha ARGB `0xCC`).
- **Estrutura**: sem crashes do tester ao abrir o pacote.

## Limitações conhecidas

| Limitação | Mitigação |
|---|---|
| Emulador não é HyperOS — não tem Theme Manager MIUI | MTZ Tester simula o comportamento principal |
| Animação de boot (`bootanimation.zip`) não é testada no emulador | Validar em dispositivo físico (HYP-7) |
| Lockscreen dinâmico MIUI não existe no Android padrão | Idem |
| Intent hooks de bypass DRM não se aplicam aqui (sem DRM) | Documentado em `CONTEXTO.md` para HYP-7 |

## Rota alternativa — Waydroid

Waydroid roda Android em containers LXC no Linux. Mais leve que AVD, mas configuração mais manual. Não coberto por scripts deste projeto. Vale considerar se o AVD for pesado demais para a máquina de desenvolvimento.

## Troubleshooting

### `sdkmanager: command not found`

Exporte o PATH corretamente ou rode `setup_avd.sh` de novo — ele é idempotente.

### Emulador não inicia (`KVM not available`)

```bash
sudo usermod -aG kvm $USER
newgrp kvm
```

Reinicie o terminal após isso.

### `adb devices` vazio mesmo com emulador aberto

```bash
adb kill-server && adb start-server && adb devices
```

### AVD lento

Use `-gpu host` no emulador:

```bash
$ANDROID_HOME/emulator/emulator -avd dracula_hyperos3_test -gpu host
```
