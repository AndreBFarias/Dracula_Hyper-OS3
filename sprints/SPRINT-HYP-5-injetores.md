# SPRINT HYP-5 — Injetores específicos

**Status**: Pendente
**Prioridade**: Média-Alta
**Estimativa**: 6-10 horas (quatro módulos)
**Depende de**: HYP-4 (core), HYP-3 (ícones portados)

---

## Contexto

Com o core funcionando (descompactar, recompactar, editar XML), agora entram os módulos que **aplicam as customizações Dracula** sobre o conteúdo descompactado. São quatro injetores, cada um focado num subsistema do HyperOS:

1. **SystemUI** — barra de status, painéis de volume e quick settings. Alvo do Liquid Glass (alpha `0xCC`).
2. **Home launcher** — substituição dos ícones de app pelos portados em HYP-3.
3. **Lockscreen** — bateria dinâmica e background translúcido.
4. **Boot animation** — conversão de GIF custom em `bootanimation.zip` com FPS configurável.

## Escopo

Implementar quatro módulos em `src/injectors/` com interface consistente:
- Cada um é função `aplicar(work_dir: Path, opts: dict) -> list[Path]` que retorna arquivos modificados.
- Todos aceitam `--dry-run` mostrando diff sem gravar.
- Todos validam entrada (se arquivo esperado existe) e emitem warning se algo estiver fora do esperado em vez de falhar.

## Pré-requisitos

- HYP-4 concluída (core disponível).
- HYP-3 concluída (PNGs em `incoming_assets/icons_app/` prontos).
- `dracula_palette.json` (HYP-1) como fonte de cores.

## Entregas

### `src/injectors/systemui_patcher.py`

```python
def aplicar(work_dir: Path, paleta: dict, liquid_glass: bool = True) -> list[Path]:
    """
    Patch do SystemUI: cores da paleta Dracula + alpha 0xCC em painéis.

    Alvos:
    - work_dir/com.android.systemui/theme_values.xml
    - work_dir/com.android.systemui/colors*.xml
    - work_dir/com.android.systemui/drawable/bg_*.xml
    """
```

Passos:
1. Listar todos `.xml` em `com.android.systemui/`.
2. Para cada um, detectar cores existentes e montar mapa de substituição baseado em heurística:
   - Cores de acento (orange `#FBB86C`, blue `#3584E4`) → `purple #BD93F9` Dracula.
   - Backgrounds escuros → `#282A36`.
   - Foregrounds → `#F8F8F2`.
3. Se `liquid_glass=True`, substituir alphas `0xFF*` em chaves de background de painéis (volume, quick settings) por `0xCC*`.
4. Usar `src/core/xml_parser.substituir_cores()`.

### `src/injectors/miui_home_patcher.py`

```python
def aplicar(work_dir: Path, icones_dir: Path) -> list[Path]:
    """
    Substitui ícones em com.miui.home/icons/ pelos PNGs em icones_dir.

    icones_dir: tipicamente incoming_assets/icons_app/ (output de HYP-3).
    """
```

Passos:
1. Descompactar `com.miui.home` (ZIP aninhado) para diretório temporário.
2. Para cada PNG em `incoming_assets/icons_app/`, verificar se existe arquivo equivalente em `<home>/icons/<nome>.png`. Se sim, sobrescrever.
3. Se PNG portado não tem correspondente, registrar em log (icon sem alvo é ignorado).
4. Recompactar `com.miui.home`.

### `src/injectors/lockscreen_patcher.py`

```python
def aplicar(work_dir: Path, bateria_dinamica: bool = True) -> list[Path]:
    """
    Edita lockscreen/manifest.xml para:
    - Overlay de porcentagem de bateria dinâmica
    - Background translúcido Dracula (alpha 0xCC)
    """
```

Referência: seção 2.3 do `CONTEXTO.md` (manipulação MAML + manifest).

### `src/injectors/boot_generator.py`

```python
def gerar_bootanimation(gif_path: Path, saida: Path, fps: int = 30) -> Path:
    """
    Converte um GIF em bootanimation.zip no formato Android.

    - Fatia GIF em PNGs sequenciais numerados (0001.png, 0002.png, ...).
    - Cria desc.txt com 'width height fps\np 0 0 part0' sintaxe.
    - Zipa (STORED) em bootanimation.zip com estrutura:
        ./desc.txt
        ./part0/0001.png
        ./part0/0002.png
        ...
    """
```

Requer Pillow (já em requirements.txt).

### Testes

- `tests/test_systemui_patcher.py` — fixture com XML mínimo + verifica cor trocada.
- `tests/test_miui_home_patcher.py` — fixture com ZIP minúsculo + PNGs mock.
- `tests/test_boot_generator.py` — GIF de 3 frames gerando `bootanimation.zip` esperado.

## Verificação

- `pytest tests/` passa os quatro injetores.
- Rodar pipeline manual em tema de teste:
  ```bash
  python3 -c "
  from src.core.unpack_mtz import descompactar
  from src.injectors import systemui_patcher, miui_home_patcher
  work = descompactar('base_mtz/Jiyan_Minimal_Base.mtz', 'work/teste')
  systemui_patcher.aplicar(work, paleta)
  miui_home_patcher.aplicar(work, 'incoming_assets/icons_app')
  "
  ```
  gera diretório modificado.
- Cada injetor, executado com `--dry-run`, imprime diff legível.

## Riscos e mitigações

| Risco | Mitigação |
|---|---|
| Diferentes versões do HyperOS têm estrutura de XML diferente | Detectar versão via `description.xml` e ramificar heurística; versionar por HyperOS |
| ZIP aninhado (`com.miui.home`) também protegido (como Jiyan) | Usar bypass de HYP-4.5 recursivamente |
| Ícone portado em 192×192 encaixar mal em launcher que espera 144×144 | Detectar padrão em runtime; redimensionar on-the-fly via Pillow |
| GIF muito longo virar `bootanimation.zip` de 50+ MB | Limitar a 60 frames; avisar usuário |

## Referências

- CONTEXTO.md seção 2 — dissecção MAML + lockscreen.
- [Android bootanimation format](https://android.googlesource.com/platform/frameworks/base/+/master/cmds/bootanimation/FORMAT.md).
- sprints/SPRINT-HYP-4-core.md — dependência direta.
