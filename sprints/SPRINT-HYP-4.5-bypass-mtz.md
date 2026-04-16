# SPRINT HYP-4.5 — Bypass do ZIP protegido (MTZ anti-extract)

**Status**: **Resolvida via Abordagem D** (2026-04-16)
**Resultado**: Troca de tema base para `Hyper Glass` (miuithemer.com) — ZIP aberto, 37/37 arquivos extraíveis via `zipfile` padrão.
**Prioridade original**: Bloqueadora de HYP-4, HYP-5, HYP-6, HYP-7
**Tempo real gasto**: ~4 horas (abordagens A/C tentadas; D adotada quando A estagnou em 17/22)

---

## Resultado (2026-04-16)

Abordagem A (parser manual via central directory) foi implementada em `src/core/bypass_mtz.py` (~220 linhas) e extraiu **17/22 arquivos** do Jiyan, com 14 CRCs inválidos. Os 5 arquivos faltantes eram justamente os críticos (`icons`, `com.android.systemui`, `miui.systemui.plugin`, `lockscreen`, `preview/en_US_lockscreen_0.jpg`). Causas identificadas:

- Offsets da central directory mentem (shift de ~1003 bytes para todos, +5 adicional para o primeiro).
- `compress_size` zerado no local header — valor real só no data descriptor `PK\x07\x08`.
- Bytes fantasmas injetados entre header e dados (5+ bytes variáveis).
- Falsos positivos de `PK\x07\x08` nos bytes DEFLATE comprimidos de arquivos grandes.

Em vez de continuar polindo um parser que nunca atingiria 22/22 sem engenharia reversa profunda do formato protegido, ativamos a **Abordagem D** (tema base alternativo). Escolhido: **Hyper Glass** do miuithemer.com.

| Métrica | Jiyan (via bypass) | Hyper Glass (via `zipfile`) |
|---|---:|---:|
| Arquivos nível 1 OK | 17/22 | 37/37 |
| CRC válidos | 3 | 37 |
| ZIPs aninhados acessíveis | 0 | 22 |
| Cobertura SystemUI | bloqueada | 271 arquivos |

Detalhes: `docs/BASE_SELECIONADA.md` e `docs/HYPER_GLASS_SPEC.md`.

### Entregáveis finais

- `src/core/bypass_mtz.py` — mantido como fallback histórico (chamado por `unpack_mtz.py` quando `zipfile` padrão falha). Útil se encontrarmos outros `.mtz` protegidos no futuro.
- `src/core/unpack_mtz.py` — entrada primária: tenta `zipfile.extractall`, delega para `bypass_unpack` em `BadZipFile`.
- `scripts/baixar_temas_hyperos.py` — baixa candidatos de temas abertos (Fase A desta transição).
- `base_mtz/Base_HyperOS3_Limpa.mtz` — nova base primária do pipeline.

Destrava: HYP-4 (core unpack/pack/xml_parser) pode começar.

---

## Contexto

Durante HYP-2 descobrimos que o `Jiyan_Minimal_Base.mtz` tem **proteção deliberada contra engenharia reversa**:

```
unzip: error: invalid zip file with overlapped components (possible zip bomb)
       missing 1008 bytes in zipfile
7z:    Open Errors: 1 — Unexpected end of archive
python3 zipfile: BadZipFile: Bad magic number for file header
```

A central directory é legível (listagem funciona), mas os headers locais de cada arquivo interno estão **propositalmente inconsistentes**. Apenas o primeiro arquivo (`clock_2x4`) é parcialmente extraível.

Inspeção dos bytes iniciais:
- Primeiro header local começa em offset `0x00` com `PK\x03\x04` correto.
- Flag `0x0808` (bit 3 ligado = data descriptor após o conteúdo + bit 11 = UTF-8).
- Tamanhos declarados como zero no header local.
- Tamanho real vem no data descriptor (`PK\x07\x08`) depois dos dados.

Ferramentas padrão não lidam bem com essa combinação quando a central directory também tem tamanhos zerados. É característica de arquivos assinados pela Xiaomi ou temas oficiais protegidos.

**Consequência**: bloqueia HYP-4 (core `unpack/pack`). Sem esta sprint, o projeto não avança.

## Escopo

Esta sprint avalia quatro abordagens de bypass, implementa a mais promissora (A) e documenta fallbacks (D é sempre possível).

## Abordagens candidatas

### Abordagem A — Parser manual via offsets da central directory

**Viabilidade**: Alta. A central directory contém todos os metadados necessários (offset do header local, tamanho comprimido, tamanho descomprimido, método de compressão, CRC).

**Passos**:

1. Ler a central directory inteira com `zipfile.ZipFile(path).infolist()` — isso já funciona.
2. Para cada `ZipInfo`, abrir o arquivo `.mtz` em modo binário e fazer `seek(info.header_offset)`.
3. Pular o "local file header" (que tem tamanho variável) com base nos tamanhos de `filename_length` e `extra_field_length` lidos do próprio header local.
4. Ler `info.compress_size` bytes (se zerado no CD, usar heurística: ler até encontrar próximo `PK\x03\x04` ou `PK\x07\x08`).
5. Descomprimir conforme `info.compress_type`:
   - `ZIP_STORED` (0) → bytes crus.
   - `ZIP_DEFLATED` (8) → `zlib.decompress(dados, -zlib.MAX_WBITS)` (raw deflate).
6. Validar CRC32 contra `info.CRC` quando possível.
7. Escrever no filesystem.

**Código-protótipo**:

```python
import zipfile, zlib, struct
from pathlib import Path

def bypass_unpack(mtz_path: Path, destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(mtz_path, "r") as zf:
        infos = zf.infolist()

    with open(mtz_path, "rb") as f:
        for info in infos:
            if info.is_dir():
                continue
            f.seek(info.header_offset)
            # Header local: 30 bytes fixos + filename_length + extra_field_length
            assinatura = f.read(4)
            if assinatura != b"PK\x03\x04":
                continue  # skip corrompido
            header = f.read(26)
            filename_length = struct.unpack("<H", header[22:24])[0]
            extra_length = struct.unpack("<H", header[24:26])[0]
            f.seek(filename_length + extra_length, 1)
            # Agora estamos nos bytes comprimidos
            compressed_size = info.compress_size or info.file_size
            dados = f.read(compressed_size)
            if info.compress_type == zipfile.ZIP_DEFLATED:
                dados = zlib.decompress(dados, -zlib.MAX_WBITS)
            saida = destino / info.filename
            saida.parent.mkdir(parents=True, exist_ok=True)
            saida.write_bytes(dados)
```

**Chance de sucesso**: 70%. Falha se a central directory também estiver corrompida ou se Xiaomi usar compressão customizada (raro).

### Abordagem B — Usar ferramenta MIUI Theme Editor headless

O próprio MIUI Theme Editor sabe abrir esses arquivos. Alternativas:
- `miui-theme-editor` (no AUR para Arch) — roda via Wine.
- Ferramentas abertas: `theme-packer`, `theme-workshop` no GitHub.

**Chance de sucesso**: 50%. Depende de encontrar ferramenta ativa e compatível com HyperOS 3.

### Abordagem C — Reescrever headers locais

Ferramenta custom que lê a central directory e reconstrói headers locais válidos baseados nela. Gera um `.mtz` "saneado" que `unzip` padrão aceita.

**Chance de sucesso**: 80% se a Abordagem A já tiver funcionado (é consequência natural). Caminho: rodar A primeiro, capturar os bytes corretos, reempacotar em formato limpo.

### Abordagem D — Usar outro tema base sem proteção

Se nenhuma das três acima funcionar, baixar um tema comunitário HyperOS que seja ZIP padrão e usar como base. Perde-se a "qualidade de referência" do Jiyan Minimal, mas destrava todo o pipeline.

**Fontes possíveis**:
- https://xiaomi.eu/community/ — fóruns com temas abertos.
- GitHub: buscar "hyperos theme mtz".
- MIUI Themes Community (Xiaomi.eu).

**Chance de sucesso**: 100% (sempre há temas abertos).

## Escopo recomendado

1. Implementar **Abordagem A** em `src/core/bypass_mtz.py` primeiro.
2. Testar com `Jiyan_Minimal_Base.mtz`. Se funcionar parcial ou totalmente, integrar em `unpack_mtz.py` (HYP-4).
3. Se A falhar em 3+ arquivos, tentar **Abordagem C** (sanear o MTZ para formato limpo, depois usar `zipfile` padrão).
4. Se C também falhar, **Abordagem D** (tema alternativo). Documentar o switch e criar issue pedindo `Jiyan_Minimal_Base.mtz` bypass no futuro.
5. Documentar o método que funcionou em `docs/LIQUID_GLASS.md` (ou criar `docs/BYPASS_MTZ.md`).

## Entregas

- `src/core/bypass_mtz.py` com função `bypass_unpack(mtz, destino)`.
- Integração em `src/core/unpack_mtz.py` com fallback automático: tenta `zipfile` puro primeiro, delega ao bypass se `BadZipFile`.
- `tests/test_bypass.py` — roda bypass em `Jiyan_Minimal_Base.mtz` e valida número de arquivos extraídos.
- `docs/BYPASS_MTZ.md` — documentação técnica da abordagem adotada.

## Verificação

- `python3 -c "from src.core.bypass_mtz import bypass_unpack; bypass_unpack(Path('base_mtz/Jiyan_Minimal_Base.mtz'), Path('work/jiyan'))"` gera diretório com ≥ 18/22 arquivos (alvo ideal: 22/22).
- Arquivos extraídos têm tamanhos próximos dos declarados na central directory.
- `description.xml` extraído abre em `xmllint` sem erros.
- `tests/test_bypass.py` passa.

## Riscos e mitigações

| Risco | Mitigação |
|---|---|
| Central directory também estar corrompida | Fallback Abordagem D; issue aberta documentando limitação |
| Compressão customizada ou criptografia além do DEFLATE | Dump bytes para inspeção manual; considerar reverse-engineering do MIUI Theme Editor |
| Bypass funcionar parcialmente (alguns arquivos sim, outros não) | Aceitável se arquivos críticos (`description.xml`, `com.android.systemui`, `com.miui.home`) forem extraíveis; documentar quais falharam |
| Xiaomi atualizar proteção em futuras versões de HyperOS | Manter branch por versão; bypass é sempre "best effort" |

## Referências

- PKZip APPNOTE.txt — especificação do formato ZIP.
- `zipfile` source Python (`/usr/lib/python3.12/zipfile.py`) — base para entender o que falha.
- `sprints/SPRINT-HYP-2-disseccao.md` — onde o problema foi descoberto.
- `docs/MTZ_SPEC.md` — listagem da central directory funcional.
