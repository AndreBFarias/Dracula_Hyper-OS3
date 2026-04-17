# Ordem de Execução das Sprints

Este documento é o índice mestre das sprints do Dracula_Hyper-OS3. Mostra o estado atual, as dependências entre sprints e a ordem recomendada de execução. Cada sprint tem seu próprio arquivo detalhado em `sprints/`.

## Tabela-índice

| ID | Nome | Status | Arquivo |
|---|---|---|---|
| HYP-1 | Bootstrap do monorepo | **Concluída** | [sprints/SPRINT-HYP-1-bootstrap.md](sprints/SPRINT-HYP-1-bootstrap.md) |
| HYP-2 | Dissecção do Jiyan Minimal.mtz | **Concluída** | [sprints/SPRINT-HYP-2-disseccao.md](sprints/SPRINT-HYP-2-disseccao.md) |
| HYP-3 | Portar ícones do Dracula_OS-Theme | **Concluída** | [sprints/SPRINT-HYP-3-portar-icones.md](sprints/SPRINT-HYP-3-portar-icones.md) |
| HYP-4 | Core `unpack/pack` + `xml_parser` | **Concluída** | [sprints/SPRINT-HYP-4-core.md](sprints/SPRINT-HYP-4-core.md) |
| **HYP-4.5** | **Bypass do ZIP protegido** | **Resolvida via Abordagem D** | [sprints/SPRINT-HYP-4.5-bypass-mtz.md](sprints/SPRINT-HYP-4.5-bypass-mtz.md) |
| HYP-5 | Injetores (systemui, home, lockscreen, boot) | **Concluída** | [sprints/SPRINT-HYP-5-injetores.md](sprints/SPRINT-HYP-5-injetores.md) |
| HYP-6 | CLI Rich + Click | **Concluída** | [sprints/SPRINT-HYP-6-cli.md](sprints/SPRINT-HYP-6-cli.md) |
| HYP-7 | Validação em dispositivo/emulador | **Bloqueada (HyperOS Global)** | [sprints/SPRINT-HYP-7-validacao.md](sprints/SPRINT-HYP-7-validacao.md) · [docs/VALIDACAO_XIAOMI.md](docs/VALIDACAO_XIAOMI.md) |
| HYP-8 | Release v0.1.0 + GitHub | Parcial | [sprints/SPRINT-HYP-8-release.md](sprints/SPRINT-HYP-8-release.md) |
| HYP-9 | CI (ruff/mypy/pytest) — opcional | Backlog | [sprints/SPRINT-HYP-9-ci.md](sprints/SPRINT-HYP-9-ci.md) |
| HYP-10 | GUI desktop (Tauri/Electron) — opcional | Backlog | [sprints/SPRINT-HYP-10-gui.md](sprints/SPRINT-HYP-10-gui.md) |

## Legenda

- **Concluída** — entregue e commitada
- **Pendente** — planejada e pronta para iniciar
- **Crítica** — bloqueia sprints seguintes
- **Resolvida via Abordagem D** — sprint encerrada adotando fallback documentado (tema base alternativo)
- **Parcial** — parcialmente entregue (ver detalhes no arquivo)
- **Backlog** — desejável, não prioritária

## Grafo de dependências

```
HYP-1 (bootstrap)  [CONCLUÍDA]
   │
   ├──> HYP-2 (dissecção)  [CONCLUÍDA]
   │       │
   │       └──> HYP-4.5 (bypass MTZ)  [RESOLVIDA via Abordagem D]
   │                │
   │                └──> HYP-4 (core)  [CONCLUÍDA 2026-04-16]
   │                        │
   │                        └──> HYP-5 (injetores)  [CONCLUÍDA 2026-04-16]
   │                                │
   │                                └──> HYP-6 (CLI)  [CONCLUÍDA 2026-04-16]
   │                                        │
   │                                        └──> HYP-7 (validação)  [BLOQUEADA — HyperOS Global]
   │                                                │
   │                                                └──> HYP-8 (release)  [desbloqueada — próxima]
   │
   └──> HYP-3 (portar ícones)  [CONCLUÍDA 2026-04-16]
   │                                        │
   │                                        └──> HYP-7 (validação)
   │                                                │
   │                                                └──> HYP-8 (release)
   │
   └──> HYP-3 (portar ícones)  [paralelizável — pode rodar a qualquer momento]

HYP-9 (CI)    — independente, pode entrar depois de HYP-4
HYP-10 (GUI)  — independente, base no mockup existente
```

## Ordem recomendada

1. **HYP-4.5** — Bypass do MTZ protegido. É o gargalo; resolvê-lo destrava todo o caminho principal.
2. **HYP-3** — Portar ícones em paralelo com HYP-4.5 (não depende dela).
3. **HYP-4** — Core `unpack`, `pack`, `xml_parser` (usa resultado de HYP-4.5).
4. **HYP-5** — Injetores específicos (consomem o core).
5. **HYP-6** — CLI que orquestra os injetores.
6. **HYP-7** — Validação real em dispositivo ou emulador.
7. **HYP-8** — Release v0.1.0 oficial.

Opcionais ao longo do caminho:
- **HYP-9** após HYP-4 (testes precisam do core).
- **HYP-10** após HYP-7 (preview real já validado).

## Observações

- Todas as sprints seguem o princípio de **entrega atômica**: cada uma deixa o repositório em estado funcional (ou claramente documentado como bloqueado).
- Cada arquivo de sprint tem as seções: **Contexto**, **Escopo**, **Pré-requisitos**, **Entregas**, **Verificação**, **Riscos**, **Referências**.
- Acentuação PT-BR obrigatória. Zero emojis. Commits em PT-BR no imperativo (`feat:`, `fix:`, `docs:`, etc.).
