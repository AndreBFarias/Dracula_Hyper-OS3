# SPRINT HYP-10 — GUI desktop (Tauri ou Electron) — opcional

**Status**: Backlog
**Prioridade**: Baixa
**Estimativa**: 20-40 horas
**Depende de**: HYP-7 (validação já resolvida)

---

## Contexto

O mockup HTML já existente (`scripts/gerar_mockup_html.py`) é o protótipo visual. Uma GUI desktop permitiria ao designer ajustar cores, escolher ícones, customizar wallpaper e exportar o `.mtz` final sem tocar em Python. É o "polimento final" antes de distribuir o projeto para designers não-técnicos.

Esta sprint é totalmente opcional; serve como "cereja do bolo" após o pipeline CLI estar maduro e validado.

## Escopo

Escolher entre Tauri (Rust + HTML/JS) ou Electron (Node + HTML/JS), construir interface que:

1. Carrega `dracula_palette.json` e deixa o usuário ajustar cores com color picker.
2. Lista ícones em `incoming_assets/icons_app/` e permite substituir via drag-and-drop.
3. Dropdown para escolher `.mtz` base.
4. Preview em tempo real do launcher (embute o mockup HTML atualizado dinamicamente).
5. Botão "Build `.mtz`" que chama `python3 -m src.cli_main build` em background.
6. Exporta o `.mtz` para um destino escolhido pelo usuário.

## Comparação Tauri vs Electron

| Critério | Tauri | Electron |
|---|---|---|
| Tamanho do binário final | ~10 MB | ~100 MB |
| Consumo de RAM | ~50 MB | ~200 MB |
| Linguagem backend | Rust | Node.js |
| Familiaridade | Menos comum | Mais comum |
| Integração com Python | Subprocess | Subprocess |
| Facilidade de packaging | AppImage, deb, rpm via CLI | AppImage, deb, rpm via electron-builder |

**Recomendação**: Tauri. Binário 10× menor, performance melhor, integração via subprocess suficiente para chamar o CLI Python.

## Escopo detalhado (se Tauri)

1. `gui/` — novo diretório raiz.
2. `gui/src-tauri/` — backend Rust.
3. `gui/src/` — frontend (Vite + React ou Svelte).
4. `gui/package.json`, `gui/Cargo.toml`.
5. `gui/README.md` com instruções de build.
6. Subcomando `gui` no `src/cli_main.py` que apenas lança o binário Tauri.

### Fluxo de trabalho do user na GUI

1. Abrir o app → detecta repositório atual (ou pede path do `Dracula_Hyper-OS3/`).
2. Tab "Paleta" → ajustar cores, preview live.
3. Tab "Ícones" → grid de ícones portados, drag-and-drop para substituir.
4. Tab "Wallpaper" → selecionar imagem e pré-aplicar blur.
5. Tab "Boot" → upload de GIF, preview do bootanimation.
6. Botão "Build" → pipeline CLI roda em subprocess, progress bar na GUI.
7. Ao concluir, botão "Aplicar via ADB" ou "Salvar `.mtz`".

## Pré-requisitos

- Pipeline CLI completo e testado (HYP-4-7).
- Rust toolchain instalado (`rustup install stable`).
- Node.js + pnpm/npm.

## Entregas

- Binário Linux (AppImage ou deb) publicado como asset da release HYP-8.1 ou HYP-8.2.
- Screenshots da GUI no README.
- Documentação em `gui/README.md`.

## Verificação

- Build local funciona: `cd gui && pnpm install && pnpm tauri build`.
- Binário roda em Pop!_OS 22.04, Ubuntu 22.04, Fedora 38+.
- Fluxo "abrir app → ajustar cor → build → exportar `.mtz`" completo em < 2 minutos.

## Riscos e mitigações

| Risco | Mitigação |
|---|---|
| Escopo explodir (GUI é sempre mais trabalho que parece) | Cortar features no MVP; só cores + ícones + build |
| Dependência Rust/Node aumentar barreira de entrada para contributors | GUI é opcional; CLI Python continua sendo o core |
| Preview live pesar muito (re-render a cada color change) | Debounce 200ms; só atualiza mockup quando user solta o slider |

## Referências

- [Tauri docs](https://tauri.app/)
- [Electron docs](https://www.electronjs.org/)
- `scripts/gerar_mockup_html.py` — base do preview que a GUI vai embutir.
