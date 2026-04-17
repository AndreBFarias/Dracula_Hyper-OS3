# Changelog

Todas as mudanças notáveis deste projeto são documentadas neste arquivo.
Formato: [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) + SemVer.

## [Não lançado] — Sprint HYP-3 concluída + HYP-7 parcial

### Adicionado
- `scripts/portar_icones_do_linux.py` — lê `docs/MAPA_ANDROID.md` e copia PNGs do `~/Desenvolvimento/Dracula_OS-Theme/dist/icons/Dracula-Icones/256x256/apps/` para `incoming_assets/icons_app/<package>.png` redimensionando para 192×192 (padrão MIUI) via Pillow.
- `docs/MAPA_ANDROID.md` — 30 mapeamentos iniciais Linux reverse-DNS → Android package (browsers, comunicação, streaming, Google apps, MIUI stock).
- `tests/test_portar_icones.py` — 5 testes cobrindo leitura do mapa, redimensionamento, fonte ausente, integração, dry-run.
- `scripts/gerar_preview_mtz.py` — preview HTML autocontido extraindo cores reais do `.mtz`, com logo Dracula, 219 ícones do ecossistema Linux, pareamento heurístico HyperOS ↔ Dracula, wallpapers, previews e simulação SystemUI.
- `src/cli_main.py`: +subcomando `preview-mtz <mtz>` com `--abrir/--no-abrir`.
- `docs/VALIDACAO_XIAOMI.md` — mapa técnico das 4 camadas de proteção HyperOS 3 Global descobertas ao tentar aplicar `.mtz` em dispositivo real. Base para HYP-7+ (bypass via root/Magisk, Mi Account China, ou intent hook).

### Verificação
- `pytest tests/` → **46/46 verdes em 4.5s**.
- Pipeline completo via CLI: `python3 -m src.cli_main build` →
  `output/Dracula_HyperOS3_v0.1.0-alpha.mtz` (31.64 MB, 37/37 STORED).
- Porta real: 12 ícones Dracula → 21 substituições (7 pacotes × 3 densidades).

### Bloqueado em
- **HYP-7 (validação em Xiaomi real)** — sem root nem Mi Account China, aplicação no dispositivo é impossível. Validação intermediária via `preview-mtz` (HTML autocontido) cobre ~80% visual.

## [Não lançado] — Sprint HYP-6 concluída

### Adicionado
- `src/cli_main.py` — CLI Click com 8 subcomandos e feedback Rich (Panel, Progress, Table):
  - `build` — pipeline completo unpack → injetores → pack, com progress bar de 5 etapas e tabela de resumo.
  - `dissect` — wrapper de `scripts/dissecar_mtz.py`.
  - `baixar-base` — wrapper de `scripts/baixar_temas_hyperos.py`.
  - `diff` — comparação estrutural entre dois `.mtz` (arquivos, tamanhos, CRC).
  - `apply` — `adb push` para `/sdcard/Themes/` no dispositivo/emulador.
  - `preview` — abre o mockup HTML no navegador.
  - `portar-icones` — placeholder para HYP-3 (aviso claro enquanto pendente).
  - `info` — SHA256, tamanho, contagem STORED/total.
- `scripts/build.sh` — wrapper shell que cria `.venv` em idempotente, instala `requirements.txt` e chama a CLI.
- `tests/test_cli.py` — 8 testes usando `click.testing.CliRunner`: help, version, info, diff, build dry-run, build end-to-end gerando MTZ válido, dissect falha em arquivo inexistente, apply orienta quando não há ADB.

### Verificação
- `pytest tests/` → 41/41 passando.
- `python3 -m src.cli_main build --saida output/cli_teste.mtz` gera `.mtz` de 31.27 MB com 37 entradas / 22 containers / 100% STORED.
- Visual Rich: Panel colorido com metadados, Progress bar animada nas 5 etapas, tabela de resumo final, mensagens de status em verde/amarelo conforme estado.

## [Não lançado] — Sprint HYP-5 concluída

### Adicionado
- `src/injectors/systemui_patcher.py` — `aplicar(work_dir, paleta, liquid_glass=True)` patcheia `com.android.systemui`, `miui.systemui.plugin`, `com.miui.home`, `com.android.settings`, `framework-res`, `framework-miui-res`. Classifica cada cor por proximidade RGB (background/foreground/acento) preservando alpha original; com `liquid_glass=True`, força alpha `0xCC` em backgrounds de painéis (`shade`, `panel`, `qs`, `volume`, `notification`).
- `src/injectors/miui_home_patcher.py` — `aplicar(work_dir, icones_dir)` substitui PNGs em `icons/res/drawable-{hdpi,xhdpi,xxhdpi}/` pelos portados do Dracula_OS-Theme.
- `src/injectors/lockscreen_patcher.py` — `aplicar(work_dir)` injeta cores Dracula em todos os XMLs do container `lockscreen/`. Injeção MAML de bateria dinâmica fica documentada para HYP-5.x futuro.
- `src/injectors/boot_generator.py` — `gerar_bootanimation(gif, saida, fps)` converte GIF em `bootanimation.zip` no formato Android (desc.txt + part0/*.png, ZIP_STORED).
- `src/core/xml_parser.py` estendido — `_hex_para_rgb`, `_categoria_por_rgb`, `mapear_cores_para_dracula`, `extrair_cores_do_xml`. Classificador heurístico aceita 11 categorias da paleta Dracula.
- `tests/test_systemui_patcher.py` (4 testes), `tests/test_miui_home_patcher.py` (4 testes), `tests/test_lockscreen_patcher.py` (3 testes), `tests/test_boot_generator.py` (5 testes). `tests/test_xml_parser.py` estendido (+6 testes).

### Verificação ponta-a-ponta em tema real
- `Base_HyperOS3_Limpa.mtz` → unpack → injetores → pack → `Dracula_HyperOS3_teste.mtz`:
  - 7 XMLs patched no SystemUI + 1 no lockscreen
  - **239 cores substituídas** em `miui.systemui.plugin/theme_values.xml`
  - **23 backgrounds** com alpha 0xCC (Liquid Glass efetivo)
  - **911 cores substituídas** em `lockscreen/advance/manifest.xml`
  - MTZ final 31 MB, 37/37 entradas em ZIP_STORED
- `pytest tests/` → 33/33 passando em 3s.

### Preservado para próximas sprints
- Bateria dinâmica do lockscreen (MAML complexo) — marker no `lockscreen_patcher.py` + doc.
- Assinatura/DRM bypass — continua em CONTEXTO.md para HYP-7.

## [Não lançado] — Sprint HYP-4 concluída

### Adicionado
- `src/core/pack_and_sign.py` — `empacotar(diretorio, mtz_saida)` que recompacta um diretório em `.mtz` com `ZIP_STORED` (formato HyperOS) e re-zipa cada container (`com.android.systemui`, `icons`, etc.) em ZIP STORED interno.
- `src/core/xml_parser.py` — `substituir_cores(xml_path, mapa_hex)` usando `lxml`, case-insensitive, preservando ordem e atributos. Inclui `carregar_mapa_dracula(paleta_json)` com heurística de mapeamento de cores comuns para paleta Dracula.
- `src/core/unpack_mtz.py` estendido — descompacta o `.mtz` e desce em cada ZIP aninhado, criando subpastas editáveis. Gera `.containers` manifesto para o pack saber o que reempacotar.
- `tests/test_xml_parser.py` — 8 testes de substituição de cores (formatos `#AARRGGBB` e `0xAARRGGBB`, case insensitive, atributos, paleta real).
- `tests/test_roundtrip.py` — 3 testes validando `unpack → pack → unpack` com preservação de checksums SHA256 e uso exclusivo de `ZIP_STORED`.
- `.gitattributes` — marca `.mtz`/`.apk`/`.png`/`.jpg` como binary para proteção contra hooks de whitespace.

### Alterado
- `base_mtz/Base_HyperOS3_Limpa.mtz` **removido do tracking**. Regenerado automaticamente por `scripts/baixar_temas_hyperos.py --so-hyper-glass` (copia de `candidatos/hyper_glass.mtz` para a raiz de `base_mtz/`). Motivo: pre-commit hook global aplicou whitespace-fix no binário e corrompeu 2068 bytes.

### Verificação
- `pytest tests/` → 11/11 passando.
- Roundtrip em `Base_HyperOS3_Limpa.mtz`: 37 arquivos nível 1 preservados, todos os SHA256 idênticos após unpack → pack → unpack.

## [Não lançado] — Sprint HYP-4.5 resolvida via Abordagem D

### Adicionado
- `scripts/baixar_temas_hyperos.py` — baixa candidatos de temas HyperOS 3 abertos (MediaFire, Xiaomi Theme Store deeplinks reportados para download manual).
- `src/core/unpack_mtz.py` — unpack com caminho feliz (`zipfile` padrão) e fallback automático para `bypass_mtz.bypass_unpack` em temas protegidos.
- `src/core/bypass_mtz.py` — parser manual via central directory + scan de data descriptors. Extrai 17/22 do Jiyan protegido (14 com CRC inválido). Mantido como fallback histórico.
- `base_mtz/Base_HyperOS3_Limpa.mtz` — nova base primária, derivada de Hyper Glass (miuithemer.com). 37 arquivos nível 1, 22 ZIPs aninhados, zero erros. Cobertura completa: `com.android.systemui`, `com.miui.home`, `icons`, `lockscreen`, `miui.systemui.plugin`, `aod`, `framework-res`, `com.android.settings`.
- `docs/BASE_SELECIONADA.md` — documentação da proveniência, SHA256, cobertura XML.
- `docs/HYPER_GLASS_SPEC.md` — inventário completo do tema base (gerado por `dissecar_mtz.py`).
- `requirements.txt`: +`requests>=2.31` (para script de download).

### Alterado
- Sprint HYP-4.5 status: **Crítica** → **Resolvida via Abordagem D** (tema base alternativo).
- GSD.md: HYP-4.5 sai da seção "Crítica"; próxima ação vira HYP-4 (core unpack/pack).

### Preservado como fallback
- `base_mtz/Jiyan_Minimal_Base.mtz` — artefato histórico e regressão do bypass.
- `src/core/bypass_mtz.py` — chamado automaticamente quando `zipfile` padrão falha.

## [Histórico] — Sprint HYP-1 em andamento

### Adicionado
- Estrutura de diretórios completa: `base_mtz/`, `incoming_assets/{icons_app,ui_elements}/`, `src/{core,injectors}/`, `tests/`, `scripts/`, `output/`, `docs/`.
- `dracula_palette.json` com paleta oficial em RGB, ARGB opaco (`0xFF`), ARGB Liquid Glass 80% (`0xCC`), e mapeamento semântico para chaves do HyperOS.
- `requirements.txt`: rich, click, lxml, Pillow.
- `LICENSE` GPL-3.0 (consistência com Dracula_OS-Theme).
- `.gitignore` padrão Python + `output/*.mtz` + `work/`.
- README.md no estilo Conversor-Video-Para-ASCII.
- `src/`, `tests/`, `src/core/`, `src/injectors/` com `__init__.py`.
- `output/.gitkeep`.

### Renomeado/Movido
- `contexto.md` → `CONTEXTO.md` (dossiê técnico, 46 KB preservado).
- `fluxo_builder.md` → `FLUXO.md`.
- `Jiyan Minimal.mtz` → `base_mtz/Jiyan_Minimal_Base.mtz` (13 MB).
- `prompt` → `PROMPT`.
- `README` → `README.old` (temporário, removido no próximo commit após validação).
- Removido: `Estrutura de Pastas HyperOS.md` (absorvido na seção "Arquitetura" do novo README.md).

### Pendências — Sprint HYP-2+
- `scripts/dissecar_mtz.py` — inventário do Jiyan base com relatório em `docs/MTZ_SPEC.md`.
- `docs/MAPA_ANDROID.md` — tabela curada Linux reverse-DNS → Android package.
- `scripts/portar_icones_do_linux.py` — copia PNGs do Dracula_OS-Theme para `incoming_assets/icons_app/`.
- `src/core/unpack_mtz.py`, `pack_and_sign.py`, `xml_parser.py`.
- `src/injectors/*.py`.
- `src/cli_main.py`.
- `tests/test_xml_parser.py`, `tests/test_roundtrip.py`.
- `scripts/release.sh` + push GitHub `AndreBFarias/Dracula_Hyper-OS3`.
