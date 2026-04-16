# Base selecionada — `Base_HyperOS3_Limpa.mtz`

## Identificação

| Campo | Valor |
|---|---|
| Origem | **Hyper Glass** (miuithemer.com) |
| URL de referência | https://www.miuithemer.com/themes/hyper-glass-hyperos-theme-for-xiaomi-and-redmi-phones/ |
| Download direto | MediaFire (resolvido dinamicamente) |
| Data do arquivo | 2025-10-30 |
| Tamanho | 25.7 MB (25.710.598 bytes) |
| SHA256 | `e6d712e294a888c7491e7752699305c8e397401fc674f08bc69c3f42f2b35f71` |
| Arquivos nível 1 | 37 |
| ZIPs aninhados | 22 |
| Erros de extração | 0 |

## Motivação da troca (HYP-4.5 Abordagem D)

O tema anterior (`Jiyan_Minimal_Base.mtz`) tinha proteção anti-extract que só rendeu 17/22 arquivos no bypass (`src/core/bypass_mtz.py`), com 14 CRCs inválidos. Os 5 faltantes eram críticos (`icons`, `com.android.systemui`, `miui.systemui.plugin`, `lockscreen`) — sem eles, injeção Dracula inviável.

O Hyper Glass é um `.mtz` **completamente aberto** (ZIP padrão sem proteção). `zipfile.ZipFile` extrai 100% sem erros. Abordagem D da Sprint HYP-4.5 resolvida.

## Cobertura para injeção Dracula

XMLs com cores detectados (candidatos a substituição pela paleta Dracula):

| Pacote | XML | Prioridade |
|---|---|---|
| `com.android.systemui` | `theme_values.xml` | **Crítico** (Liquid Glass) |
| `com.android.systemui` | `nightmode/theme_values.xml` | **Crítico** (tema escuro) |
| `miui.systemui.plugin` | `theme_values.xml` | **Crítico** (plugin do systemui) |
| `miui.systemui.plugin` | `nightmode/theme_values.xml` | **Crítico** |
| `com.miui.home` | `theme_values.xml` | **Alta** (launcher) |
| `com.android.settings` | `theme_values.xml` | **Alta** (menu de config) |
| `com.android.thememanager` | `theme_values.xml` | Média |
| `framework-res` | `theme_values.xml` | Média (cores globais) |
| `lockscreen` | `advance/manifest.xml` | **Alta** (lockscreen dinâmico) |
| `aod` | `content/manifest.xml` | Média (Always On Display) |
| `com.android.contacts` | `theme_values.xml` | Média |
| `com.android.phone` | `theme_values.xml` + `nightmode/` | Média |
| `com.android.mms` | `theme_values.xml` | Baixa |
| `com.android.deskclock` | `theme_values.xml` + `nightmode/` | Baixa |
| `com.miui.screenrecorder` | `theme_values.xml` + `nightmode/` | Baixa |
| `clock_2x4` | `manifest.xml` | Baixa (widget relógio) |

## Ganhos vs. Jiyan_Minimal

| Métrica | Jiyan | Hyper Glass |
|---|---:|---:|
| Arquivos nível 1 extraíveis | 17/22 (via bypass) | 37/37 |
| ZIPs aninhados acessíveis | 0 | 22 |
| Cobertura SystemUI | bloqueada | 271 arquivos |
| Cobertura Home | bloqueada | 62 arquivos |
| Cobertura Icons | bloqueada | 980 arquivos |
| Cobertura Lockscreen | bloqueada | 328 arquivos |
| Tema de configurações | ausente no base | incluído |
| AOD | ausente no base | incluído |

## Arquivos descartados

`Jiyan_Minimal_Base.mtz` **permanece no repositório** como artefato histórico e teste de regressão do `bypass_mtz.py`. Não é mais usado no pipeline principal.

## Reprodutibilidade

```bash
python3 scripts/baixar_temas_hyperos.py --so-hyper-glass
python3 scripts/dissecar_mtz.py base_mtz/candidatos/hyper_glass.mtz docs/HYPER_GLASS_SPEC.md
cp base_mtz/candidatos/hyper_glass.mtz base_mtz/Base_HyperOS3_Limpa.mtz
```

Verificar SHA256 após download para garantir integridade.

## Licenciamento

Hyper Glass é distribuído gratuitamente pelo autor via MIUI Themer. Uso no projeto Dracula_Hyper-OS3 é como **base técnica** — todos os assets visuais (paleta, ícones, animações) serão substituídos pela paleta Dracula. O `.mtz` final gerado é trabalho derivado com estética completamente distinta.
