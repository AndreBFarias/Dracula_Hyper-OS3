# SPRINT HYP-9 — CI com ruff/mypy/pytest (opcional)

**Status**: Backlog
**Prioridade**: Baixa-Média
**Estimativa**: 2-4 horas
**Depende de**: HYP-4

---

## Contexto

Conforme o projeto cresce, checagens automatizadas evitam regressões. Lint (`ruff`), type-check (`mypy`) e testes (`pytest`) devem rodar em cada push via GitHub Actions. Job adicional: empacotar `.mtz` de exemplo como artifact para download rápido.

Esta sprint não é bloqueadora; roda em paralelo com desenvolvimento contínuo.

## Escopo

1. Adicionar `requirements-dev.txt` com ferramentas de CI.
2. Configurar `ruff`, `mypy` com `pyproject.toml`.
3. Escrever `.github/workflows/ci.yml`.
4. Badge de status do CI no README.

## Pré-requisitos

- HYP-4 concluída (testes de core existentes).
- Repositório público no GitHub (feito em HYP-8).

## Entregas

### `requirements-dev.txt`

```
pytest>=7.4
pytest-cov>=4.1
ruff>=0.1
mypy>=1.7
types-Pillow>=10.0
```

### `pyproject.toml` (trechos relevantes)

```toml
[tool.ruff]
line-length = 100
target-version = "py310"
select = ["E", "F", "W", "I", "UP", "B", "SIM"]
ignore = ["E501"]

[tool.mypy]
python_version = "3.10"
strict = true
warn_unused_ignores = true
```

### `.github/workflows/ci.yml`

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  lint-and-test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.10"
      - name: Instalar deps
        run: |
          pip install -r requirements.txt
          pip install -r requirements-dev.txt
      - name: Ruff (lint)
        run: ruff check src/ scripts/ tests/
      - name: Mypy (types)
        run: mypy src/
      - name: Pytest
        run: pytest tests/ --cov=src --cov-report=term

  build-artifact:
    runs-on: ubuntu-latest
    needs: lint-and-test
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.10"
      - run: pip install -r requirements.txt
      - name: Gerar .mtz
        run: python3 -m src.cli_main build --saida output/ci_build.mtz
      - uses: actions/upload-artifact@v4
        with:
          name: Dracula_HyperOS3_ci_build
          path: output/ci_build.mtz
```

### Badge no README

```markdown
[![CI](https://github.com/AndreBFarias/Dracula_Hyper-OS3/actions/workflows/ci.yml/badge.svg)](https://github.com/AndreBFarias/Dracula_Hyper-OS3/actions)
```

## Verificação

- Primeiro push dispara CI e os 3 jobs passam (verde).
- `ruff check` retorna 0 erros no código atual.
- `mypy src/` retorna 0 erros.
- `pytest` passa com cobertura > 70% em `src/core/`.
- Artifact `ci_build.mtz` disponível para download na página de runs.

## Riscos e mitigações

| Risco | Mitigação |
|---|---|
| `mypy strict` gera muito ruído inicial | Começar com `strict=false`; apertar gradualmente |
| Testes exigirem arquivos grandes (mtz real) | Usar fixture mínima de XML; `conftest.py` com fixtures leves |
| CI minutes esgotarem (account grátis) | Job `lint-and-test` roda em < 2 min; build só quando necessário |

## Referências

- Ruff docs, Mypy docs, GitHub Actions docs.
- Workflow similar em `Dracula_OS-Theme` (se houver).
