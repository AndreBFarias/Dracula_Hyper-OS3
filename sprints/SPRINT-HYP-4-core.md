# SPRINT HYP-4 — Core unpack/pack + XML parser

**Status**: Pendente (bloqueada por HYP-4.5)
**Prioridade**: Alta
**Estimativa**: 4-6 horas

---

## Contexto

Os injetores (HYP-5) precisam de três primitivas fundamentais:

1. **Descompactar** um `.mtz` para um diretório de trabalho.
2. **Recompactar** o diretório de volta para `.mtz` no formato que o HyperOS aceita (ZIP_STORED, sem compressão).
3. **Manipular XMLs** preservando ordem, comentários e atributos — com uma função dedicada para substituir cores ARGB em massa.

Esta sprint entrega essas três peças e os testes automatizados que garantem roundtrip sem perda.

## Escopo

1. `src/core/unpack_mtz.py` — descompacta `.mtz` para `work/<nome>/`.
2. `src/core/pack_and_sign.py` — recompacta `work/<nome>/` para `output/<nome>.mtz`.
3. `src/core/xml_parser.py` — parser lxml + função `substituir_cores(xml_path, mapa_hex)`.
4. `tests/test_roundtrip.py` — descompactação → recompactação → descompactação devolve arquivos idênticos.
5. `tests/test_xml_parser.py` — fixtures mínimas validando a substituição.

## Pré-requisitos

- **HYP-4.5 concluída** (ou tema base alternativo sem proteção). Sem isso, `unpack_mtz.py` não consegue abrir o `Jiyan_Minimal_Base.mtz`.
- HYP-1 (`lxml` em requirements.txt).
- `pytest` instalado (adicionar a `requirements-dev.txt` se separado).

## Entregas

### `src/core/unpack_mtz.py`

```python
def descompactar(mtz_path: Path, destino: Path) -> Path:
    """
    Descompacta um arquivo .mtz para um diretório de trabalho.

    Args:
        mtz_path: caminho para o arquivo .mtz.
        destino: diretório onde extrair (será criado se não existir).

    Returns:
        Path do diretório contendo o conteúdo extraído.

    Raises:
        UnpackError: se o arquivo estiver protegido e HYP-4.5 não tiver sido integrada.
    """
```

Estratégia:
- Primeiro tenta `zipfile` puro.
- Em caso de `BadZipFile` (proteção), delega para rotina do `scripts/bypass_mtz.py` (HYP-4.5).
- Retorna diretório extraído com cada ZIP aninhado também descompactado em subpasta própria.

### `src/core/pack_and_sign.py`

```python
def empacotar(diretorio: Path, mtz_saida: Path) -> Path:
    """
    Reempacota um diretório para .mtz usando ZIP_STORED.

    HyperOS rejeita MTZs comprimidos (DEFLATE) em alguns contextos;
    STORED garante compatibilidade máxima.

    Args:
        diretorio: diretório com arquivos a empacotar.
        mtz_saida: caminho do .mtz gerado.

    Returns:
        Path do .mtz gerado.
    """
```

- Usa `zipfile.ZipFile(mtz_saida, "w", zipfile.ZIP_STORED)`.
- Preserva estrutura de pastas interna.
- Opção `--sign` (futura) — assinatura digital para bypass DRM.

### `src/core/xml_parser.py`

```python
def substituir_cores(xml_path: Path, mapa_hex: dict[str, str]) -> int:
    """
    Substitui cores ARGB/hex em um XML preservando formatação.

    Args:
        xml_path: arquivo XML a modificar in-place.
        mapa_hex: {"0xFF36322F": "0xCC282A36", ...}. Chave = cor original,
                  valor = cor Dracula.

    Returns:
        Número de substituições realizadas.
    """
```

- Usa `lxml.etree` (preserva ordem, comentários, CDATA).
- Matching case-insensitive.
- Registra em log quantas substituições por chave.

### Testes

**`tests/test_xml_parser.py`** — fixtures mínimas:
```python
def test_substitui_cor_argb_simples(tmp_path):
    xml = tmp_path / "a.xml"
    xml.write_text('<color value="0xFF36322F"/>')
    n = substituir_cores(xml, {"0xFF36322F": "0xCC282A36"})
    assert n == 1
    assert "0xCC282A36" in xml.read_text()
```

**`tests/test_roundtrip.py`**:
```python
def test_unpack_pack_unpack_preserva_checksums(tmp_path):
    mtz_base = Path("base_mtz/Jiyan_Minimal_Base.mtz")
    work1 = tmp_path / "work1"
    descompactar(mtz_base, work1)
    mtz_novo = tmp_path / "novo.mtz"
    empacotar(work1, mtz_novo)
    work2 = tmp_path / "work2"
    descompactar(mtz_novo, work2)
    # Cada arquivo em work1 tem checksum igual ao correspondente em work2
    for f in work1.rglob("*"):
        if f.is_file():
            rel = f.relative_to(work1)
            assert sha256(f) == sha256(work2 / rel)
```

## Verificação

- `pytest tests/` retorna 0 falhas.
- `python3 -c "from src.core.unpack_mtz import descompactar; descompactar(Path('base_mtz/Jiyan_Minimal_Base.mtz'), Path('work/jiyan'))"` gera diretório `work/jiyan/` com 22 arquivos.
- `python3 -c "from src.core.pack_and_sign import empacotar; empacotar(Path('work/jiyan'), Path('output/teste.mtz'))"` gera `.mtz` válido.
- `unzip -l output/teste.mtz` lista os mesmos 22 arquivos.

## Riscos e mitigações

| Risco | Mitigação |
|---|---|
| HYP-4.5 não resolver; ficamos sem forma de descompactar | Usar tema base alternativo sem proteção; documentar em `README.md` que `Jiyan_Minimal_Base.mtz` exige bypass |
| `lxml` quebrar em XMLs com encoding estranho | Fallback para `xml.etree.ElementTree` (stdlib); declarar encoding explícito |
| ZIP_STORED gera arquivo maior que DEFLATE (sem compressão) | Aceitável: HyperOS exige STORED; tamanho é trade-off conhecido |
| Testes de roundtrip exigirem arquivo real | `conftest.py` com fixture que copia `Jiyan_Minimal_Base.mtz` para tmp_path; testes marcados como `slow` |

## Referências

- `sprints/SPRINT-HYP-4.5-bypass-mtz.md` — pré-requisito crítico.
- lxml docs — `etree.parse`, `etree.tostring` com `pretty_print`.
- Python `zipfile` docs — `ZIP_STORED`, `writestr`.
