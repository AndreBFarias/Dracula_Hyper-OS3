# SPRINT HYP-8 — Release v0.1.0 + GitHub

**Status**: Parcial (repo criado, release oficial pendente)
**Prioridade**: Alta (marco público do projeto)
**Estimativa**: 2-3 horas
**Depende de**: HYP-7 (validação mínima)

---

## Contexto

O repositório foi criado em HYP-1 e o primeiro push foi feito em https://github.com/AndreBFarias/Dracula_Hyper-OS3. Faltam os artefatos de release: tarball versionado, SHA256, changelog oficial, screenshots, tag git, e o release próprio publicado via `gh release create`.

Esta sprint fecha o ciclo da v0.1.0 e torna o projeto consumível por terceiros.

## Escopo

1. Criar `scripts/release.sh` (baseado no homônimo do Dracula_OS-Theme).
2. Gerar tarball `releases/Dracula_Hyper-OS3-v0.1.0.tar.gz` + SHA256.
3. Atualizar `CHANGELOG.md` com entrada `[0.1.0]` e mover `[Não lançado]` para `[0.1.0] - YYYY-MM-DD`.
4. Tirar 3-5 screenshots do mockup HTML + dispositivo real (se validação em HYP-7 já ocorreu).
5. `git tag v0.1.0` + `git push --tags`.
6. `gh release create v0.1.0` com notes e assets.

## Pré-requisitos

- HYP-7 concluída (ao menos parcialmente; podemos liberar v0.1.0 com caveats documentados).
- `gh` CLI autenticado.

## Entregas

### `scripts/release.sh`

Baseado no homônimo do Dracula_OS-Theme:

```bash
#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSAO="${1:-0.1.0}"
NOME="Dracula_Hyper-OS3-v${VERSAO}"
TMP=$(mktemp -d)
DIST_DIR="$REPO_ROOT/releases"
mkdir -p "$DIST_DIR"

rsync -a \
    --exclude='.git/' \
    --exclude='output/' \
    --exclude='work/' \
    --exclude='venv/' \
    --exclude='*_backup_*/' \
    --exclude='*.pyc' \
    --exclude='__pycache__/' \
    "$REPO_ROOT/" "$TMP/$NOME/"

cd "$TMP"
tar czf "$DIST_DIR/${NOME}.tar.gz" "$NOME/"
cd - >/dev/null

cd "$DIST_DIR"
sha256sum "${NOME}.tar.gz" > "${NOME}.tar.gz.sha256"
cd - >/dev/null

rm -rf "$TMP"

echo "Release gerado: $DIST_DIR/${NOME}.tar.gz"
ls -la "$DIST_DIR"/${NOME}*
```

### CHANGELOG oficial

```markdown
## [0.1.0] - 2026-XX-XX

### Adicionado
- Estrutura inicial do monorepo Dracula_Hyper-OS3.
- dracula_palette.json com RGB, ARGB opaco e ARGB Liquid Glass 80%.
- scripts/dissecar_mtz.py: inventário de .mtz HyperOS.
- scripts/gerar_mockup_html.py: preview visual no navegador.
- scripts/portar_icones_do_linux.py: porte de ícones do Dracula_OS-Theme.
- src/core/ (unpack_mtz, pack_and_sign, xml_parser).
- src/injectors/ (systemui, miui_home, lockscreen, boot_generator).
- src/cli_main.py: CLI Click + Rich.
- docs/ com MTZ_SPEC, MAPA_ANDROID, LIQUID_GLASS, DRACULA_PALETTE.
- sprints/ com documentação completa de 11 sprints.

### Conhecido
- Jiyan_Minimal_Base.mtz tem proteção anti-extract; usar tema alternativo ou aplicar bypass de HYP-4.5.
- Liquid Glass requer HyperOS 3 com suporte a blur de hardware.
- Aplicação exige bypass DRM via LSPosed ou conta de designer Xiaomi.
```

### Screenshots

Salvar em `docs/screenshots/`:
- `mockup.png` — captura do HTML preview no Chrome mobile mode.
- `launcher_antes.png` e `launcher_depois.png` — se validação real foi feita.
- `lockscreen_depois.png` — lockscreen Dracula.
- `quick_settings_depois.png` — Liquid Glass.

### GitHub release

```bash
git tag -a v0.1.0 -m "v0.1.0 — primeira release do Dracula_Hyper-OS3"
git push --tags

gh release create v0.1.0 \
    releases/Dracula_Hyper-OS3-v0.1.0.tar.gz \
    releases/Dracula_Hyper-OS3-v0.1.0.tar.gz.sha256 \
    --title "v0.1.0 — Primeira release" \
    --notes-file CHANGELOG.md
```

## Verificação

- `releases/Dracula_Hyper-OS3-v0.1.0.tar.gz` existe e tem ~5-15 MB (depende de quantos ícones portados).
- SHA256 validou corretamente (`sha256sum -c releases/*.sha256`).
- `gh release view v0.1.0` mostra release publicada com assets.
- Tag `v0.1.0` visível em https://github.com/AndreBFarias/Dracula_Hyper-OS3/tags.
- README atualizado com badge de versão/release.

## Riscos e mitigações

| Risco | Mitigação |
|---|---|
| Tarball ultrapassar limite do GitHub (2 GB) | Nunca vai chegar perto; se acontecer, excluir `base_mtz/` do tarball e orientar download manual |
| HYP-7 não ter sido validada em device real | Lançar como "v0.1.0 alpha" com caveat explícito no release notes |
| Tag conflitar com outra | Verificar `git tag -l` antes |

## Referências

- `scripts/release.sh` do Dracula_OS-Theme como template.
- Keep a Changelog format.
- Semantic Versioning.
