# MTZ_SPEC — Estrutura interna do arquivo HyperOS

**Arquivo**: `Jiyan_Minimal_Base.mtz`
**Tamanho**: 12.4 MB
**SHA256**: `9290cf7f5658615c67917706ae8ef4c8c297fb9049e04b84022fcd6d8c1b1bfb`
**Arquivos no nivel 1**: 22
**ZIPs aninhados (nivel 2)**: 0
**Erros de leitura**: 23

## Primeiro nivel — arquivos diretos do .mtz

| Nome | Tipo | Tamanho | Arquivos internos |
|---|---|---:|---:|
| `clock_2x4` | erro | 49.3 KB | erro leitura |
| `description.xml` | erro | 875.0 B | erro leitura |
| `wallpaper/default_lock_wallpaper.jpg` | erro | 87.5 KB | erro leitura |
| `wallpaper/default_wallpaper.jpg` | erro | 50.3 KB | erro leitura |
| `icons` | erro | 9.6 MB | erro leitura |
| `miui.systemui.plugin` | erro | 1.5 MB | erro leitura |
| `com.android.contacts` | erro | 455.9 KB | erro leitura |
| `com.android.contacts.contacts` | erro | 415.4 KB | erro leitura |
| `com.android.incallui` | erro | 604.3 KB | erro leitura |
| `com.android.systemui` | erro | 1.5 MB | erro leitura |
| `com.miui.home` | erro | 136.6 KB | erro leitura |
| `lockscreen` | erro | 1.3 MB | erro leitura |
| `preview/en_US_contact_0.jpg` | erro | 198.0 KB | erro leitura |
| `preview/en_US_icons_0.jpg` | erro | 220.3 KB | erro leitura |
| `preview/en_US_icons_4x3_0.jpg` | erro | 62.4 KB | erro leitura |
| `preview/en_US_launcher_0.jpg` | erro | 166.6 KB | erro leitura |
| `preview/en_US_statusbar_1.jpg` | erro | 287.7 KB | erro leitura |
| `preview/en_US_icons_2x3_0.jpg` | erro | 36.9 KB | erro leitura |
| `preview/en_US_statusbar_0.jpg` | erro | 151.5 KB | erro leitura |
| `preview/en_US_lockscreen_0.jpg` | erro | 128.8 KB | erro leitura |
| `preview/en_US_launcher_1.jpg` | erro | 261.7 KB | erro leitura |
| `preview/en_US_icons_1.jpg` | erro | 213.5 KB | erro leitura |

## Segundo nivel — conteudo dos ZIPs aninhados

## Alvos candidatos para injecao Dracula

Resumo dos arquivos XML que contem cores (hex ou ARGB) — potenciais candidatos a substituicao de paleta:

Nenhum XML com cores detectado.

## Erros de leitura

- `unzip falhou: error [base_mtz/Jiyan_Minimal_Base.mtz]:  missing 1008 bytes in zipfile
  (attempting to process anyway)
error: invalid zip file with overlapped components (possible zip bomb)
`
- `clock_2x4: nao extraido`
- `description.xml: nao extraido`
- `wallpaper/default_lock_wallpaper.jpg: nao extraido`
- `wallpaper/default_wallpaper.jpg: nao extraido`
- `icons: nao extraido`
- `miui.systemui.plugin: nao extraido`
- `com.android.contacts: nao extraido`
- `com.android.contacts.contacts: nao extraido`
- `com.android.incallui: nao extraido`
- `com.android.systemui: nao extraido`
- `com.miui.home: nao extraido`
- `lockscreen: nao extraido`
- `preview/en_US_contact_0.jpg: nao extraido`
- `preview/en_US_icons_0.jpg: nao extraido`
- `preview/en_US_icons_4x3_0.jpg: nao extraido`
- `preview/en_US_launcher_0.jpg: nao extraido`
- `preview/en_US_statusbar_1.jpg: nao extraido`
- `preview/en_US_icons_2x3_0.jpg: nao extraido`
- `preview/en_US_statusbar_0.jpg: nao extraido`

---

*Relatorio gerado por `scripts/dissecar_mtz.py`*
