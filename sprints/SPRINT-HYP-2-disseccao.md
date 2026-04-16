# SPRINT HYP-2 — Dissecção do Jiyan Minimal.mtz

**Status**: Concluída (com descoberta crítica)
**Data**: 2026-04-16
**Commit**: `00ca047`

---

## Contexto

Com o repositório bootstrapped (HYP-1), o próximo passo era inspecionar o tema base `Jiyan_Minimal_Base.mtz` para entender sua estrutura interna: quantos arquivos contém, quais pacotes (`com.android.systemui`, `com.miui.home`, etc.), onde ficam os XMLs de cor, onde ficam os ícones de app. Esse mapa é pré-requisito para os injetores (HYP-5).

Como bônus, criar um script que gera um mockup HTML do tema aplicado — útil para validar design no navegador sem dispositivo físico.

## Escopo

1. Criar `scripts/dissecar_mtz.py` que lê um `.mtz` e gera relatório Markdown em `docs/MTZ_SPEC.md`.
2. Inspecionar ZIPs aninhados (arquivos sem extensão que são na verdade ZIPs internos: `icons`, `com.android.systemui`, etc.).
3. Detectar XMLs com cores hex (`#RRGGBB`) e ARGB (`0xAARRGGBB`) como alvos de injeção.
4. Extrair metadados do `description.xml`.
5. Criar `scripts/gerar_mockup_html.py` que renderiza launcher HyperOS com paleta Dracula em HTML estático autocontido.

## Pré-requisitos

- HYP-1 concluída (estrutura + paleta).
- `unzip` e `zipfile` (stdlib) disponíveis.
- Opcional: ícones já portados em `incoming_assets/icons_app/` (do contrário, mockup usa fallback do Dracula_OS-Theme).

## Entregas

### `scripts/dissecar_mtz.py` (214 linhas)

- Usa `subprocess + unzip` para tolerar ZIPs malformados (mais permissivo que `zipfile` do Python).
- Detecta ZIPs aninhados via magic number `PK\x03\x04` nos primeiros bytes.
- Regex para cores: `#[0-9a-fA-F]{6,8}` e `0x[0-9a-fA-F]{6,8}`.
- Parser do `description.xml` via `xml.etree.ElementTree`.
- Gera relatório Markdown com:
  - Metadados (versão, autor, uiVersion, miuiAdapterVersion)
  - Listagem por pacote com tamanhos
  - XMLs com cores (amostra das primeiras 12 por arquivo)
  - Seção "Alvos candidatos para injeção Dracula"

### `docs/MTZ_SPEC.md`

Relatório gerado com:
- **Tamanho**: 12.4 MB
- **SHA256**: `9290cf7f5658615c67917706ae8ef4c8c297fb9049e04b84022fcd6d8c1b1bfb`
- **22 arquivos no nível 1** listados (clock_2x4, description.xml, wallpapers, 8 ZIPs aninhados, 10 previews)
- **8 ZIPs aninhados identificados**: icons, com.android.systemui, com.android.contacts, com.android.contacts.contacts, com.android.incallui, com.miui.home, miui.systemui.plugin, lockscreen
- **Metadados inferidos**: version 1.0, uiVersion 15, miuiAdapterVersion 3.0, autor agit77
- **Seção de bypass (HYP-4.5)** com 4 abordagens propostas

### `scripts/gerar_mockup_html.py` (bônus)

- Lê `dracula_palette.json` e ícones de `incoming_assets/icons_app/` (com fallback para `~/Desenvolvimento/Dracula_OS-Theme/dist/icons/Dracula-Icones/256x256/apps/`).
- Gera `output/mockup.html` autocontido (ícones em base64).
- HTML renderiza: device Android (380×800 px) com status bar, search, grid 4×N de apps e dock translúcido com `backdrop-filter: blur(20px)` (simulando Liquid Glass).
- Painel lateral com toda a paleta Dracula em swatches.
- Uso: `python3 scripts/gerar_mockup_html.py && xdg-open output/mockup.html`.

## Descoberta crítica

Durante a execução, identificamos que o `Jiyan_Minimal_Base.mtz` **tem proteção anti-extração**:

```
unzip: error: invalid zip file with overlapped components (possible zip bomb)
       missing 1008 bytes in zipfile
7z:    Open Errors: 1 — Unexpected end of archive
python3 zipfile: BadZipFile: Bad magic number for file header
```

A central directory é legível (listagem retorna 22 arquivos corretamente), mas os headers locais de cada arquivo estão **propositalmente inconsistentes**. Apenas o primeiro arquivo (`clock_2x4`) é parcialmente extraível.

Esta é uma técnica anti-engenharia-reversa da Xiaomi/HyperOS. Temas comunitários abertos geralmente não têm essa proteção.

**Consequência**: bloqueia HYP-4 (core `unpack_mtz`) e por consequência HYP-5-HYP-7. Gerou nova sprint **HYP-4.5 — Bypass do ZIP protegido** com 4 abordagens alternativas documentadas em `sprints/SPRINT-HYP-4.5-bypass-mtz.md`.

## Verificação

- `python3 scripts/dissecar_mtz.py base_mtz/Jiyan_Minimal_Base.mtz docs/MTZ_SPEC.md` executa sem crash.
- `wc -l docs/MTZ_SPEC.md` retorna 69 linhas (ou mais após bypass funcionar).
- `python3 scripts/gerar_mockup_html.py` gera `output/mockup.html` com 20 ícones renderizados.
- Abrir `output/mockup.html` no Chrome com `Ctrl+Shift+M` (Device Mode: Pixel 7) mostra launcher Dracula completo.
- Commit `00ca047 feat(HYP-2): dissecar_mtz.py + MTZ_SPEC.md + gerar_mockup_html.py (preview navegador)` presente no log.

## Riscos e mitigações

| Risco | Mitigação |
|---|---|
| `zipfile` do Python ser estrito demais para MTZ real | Usamos `subprocess + unzip` como fallback; se ambos falharem, documentamos em MTZ_SPEC.md |
| Proteção do MTZ bloqueia HYP-4+ inteiramente | Gerou HYP-4.5 com 4 caminhos alternativos; um deles é trocar por tema base sem proteção |
| Mockup HTML ficar muito grande (ícones em base64) | Limitamos a 20 ícones no mockup (≈1.4 MB); é gerado sob demanda, git-ignored |

## Referências

- `docs/MTZ_SPEC.md` — relatório completo gerado.
- `sprints/SPRINT-HYP-4.5-bypass-mtz.md` — sprint criada a partir da descoberta.
- `scripts/dissecar_mtz.py` — implementação.
- `scripts/gerar_mockup_html.py` — preview navegador.
