# Changelog

Todas as mudanças notáveis deste projeto são documentadas neste arquivo.
Formato: [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) + SemVer.

## [Não lançado] — Sprint HYP-1 em andamento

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
