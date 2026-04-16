# SPRINT HYP-3 — Portar ícones do Dracula_OS-Theme

**Status**: Pendente
**Prioridade**: Alta (paralelizável com HYP-4.5)
**Estimativa**: 2-3 horas

---

## Contexto

O projeto-irmão `Dracula_OS-Theme` (Linux/GNOME) já possui um `mapping.json` com 203 apps mapeados para ícones Dracula, além de 2235 arquivos gerados em `dist/icons/Dracula-Icones/` (PNGs em 8 tamanhos + SVGs). Queremos reaproveitar esse acervo no tema HyperOS em vez de criar novos ícones do zero.

O desafio é duplo:
1. Nem todos os apps Linux têm contraparte Android, e os reverse-DNS divergem (`com.spotify.Client` Linux vs `com.spotify.music` Android).
2. O padrão MIUI exige ícones quadrados 192×192 px, enquanto o Dracula_OS-Theme gera 256×256 — precisamos redimensionar.

Esta sprint entrega o porte automatizado.

## Escopo

1. Criar `docs/MAPA_ANDROID.md` — tabela curada com mapeamentos Linux reverse-DNS → Android package name (mínimo 30 entradas).
2. Criar `scripts/portar_icones_do_linux.py` — lê `mapping.json` do Dracula_OS-Theme, consulta o MAPA_ANDROID, copia e redimensiona PNGs para `incoming_assets/icons_app/<package_android>.png` em 192×192.
3. Opcional: aplicar máscara adaptativa (circular ou squircle) via Pillow quando o ícone Linux não tiver recorte limpo.
4. Regenerar o mockup HTML após o porte para validar visualmente.

## Pré-requisitos

- HYP-1 concluída (estrutura).
- `~/Desenvolvimento/Dracula_OS-Theme/mapping.json` existente.
- `~/Desenvolvimento/Dracula_OS-Theme/dist/icons/Dracula-Icones/256x256/apps/` populado (rodar `./build.sh` lá se necessário).
- Pillow instalado (`pip install Pillow`).

## Entregas

### `docs/MAPA_ANDROID.md`

Tabela com ~30-40 entradas curadas manualmente. Exemplos iniciais:

| Reverse-DNS Linux | Package Android | Observação |
|---|---|---|
| `com.spotify.Client` | `com.spotify.music` | |
| `com.discordapp.Discord` | `com.discord` | |
| `org.telegram.desktop` | `org.telegram.messenger` | |
| `md.obsidian.Obsidian` | `md.obsidian` | mesmo nome |
| `com.github.rafostar.Clapper` | `com.google.android.apps.youtube.music` | Clapper Linux não tem Android; usar como music player |
| `org.gimp.GIMP` | `com.adobe.lrmobile` | sem GIMP Android; usar Lightroom como proxy |
| `com.rtosta.zapzap` | `com.whatsapp` | |
| `org.mozilla.firefox` | `org.mozilla.firefox` | mesmo nome |
| `com.microsoft.Edge` | `com.microsoft.emmx` | |
| `com.google.Chrome` | `com.android.chrome` | |

Incluir seção de **não-mapeados** — apps Linux sem contraparte Android óbvia.

### `scripts/portar_icones_do_linux.py`

Pseudocódigo:

```python
REPO_LINUX = Path.home() / "Desenvolvimento/Dracula_OS-Theme"
MAPPING_LINUX = REPO_LINUX / "mapping.json"
DIST_LINUX = REPO_LINUX / "dist/icons/Dracula-Icones/256x256/apps"
DESTINO = Path(__file__).parent.parent / "incoming_assets/icons_app"
MAPA_ANDROID = carregar_mapa_android("docs/MAPA_ANDROID.md")

for app_id_linux, entry in mapping.items():
    if app_id_linux not in MAPA_ANDROID:
        continue
    package_android = MAPA_ANDROID[app_id_linux]
    origem = DIST_LINUX / f"{app_id_linux}.png"
    if not origem.exists():
        registrar_warning(f"Origem ausente: {origem}")
        continue
    # Redimensiona e salva
    img = Image.open(origem)
    img = img.resize((192, 192), Image.LANCZOS)
    img.save(DESTINO / f"{package_android}.png")
```

Flags úteis:
- `--dry-run` — lista o que seria copiado sem gravar.
- `--mascara=circular|squircle` — aplica máscara adaptativa.
- `--tamanho=192` — override do tamanho padrão (192 MIUI / 144 AOSP).

### Regeneração do mockup

`python3 scripts/gerar_mockup_html.py` após o porte passa a mostrar ícones reais portados em vez do fallback.

## Verificação

- `ls incoming_assets/icons_app/*.png | wc -l` retorna ≥ 30.
- Cada PNG tem dimensões 192×192 (`identify icon.png`).
- Mockup HTML renderizado mostra os ícones portados no grid.
- Nenhum PNG com 0 bytes ou corrompido.
- `docs/MAPA_ANDROID.md` tem seção de "não-mapeados" listando explicitamente o que ficou de fora.

## Riscos e mitigações

| Risco | Mitigação |
|---|---|
| Ícones Linux ficarem estranhos em grid Android (proporção/estilo) | Aplicar máscara adaptativa circular via Pillow; usar mockup HTML para validar antes de gerar `.mtz` |
| MAPA_ANDROID desatualizar com updates do Play Store | Documentar última revisão no topo do arquivo; aceitar PRs |
| Apps sem contraparte Android ficarem órfãos | Seção explícita em MAPA_ANDROID documentando ausência; possível substituição por genérico Dracula |
| PNG 256→192 perder nitidez | Usar `Image.LANCZOS` (melhor qualidade de downscale) |

## Integração com outras sprints

- **Paralelizável com HYP-4.5**: não depende do bypass MTZ.
- **Alimenta HYP-5** (`miui_home_patcher.py` aplica esses ícones ao `com.miui.home/icons/`).
- **Beneficia HYP-2 bônus** (mockup HTML).

## Referências

- Dracula_OS-Theme `mapping.json` — fonte dos mapeamentos Linux.
- Pillow docs — `Image.resize`, máscaras adaptativas.
- Android icon design guidelines (Material) — 192×192 padrão MIUI.
