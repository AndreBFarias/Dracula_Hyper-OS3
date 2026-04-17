# Changelog

Todas as mudanças notáveis deste projeto são documentadas neste arquivo.
Formato: [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) + SemVer.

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
