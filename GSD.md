# GSD — Getting Stuff Done

Lista viva de próximas ações do projeto. Formato inspirado no método GSD (David Allen): cada item é uma ação concreta, com próximo passo definido. Quando uma tarefa é concluída, move para o CHANGELOG/sprint correspondente e some daqui.

Atualize a cada sessão. Acentuação PT-BR obrigatória. Sem emojis.

---

## Próximas ações (executáveis imediatamente)

Cada item abaixo deve ter contexto suficiente para ser atacado sem pensar. Se pensar for necessário, está no lugar errado — mover para "A decidir".

### Crítica (bloqueia o resto do projeto)

- [ ] **HYP-8 — Release v0.1.0-alpha no GitHub**
  - Próximo passo: tag + `output/Dracula_HyperOS3_v0.1.0-alpha.mtz` como asset + README com links do preview HTML
  - Arquivo de referência: `sprints/SPRINT-HYP-8-release.md`
  - Tempo estimado: 1 hora
  - Desbloqueado por: HYP-3, HYP-4, HYP-4.5, HYP-5, HYP-6 concluídas

### Aguardando rota de validação

- [ ] **HYP-7 — Validar em Xiaomi real**
  - Bloqueado por 4 camadas de proteção HyperOS Global (ver `docs/VALIDACAO_XIAOMI.md`)
  - Gatilhos: root no celular, Mi Account região China, ou acesso a celular Android secundário

- [ ] **HYP-3 — Criar `docs/MAPA_ANDROID.md`** (ainda paralelizável)
  - 30 mapeamentos iniciais Linux reverse-DNS → Android package
  - Desbloqueia `scripts/portar_icones_do_linux.py`

### Alta prioridade (destrava várias outras)

- [ ] **HYP-3 — Criar `docs/MAPA_ANDROID.md`** com primeiro lote de 30 mapeamentos
  - Próximo passo: abrir `~/Desenvolvimento/Dracula_OS-Theme/mapping.json` e escolher os 30 mais visíveis no launcher
  - Arquivo de referência: `sprints/SPRINT-HYP-3-portar-icones.md`
  - Tempo estimado: 1 hora

- [ ] **HYP-3 — Implementar `scripts/portar_icones_do_linux.py`**
  - Próximo passo: começar com Pillow + redimensionamento; usar MAPA_ANDROID como input
  - Depende de MAPA_ANDROID existir (item acima)
  - Tempo estimado: 1-2 horas

### Média prioridade

- [ ] **Testar mockup HTML no Chrome mobile mode**
  - Próximo passo: `python3 scripts/gerar_mockup_html.py && xdg-open output/mockup.html`
  - Depois: `Ctrl+Shift+M`, escolher Pixel 7, validar layout
  - Tempo estimado: 10 minutos

- [ ] **Escrever `docs/LIQUID_GLASS.md`** com técnica de ARGB `0xCC` e bypass DRM
  - Próximo passo: extrair partes relevantes do `CONTEXTO.md` (dossiê de 46 KB)
  - Tempo estimado: 45 minutos

### Baixa prioridade

- [ ] **Publicar tarball v0.1.0-alpha** assim que `build` rodar end-to-end pela primeira vez
  - Depende de HYP-4 + HYP-5 + HYP-6 funcionarem
  - Arquivo de referência: `sprints/SPRINT-HYP-8-release.md`

---

## Aguardando (waiting for)

Itens que dependem de entrada externa. Revisar semanalmente.

- Acesso à **conta de designer Xiaomi** (usuário tem; falta testar upload de `.mtz` no portal)
- Descobrir se **Waydroid** ou emulador equivalente roda **MIUI Theme Editor APK** no Linux
- Comunidade (xiaomi.eu, MIUI Themes) responder sobre formato de proteção do `.mtz`

---

## A decidir (exigem reflexão antes de virar próxima ação)

- Escolher **tema base alternativo** (sem proteção) caso HYP-4.5 falhe. Candidatos: pesquisar em xiaomi.eu community.
- Definir se a GUI desktop (HYP-10) é **Tauri ou Electron**. Recomendação inicial: Tauri. Adiar decisão até HYP-7 validar que o core funciona.
- Decidir se o projeto aceita temas **não-Dracula** (ex: outro paleta) no futuro, ou fica focado só em Dracula. Impacta arquitetura do `dracula_palette.json`.
- **Versão de HyperOS suportada**: só 3, ou tentar 2 e 4 também? Maior cobertura vs mais manutenção.

---

## Someday / Maybe

Ideias que não entram na v0.1.0 mas valem guardar.

- **Integração com Spellbook-OS**: função `rebuild_dracula_everything` que constrói Linux (Dracula_OS-Theme) + Android (este repo) em um único comando.
- **CI de regressão visual**: comparação automatizada de screenshots do mockup HTML para detectar mudanças visuais não-intencionais.
- **Theme marketplace**: publicar o `.mtz` na MIUI Themes Store oficial (requer aprovação Xiaomi).
- **Suporte a outras ROMs**: ColorOS (OPPO), ColorOS (OnePlus), One UI (Samsung) — estrutura de tema bem diferente.
- **Tradução em EN**: README e docs em inglês para alcance internacional.
- **Variações da paleta**: Dracula Pro (mais escuro), Dracula Light (contraste invertido).

---

## Regras do GSD

1. Uma tarefa **sai daqui** só quando é concluída (move pro CHANGELOG) OU delegada (move pra "Aguardando").
2. Se uma tarefa está aqui há **3+ semanas sem progresso**, revisar: é realmente importante? Se sim, quebrar em menor. Se não, mover pra "Someday".
3. "A decidir" não é desculpa — toda sessão deve converter ≥ 1 item em "próxima ação".
4. Máximo **3 críticas simultâneas**. Se mais que isso, o projeto está em scope creep.

---

## Histórico de movimentações (últimas 10)

*Atualize a cada sessão. Registros antigos migram para CHANGELOG.md.*

- **2026-04-16**: Criação do arquivo GSD (esta sessão).
- **2026-04-16**: HYP-1 e HYP-2 concluídas; movidas para CHANGELOG. Aparecem aqui em contraste com "crítica" atual.
- **2026-04-16**: Descoberta da proteção anti-extract do MTZ; HYP-4.5 criada como nova crítica.
- **2026-04-16**: 10 sprints documentadas em arquivos separados em `sprints/`.
- **2026-04-16**: HYP-4.5 **resolvida via Abordagem D** — adotado Hyper Glass como `Base_HyperOS3_Limpa.mtz` (37 arquivos, zero erros); `bypass_mtz.py` mantido como fallback. HYP-4 desbloqueada.
- **2026-04-16**: HYP-4 **concluída** — unpack com descida em containers, pack com ZIP_STORED, xml_parser com lxml. 11 testes verdes. Roundtrip preserva 100% dos SHA256.
- **2026-04-16**: HYP-5 **concluída** — 4 injetores (systemui, home, lockscreen, boot). Pipeline end-to-end gera Dracula_HyperOS3_teste.mtz com 239 cores substituídas em plugin, 23 backgrounds Liquid Glass, 911 cores no lockscreen. 33 testes verdes. HYP-6 é a nova crítica.
- **2026-04-16**: HYP-6 **concluída** — CLI Click + Rich com 8 subcomandos (build/dissect/baixar-base/diff/apply/preview/portar-icones/info). `scripts/build.sh` wrapper de venv. 41 testes verdes. `python3 -m src.cli_main build` gera `.mtz` com progress bars e tabela. HYP-7 (validação em AVD) é a nova crítica.
- **2026-04-16**: Tentativa HYP-7 validação em Xiaomi real documentou 4 camadas de proteção HyperOS 3 Global (`docs/VALIDACAO_XIAOMI.md`). Bloqueada sem root/Mi China. Pivoteamos para `preview-mtz` HTML autocontido.
- **2026-04-16**: HYP-3 **concluída** — `scripts/portar_icones_do_linux.py` + `docs/MAPA_ANDROID.md` com 30 mapeamentos. 12 ícones Dracula portados (21 substituições com 3 densidades). `scripts/gerar_preview_mtz.py` extrai cores reais, inclui logo e 219 ícones Dracula, pareamento heurístico HyperOS↔Dracula. 46 testes verdes. MTZ final: `Dracula_HyperOS3_v0.1.0-alpha.mtz` (31.64 MB). HYP-8 (release) é a próxima.
