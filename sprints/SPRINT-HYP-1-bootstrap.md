# SPRINT HYP-1 — Bootstrap do monorepo

**Status**: Concluída
**Data**: 2026-04-16
**Commit**: `f059dbe`

---

## Contexto

A pasta `~/Desenvolvimento/Dracula_Hyper-OS3/` existia apenas como documentação (5 arquivos de texto + `Jiyan Minimal.mtz`). Sem Git, sem licença, sem estrutura Python, sem dependências declaradas. O objetivo desta sprint foi transformá-la num repositório versionado, com nomenclatura consistente e pronto para receber código.

## Escopo

1. Criar árvore de diretórios completa conforme planejado em `Estrutura de Pastas HyperOS.md`.
2. Renomear arquivos para padrão maiúsculo e absorver `Estrutura de Pastas HyperOS.md` no README.
3. Mover `Jiyan Minimal.mtz` para `base_mtz/Jiyan_Minimal_Base.mtz` (nome canônico).
4. Adicionar LICENSE (GPL-3.0), `.gitignore`, `requirements.txt`, `CHANGELOG.md`.
5. Criar `dracula_palette.json` com paleta oficial em três representações: RGB, ARGB opaco e ARGB Liquid Glass (alpha `0xCC` = 80% opacidade).
6. Escrever README.md no estilo do Conversor-Video-Para-ASCII (badges, seções com `###`, tabela de funcionalidades, seção de integração com Dracula_OS-Theme).
7. Inicializar Git e fazer commit inicial.

## Pré-requisitos

- Arquivos atuais preservados no diretório (contexto.md, fluxo_builder.md, Estrutura.md, prompt, README, Jiyan Minimal.mtz).
- `gh` autenticado (para push posterior em HYP-8).

## Entregas

### Estrutura de diretórios

```
dracula_hyperos_3/
├── base_mtz/
├── incoming_assets/{icons_app,ui_elements}/
├── src/{core,injectors}/        # com __init__.py em todos os pacotes
├── tests/
├── scripts/
├── output/.gitkeep
└── docs/
```

### Renomeações

- `contexto.md` → `CONTEXTO.md` (46 KB de dossiê técnico preservado)
- `fluxo_builder.md` → `FLUXO.md`
- `Jiyan Minimal.mtz` → `base_mtz/Jiyan_Minimal_Base.mtz`
- `prompt` → `PROMPT`
- `README` → `README.old` (entra no `.gitignore`)
- Removido: `Estrutura de Pastas HyperOS.md` (conteúdo absorvido no README.md)

### Arquivos novos

- `LICENSE` — GPL-3.0 (consistência com Dracula_OS-Theme).
- `.gitignore` — padrão Python + `output/*` exceto `.gitkeep` + `work/` + `venv/`.
- `requirements.txt` — rich, click, lxml, Pillow.
- `CHANGELOG.md` — formato Keep a Changelog, seção "Não lançado" com HYP-1.
- `dracula_palette.json`:
  - Chave `rgb`: 12 cores oficiais Dracula.
  - Chave `argb_opaco`: prefixo `0xFF` (formato HyperOS).
  - Chave `argb_liquid_glass_80`: prefixo `0xCC` para painéis translúcidos.
  - Chave `semantica_hyperos`: mapa de nome funcional (`acento_primario`, `fundo_janela`, `painel_liquid_glass`) para cor da paleta.
- `README.md` — badges, descrição, tabela "Principais Funcionalidades", arquitetura em árvore, seção de instalação, requisitos, integração com Dracula_OS-Theme, sprints planejadas, riscos, créditos, licença.

### Git

- `git init -b main`, `user.name` = AndreBFarias, `user.email` = andre.dsbf@gmail.com.
- Commit inicial com mensagem: `feat(HYP-1): bootstrap estrutura monorepo + LICENSE + README + paleta`.

## Verificação

- `git log --oneline` retorna `f059dbe feat(HYP-1): bootstrap estrutura monorepo + LICENSE + README + paleta`.
- `cat dracula_palette.json | jq -r .rgb.purple` retorna `"#bd93f9"`.
- `cat dracula_palette.json | jq -r .argb_liquid_glass_80.background` retorna `"0xCC282A36"`.
- README renderiza corretamente no GitHub (seções, tabelas, badges).
- Nenhuma alusão a IA nos arquivos criados.
- Acentuação PT-BR correta em toda a documentação.

## Riscos e mitigações

| Risco | Mitigação |
|---|---|
| Perder dossiê de 46 KB do `contexto.md` durante renomeação | `mv` preserva conteúdo; verificação por `wc -l CONTEXTO.md` após a movimentação |
| Conflitar com repositório existente em `~/Desenvolvimento/Dracula_Hyper-OS3/.git/` | Diretório não tinha `.git/` antes; `git init` é seguro |
| Arquivos com acentos ou espaços no nome quebrarem builds futuros | Todos foram renomeados para snake_case ou PascalCase sem espaços |

## Referências

- `Estrutura de Pastas HyperOS.md` (original, agora removido) — base para a árvore criada.
- `fluxo_builder.md` (agora `FLUXO.md`) — pipeline descrito em 4 fases.
- Conversor-Video-Para-ASCII README — template de estilo.
