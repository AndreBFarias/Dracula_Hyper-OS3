# Mapa de pacotes: Linux reverse-DNS → Android package

Tabela canônica de mapeamento entre nomes de ícones do `Dracula_OS-Theme` (Linux, formato `<nome>.png` ou reverse-DNS flatpak `org.gnome.<app>.png`) e os nomes de package Android equivalentes usados pelo HyperOS em `icons/res/drawable-*/<package>.png`.

Usado por `scripts/portar_icones_do_linux.py` para copiar PNGs de `~/Desenvolvimento/Dracula_OS-Theme/dist/icons/Dracula-Icones/256x256/apps/<linux>` para `incoming_assets/icons_app/<android>.png`.

Formato: uma linha por mapeamento, `linux_nome → android_package`. Comentários com `#`.

## Apps universais

```
# Browsers
chrome                         → com.android.chrome
firefox                        → org.mozilla.firefox
opera                          → com.opera.browser
com.microsoft.Edge             → com.microsoft.emmx

# Comunicação
whatsapp                       → com.whatsapp
telegram                       → org.telegram.messenger
com.rtosta.zapzap              → com.whatsapp.w4b
discord                        → com.discord
slack                          → com.Slack

# Social / Streaming
spotify                        → com.spotify.music
com.spotify.Client             → com.spotify.music
youtube                        → com.google.android.youtube
instagram                      → com.instagram.android
netflix                        → com.netflix.mediaclient
vlc                            → org.videolan.vlc

# Google
gmail                          → com.google.android.gm
google-maps                    → com.google.android.apps.maps
google-drive                   → com.google.android.apps.docs
google-photos                  → com.google.android.apps.photos
google-calendar                → com.google.android.calendar
```

## Apps MIUI / HyperOS stock

```
# Sistema
settings                       → com.android.settings.Settings
settings                       → com.android.settings
phone                          → com.android.dialer
phone                          → com.android.phone
contacts                       → com.android.contacts
messaging                      → com.android.mms
messaging                      → com.android.messaging
clock                          → com.android.deskclock
clock                          → com.miui.clock
calculator                     → com.miui.calculator
calendar                       → com.android.calendar
camera                         → com.android.camera
gallery                        → com.miui.gallery
gallery                        → com.android.gallery3d
email                          → com.android.email

# Gerenciamento
files                          → com.mi.android.globalFileexplorer
files                          → com.android.fileexplorer
file-manager                   → com.mi.android.globalFileexplorer

# Utilitários MIUI
notes                          → com.miui.notes
weather                        → com.miui.weather2
music                          → com.miui.player
play-store                     → com.android.vending
```

## Apps Dracula-OS-Theme específicos (Linux)

Ícones dos ícones do próprio ecossistema Dracula — podem ser usados como fallback de fallback quando o pacote Android não tem correspondente direto.

```
# Já no catalog.json do Dracula_OS-Theme
air-hockey                     → com.miui.games.airhockey
alien                          → (backlog)
```

## Como adicionar novos mapeamentos

1. Ver os ícones Dracula disponíveis: `ls ~/Desenvolvimento/Dracula_OS-Theme/dist/icons/Dracula-Icones/256x256/apps/`
2. Ver os pacotes Android instalados no tema base: `python3 -m src.cli_main dissect base_mtz/Base_HyperOS3_Limpa.mtz` e olhar `icons/res/drawable-xxhdpi/`
3. Adicionar linha neste arquivo na seção apropriada
4. Rodar `python3 scripts/portar_icones_do_linux.py` para atualizar `incoming_assets/icons_app/`

## Regras

- **Um ícone Dracula pode mapear para múltiplos pacotes Android.** Mapeamento é `N:M`. Ex.: `settings` serve tanto para `com.android.settings.Settings` quanto `com.android.settings` — duas linhas distintas.
- **Preferência por nomes mais específicos primeiro.** Se houver ambiguidade, o último mapeamento na lista vence (lógica de override).
- **Nunca editar o PNG direto neste projeto.** Sempre a fonte é `Dracula_OS-Theme`. Se um ícone precisa de máscara circular ou redimensionamento, o script faz on-the-fly.
