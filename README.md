<div align="center">

[![opensource](https://badges.frapsoft.com/os/v1/open-source.png?v=103)](#)
[![Licença](https://img.shields.io/badge/licenca-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
[![Python](https://img.shields.io/badge/python-3.10+-green.svg)](https://www.python.org/)
[![HyperOS](https://img.shields.io/badge/HyperOS-3-red.svg)](https://hyperos.mi.com/)
[![Android](https://img.shields.io/badge/android-15+-green.svg)](https://www.android.com/)

<div align="center">
<div style="text-align: center;">
  <h1 style="font-size: 2.2em;">Dracula_Hyper-OS3</h1>
  <p><em>Forja de temas Dracula para HyperOS 3 (Xiaomi)</em></p>
</div>
</div>

</div>

---

### Descrição

Builder CLI em Python para construir temas `.mtz` no estilo Dracula para **HyperOS 3** (Xiaomi). Consome um tema base validado (`Jiyan_Minimal_Base.mtz`) como cavalo-de-troia e injeta nele a paleta oficial Dracula, ícones portados do projeto [Dracula_OS-Theme](https://github.com/AndreBFarias/Dracula_OS-Theme) (Linux/GNOME), animações de boot customizadas e um lockscreen dinâmico. Foca em forçar Liquid Glass (alpha ARGB 0xCC), burlar o DRM da Xiaomi e manter sincronia estética com o ecossistema Dracula do desktop.

Projeto em desenvolvimento. v0.1.0 cobre: dissecção do `.mtz`, injeção de paleta XML, substituição de ícones, reempacotamento assinado.

---

### Principais Funcionalidades

| Categoria | Funcionalidade |
|-----------|---------------|
| **Paleta** | Substituição de cores ARGB em `theme_values.xml` pela paleta Dracula oficial |
| **Liquid Glass** | Força alpha `0xCC` em backgrounds de painéis (volume, quick settings) |
| **Ícones de app** | Porte automático dos ícones do Dracula_OS-Theme (Linux) para `com.miui.home/icons/` |
| **Lockscreen** | Edição do `manifest.xml` para bateria dinâmica |
| **Boot animation** | Conversão GIF → `bootanimation.zip` com FPS customizável |
| **SystemUI** | Patch de blur de hardware + transparência forçada |
| **Reempacotamento** | Zip em formato `STORED` (sem compressão — requisito HyperOS) |
| **Diff** | Comparação entre `.mtz` base e gerado |
| **CLI Rich** | Interface colorida com barras de progresso e tabelas |

---

### Arquitetura

```
dracula_hyperos_3/
├── base_mtz/
│   ├── Base_HyperOS3_Limpa.mtz     # base primária (Hyper Glass, 37 arquivos)
│   └── Jiyan_Minimal_Base.mtz      # artefato histórico + regressão do bypass
├── incoming_assets/
│   ├── icons_app/                  # PNGs portados do Dracula_OS-Theme
│   └── ui_elements/
├── dracula_palette.json            # paleta oficial em RGB/ARGB
├── src/
│   ├── cli_main.py                 # Rich + Click
│   ├── core/
│   │   ├── unpack_mtz.py           # zipfile padrão + fallback bypass
│   │   ├── bypass_mtz.py           # parser manual para .mtz protegidos
│   │   ├── pack_and_sign.py        # work/ → output/*.mtz (STORED)
│   │   └── xml_parser.py           # lxml — injeção ARGB
│   └── injectors/
│       ├── systemui_patcher.py     # Liquid Glass hack
│       ├── miui_home_patcher.py    # aplicação de ícones
│       ├── boot_generator.py       # GIF → bootanimation
│       └── lockscreen_patcher.py   # manifest dinâmico
├── tests/                          # pytest — roundtrip + XML parser
├── scripts/
│   ├── dissecar_mtz.py             # inventário do base
│   ├── baixar_temas_hyperos.py     # download candidatos HyperOS 3
│   ├── baixar_theme_editor.sh      # editor oficial Xiaomi via Wine
│   ├── emulador/                   # setup AVD + MTZ Tester
│   ├── portar_icones_do_linux.py   # Dracula_OS-Theme → incoming_assets/
│   └── build.sh                    # wrapper shell
├── output/                         # .mtz gerados (git-ignored)
└── docs/
    ├── ARQUITETURA.md
    ├── BASE_SELECIONADA.md         # proveniência da base atual
    ├── HYPER_GLASS_SPEC.md         # inventário da base atual
    ├── EMULADOR.md                 # setup Android AVD + MTZ Tester
    ├── THEME_EDITOR_OFICIAL.md     # editor Xiaomi via Wine (backup)
    ├── LIQUID_GLASS.md             # DRM bypass + alpha channel
    ├── DRACULA_PALETTE.md
    └── MAPA_ANDROID.md             # Linux reverse-DNS → Android package
```

---

### Instalação

#### Via Script

```bash
git clone https://github.com/AndreBFarias/Dracula_Hyper-OS3.git ~/Desenvolvimento/Dracula_Hyper-OS3
cd ~/Desenvolvimento/Dracula_Hyper-OS3

# Cria venv + instala dependências
./scripts/build.sh --setup

# Dissecar o tema base (uma vez)
python3 scripts/dissecar_mtz.py base_mtz/Jiyan_Minimal_Base.mtz docs/MTZ_SPEC.md

# Portar ícones do Dracula_OS-Theme (opcional)
python3 scripts/portar_icones_do_linux.py

# Build completo
python3 -m src.cli_main build
```

O `.mtz` final será gerado em `output/Dracula_HyperOS3_v<versao>.mtz`.

---

### Requisitos

**Obrigatórios:**
- Python 3.10+
- `pip install -r requirements.txt` (rich, click, lxml, Pillow)

**Opcionais:**
- **ADB** para push direto ao dispositivo
- **Xiaomi Redmi/Mi** com HyperOS 3 (Android 15+) para validação real
- **LSPosed** ou **Magisk** para bypass DRM de assinatura (ver [LIQUID_GLASS.md](docs/LIQUID_GLASS.md))
- **Dracula_OS-Theme** em `~/Desenvolvimento/` para portar ícones

---

### Instalação do tema no dispositivo

1. Conectar o Xiaomi via USB com depuração ativada
2. `adb push output/Dracula_HyperOS3_v0.1.0.mtz /sdcard/Themes/`
3. Abrir MIUI Theme Editor (Personalização → Temas → Meus temas)
4. Selecionar o arquivo e aplicar

Se o HyperOS recusar por assinatura:
- Seguir guia em [docs/LIQUID_GLASS.md](docs/LIQUID_GLASS.md) para fazer o bypass via LSPosed
- Alternativa sem root: intent hook descrito em [CONTEXTO.md](CONTEXTO.md)

---

### Testar em emulador Android (sem Xiaomi físico)

Para validar a estrutura do `.mtz` gerado sem precisar de um dispositivo Xiaomi, o projeto inclui infraestrutura de emulador Android Studio + MTZ Tester APK:

```bash
# Uma vez: instala cmdline-tools, SDK, imagem Android 14, cria AVD
bash scripts/emulador/setup_avd.sh

# Baixar MTZ Tester APK manualmente (APKMirror/Uptodown) para scripts/emulador/mtz_tester.apk
# Depois:
$ANDROID_HOME/emulator/emulator -avd dracula_hyperos3_test &
bash scripts/emulador/instalar_mtz_tester.sh
bash scripts/emulador/aplicar_tema.sh output/Dracula_HyperOS3_v0.1.0.mtz
```

O script captura screenshot em `output/emulador/`. Detalhes em [docs/EMULADOR.md](docs/EMULADOR.md).

**Limitação**: emulador não é HyperOS real — valida estrutura e paleta, não comportamento específico Xiaomi (Liquid Glass, lockscreen dinâmico). Validação completa fica para HYP-7 em dispositivo físico.

### Preview no navegador (sem dispositivo físico)

Antes de testar num Xiaomi real, você pode visualizar o design no navegador:

```bash
python3 scripts/gerar_mockup_html.py
xdg-open output/mockup.html
```

O mockup inclui:
- Wireframe de device Android com status bar, search, grid 4×N de apps e dock
- Ícones reais puxados de `incoming_assets/icons_app/` ou fallback em `~/Desenvolvimento/Dracula_OS-Theme/dist/icons/Dracula-Icones/256x256/apps/`
- Painel da paleta Dracula completa (RGB + ARGB)
- `backdrop-filter: blur(20px)` no dock simulando Liquid Glass

No Chrome/Firefox, use `Ctrl+Shift+M` para ativar Device Mode e selecionar "Pixel 7" ou "Galaxy S20 Ultra" para ver proporções corretas de Xiaomi.

### Integração com Dracula_OS-Theme

Ícones do launcher HyperOS são gerados a partir dos PNGs do [Dracula_OS-Theme](https://github.com/AndreBFarias/Dracula_OS-Theme) via `scripts/portar_icones_do_linux.py`. O script:

1. Lê `~/Desenvolvimento/Dracula_OS-Theme/mapping.json`
2. Consulta `docs/MAPA_ANDROID.md` para mapear reverse-DNS Linux → Android package
3. Copia o PNG 256×256 correspondente de `dist/icons/Dracula-Icones/256x256/apps/`
4. Redimensiona para 192×192 (padrão MIUI) via Pillow
5. Salva em `incoming_assets/icons_app/<package_android>.png`

Alterações no Dracula_OS-Theme se propagam ao tema Android ao rodar o script novamente.

---

### Sprints

Cada sprint tem arquivo próprio em `sprints/`. O índice mestre com ordem de execução, dependências e status fica em [SPRINT-ORDER.md](SPRINT-ORDER.md).

**Resumo rápido:**

- HYP-1 (bootstrap) e HYP-2 (dissecção) estão **concluídas**.
- HYP-4.5 (bypass do MTZ protegido) é **crítica** e bloqueia HYP-4, 5, 6, 7.
- HYP-3 (portar ícones) é paralelizável e pode ser atacada a qualquer momento.
- HYP-8 (release v0.1.0) é o critério de aceite inicial do projeto.
- HYP-9 e HYP-10 são opcionais/backlog.

---

### Riscos conhecidos

- **DRM de assinatura**: HyperOS 3 verifica assinatura do `.mtz`. Sem root, requer intent hook. Com root, LSPosed ou Magisk Module.
- **Updates do HyperOS** podem quebrar o bypass. Versionar tema por versão do HyperOS e manter branch por versão.
- **Estética Android ≠ Linux**: alguns ícones precisam de máscara adaptativa (circular/quadrada). `scripts/portar_icones_do_linux.py` aplica máscara via Pillow quando necessário.

---

### Créditos

- **Dracula Theme** oficial — https://draculatheme.com
- **Jiyan Minimal** (agit77) — tema base HyperOS validado usado como cavalo-de-troia
- **Dracula_OS-Theme** — https://github.com/AndreBFarias/Dracula_OS-Theme (fonte dos ícones)

---

### Licença

GPL-3.0 — veja [LICENSE](LICENSE).
