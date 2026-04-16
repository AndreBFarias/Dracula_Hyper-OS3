# SPRINT HYP-7 — Validação em dispositivo ou emulador

**Status**: Pendente
**Prioridade**: Alta (critério de aceite para v0.1.0)
**Estimativa**: 6-12 horas (varia conforme caminho A/B/C)
**Depende de**: HYP-4, HYP-5, HYP-6

---

## Contexto

Após o pipeline gerar um `.mtz` candidato, precisamos validar que ele funciona de fato: aplica cores corretas, substitui ícones, não quebra a UI do HyperOS, e passa pelo MIUI Theme Editor sem erro de assinatura. Fazer isso só com mockup HTML não basta — o comportamento real depende do parser da Xiaomi, que tem quirks não documentados.

Esta sprint mapeia três caminhos de validação, do mais barato ao mais fiel: mockup navegador (já entregue em HYP-2), **emulador Android**, e **dispositivo Xiaomi real**. Fecha o loop do projeto antes da release oficial (HYP-8).

## Escopo

1. Documentar os três caminhos de validação, com pré-requisitos e limitações de cada.
2. Criar `scripts/aplicar_mtz.sh` que automatiza `adb push` + abrir MIUI Theme Editor.
3. Criar checklist `docs/CHECKLIST_VALIDACAO.md` com itens visuais a conferir em cada caminho.
4. (Opcional) Criar `scripts/comparar_screenshots.py` — tira screenshots antes/depois via `adb exec-out screencap` e gera diff visual.

## Pré-requisitos

- `.mtz` gerado por HYP-6 em `output/Dracula_HyperOS3.mtz`.
- Escolha de um dos três caminhos abaixo.

## Caminho A — Mockup HTML (já entregue em HYP-2)

Ver `scripts/gerar_mockup_html.py`. Validação visual rápida no navegador:

```bash
python3 scripts/gerar_mockup_html.py
xdg-open output/mockup.html
```

**Cobre**: paleta, ícones portados, layout geral.
**Não cobre**: comportamento do parser HyperOS, DRM, bootanimation, lockscreen dinâmico.
**Custo**: zero (nenhum hardware).
**Tempo**: 2 minutos.

## Caminho B — Emulador Android (recomendado)

Rodar HyperOS 3 em emulador é complicado (Xiaomi não fornece imagem oficial); alternativa viável é rodar AOSP + MIUI Theme Editor como APK. Três opções:

### B.1 — Android Studio AVD + MIUI Theme Editor

**Setup**:
1. Instalar Android Studio (`sudo apt install android-studio` ou via snap).
2. Abrir AVD Manager → criar device Pixel 7 Pro com Android 14 (API 34).
3. Download do MIUI Theme Editor APK (de fontes abertas, pois Xiaomi não distribui oficialmente):
   - https://apkcombo.com/pt/miui-theme-editor/ (verificar assinatura).
4. Instalar via `adb install miui_theme_editor.apk`.
5. Push do nosso `.mtz`:
   ```bash
   adb push output/Dracula_HyperOS3.mtz /sdcard/Themes/
   ```
6. Abrir MIUI Theme Editor → Meus temas → selecionar arquivo.

**Cobre**: parser do MIUI Theme Editor, XMLs aplicados, ícones no launcher.
**Não cobre**: Liquid Glass (depende de blur de hardware não disponível em AVD), assinatura DRM do HyperOS real, lockscreen dinâmico exclusivo do HyperOS.
**Custo**: ~15 GB disco, 4+ GB RAM dedicada.
**Tempo**: 2-4 horas de setup inicial.

### B.2 — Genymotion + HyperOS ROM

Genymotion permite flashar imagens custom. Se encontrar ROM HyperOS 3 para Genymotion (comunidade `xiaomi.eu`), é quase equivalente a dispositivo real.

**Restrição**: Genymotion free é só para uso pessoal; licença paga ≈ $136/ano.

### B.3 — Waydroid (Linux nativo, sem emulador pesado)

Alternativa leve em Linux:
```bash
sudo apt install waydroid
sudo waydroid init
waydroid show-full-ui
```

Carrega HAL Android direto no kernel, ocupa ~2 GB. Push e instalação análogos a B.1.
**Limitação**: Waydroid usa imagens AOSP/LineageOS; MIUI Theme Editor pode recusar instalar.

## Caminho C — Dispositivo Xiaomi real (definitivo)

Validação fiel. Requer hardware.

### Modelos suportados (testáveis)

- Redmi Note 13 / 14 / similar com HyperOS 3.
- Xiaomi 13 / 14 / Mi 13T / etc.
- Não funciona em AOSP puro ou Samsung One UI.

### Setup

1. Ativar Opções do Desenvolvedor: Ajustes → Sobre → toque 7× em "Versão MIUI".
2. Em Opções do Desenvolvedor: Depuração USB + Instalar via USB.
3. Conectar USB. Testar `adb devices` (aceitar prompt no celular).
4. Push:
   ```bash
   adb push output/Dracula_HyperOS3.mtz /sdcard/Themes/
   ```
5. Abrir **Temas** (app nativo) → Meus temas → selecionar `.mtz`.

### Se aparecer erro "Tema não assinado" ou "Incompatível"

O HyperOS 3 verifica assinatura oficial. Bypass:

#### Opção 1 — LSPosed (requer root)

1. Desbloquear bootloader (perde garantia, formata o device).
2. Instalar Magisk ou KernelSU (root).
3. Instalar LSPosed (module de hooks Zygisk).
4. Usar módulo `theme-hooks-hyperos` (comunidade) que desabilita checksum checking.

#### Opção 2 — Intent hook sem root (documentado em CONTEXTO.md)

Técnica descrita no dossiê original: interceptar o `Intent` do MIUI Theme Editor antes da verificação. Mais complexo, menos confiável.

#### Opção 3 — Via conta de designer Xiaomi

**O usuário tem esta conta** (é o que motivou o projeto). Investigar:
- Plataforma oficial de design (Designer Console) aceita upload de `.mtz` para teste.
- Temas assinados pelo portal não precisam de bypass.
- Vale checar https://developer.xiaomi.com/ e documentação interna que o usuário tem acesso.

## Entregas

### `scripts/aplicar_mtz.sh`

```bash
#!/usr/bin/env bash
# Automatiza push + instrução de aplicação no dispositivo.
set -euo pipefail

MTZ="${1:-output/Dracula_HyperOS3.mtz}"

if [[ ! -f "$MTZ" ]]; then
    echo "Erro: $MTZ não encontrado. Rode ./scripts/build.sh build antes."
    exit 1
fi

if ! adb devices | grep -q "device$"; then
    echo "Erro: nenhum dispositivo Android detectado via adb."
    echo "Dicas:"
    echo "  1. Conecte o device via USB."
    echo "  2. Ative 'Depuração USB' em Opções do Desenvolvedor."
    echo "  3. Aceite o prompt no celular."
    exit 1
fi

echo ">> Enviando $MTZ para /sdcard/Themes/"
adb push "$MTZ" /sdcard/Themes/

echo ""
echo "OK. No dispositivo, abra o app 'Temas' > Meus temas > selecione o arquivo."
echo ""
echo "Se der erro 'Tema não assinado', veja docs/BYPASS_DRM.md."
```

### `docs/CHECKLIST_VALIDACAO.md`

Checklist de 15-20 itens visuais, divididos por área:

**Launcher (Home)**:
- [ ] Ícones de app mostram as versões Dracula portadas
- [ ] Pasta de app abre com fundo `#282a36`
- [ ] Dock tem border-radius + blur

**Status bar**:
- [ ] Cor de fundo `#282a36` (não `#000000` padrão)
- [ ] Ícones de sinal/bateria com cor `#f8f8f2`

**Quick settings (puxar de cima)**:
- [ ] Fundo com alpha `0xCC` (Liquid Glass — dá pra ver o wallpaper embaçado atrás)
- [ ] Toggles ativos usam `#bd93f9` (purple) como acento

**Volume (botão lateral)**:
- [ ] Painel de volume translúcido
- [ ] Slider com purple

**Lockscreen**:
- [ ] Porcentagem de bateria dinâmica (número grande, atualizando)
- [ ] Relógio com cor Dracula
- [ ] Wallpaper translúcido

**Boot animation** (reiniciar o device):
- [ ] Animação Dracula em vez da MI padrão
- [ ] FPS aparenta suave (não engasgando)

### `scripts/comparar_screenshots.py` (opcional)

```python
import subprocess
from pathlib import Path
from PIL import Image, ImageChops

def capturar(label: str, destino: Path) -> Path:
    subprocess.run(["adb", "exec-out", "screencap", "-p"], stdout=open(destino, "wb"))
    return destino

def diff_visual(antes: Path, depois: Path, saida: Path) -> None:
    img1 = Image.open(antes)
    img2 = Image.open(depois)
    diff = ImageChops.difference(img1, img2)
    diff.save(saida)
    print(f"Diff salvo em {saida}")

# Uso: rodar antes de aplicar o tema, depois de aplicar, gerar diff.
```

## Verificação

- `./scripts/aplicar_mtz.sh output/Dracula_HyperOS3.mtz` executa sem erro.
- Pelo menos 10/15 itens do `CHECKLIST_VALIDACAO.md` marcados como OK no primeiro teste.
- Se houver diff visual, screenshots geradas em `docs/screenshots/antes_*.png` e `depois_*.png`.
- Issue no GitHub criada registrando itens que falharam (alimenta próxima iteração).

## Riscos e mitigações

| Risco | Mitigação |
|---|---|
| Não conseguir emular HyperOS 3 puramente; AOSP não reflete bem | Usar dispositivo real como fonte primária; B.1 é apenas triagem |
| Xiaomi bloqueia `.mtz` não-assinado | Documentar opções de bypass; usar conta de designer como caminho oficial |
| Device quebrar / tela travar aplicando tema experimental | Manter backup do tema atual via `cp /sdcard/Themes/current.mtz /sdcard/Download/backup_*.mtz` antes |
| Waydroid/Genymotion não rodarem MIUI Theme Editor | Fallback para dispositivo real; usar Caminho A (mockup) como validação contínua |
| adb não detectar device (Linux) | Instalar `android-tools-adb`; adicionar usuário a `plugdev`; criar udev rule Xiaomi |

## Referências

- [Android Studio AVD docs](https://developer.android.com/studio/run/managing-avds)
- [Waydroid docs](https://docs.waydro.id/)
- [Xiaomi Developer Console](https://developer.xiaomi.com/) — portal do designer, caminho oficial
- CONTEXTO.md seção "Bypass DRM sem root" — hook de Intent
- sprints/SPRINT-HYP-4.5-bypass-mtz.md — protoção do MTZ vs ferramentas de build
