# Validação de temas no HyperOS 3 Global

Registro das descobertas ao tentar aplicar `output/cli_teste.mtz` num Xiaomi real com HyperOS 3 Global (sessão 2026-04-16). Serve de mapa para HYP-7 e sprints futuras de validação.

## Resumo executivo

**Sem root, instalar `.mtz` customizados ou APKs auxiliares (MTZ Tester) via ADB é bloqueado pela Xiaomi por 4 camadas de proteção empilhadas.** O pipeline gera `.mtz` válidos (confirmado pelo preview HTML e pelo roundtrip), mas aplicar no aparelho exige bypass externo.

## As 4 camadas de proteção mapeadas

### 1. Theme Manager Global sem botão "Import Offline"

`com.android.thememanager` é a versão **Global** do app (arquivo: `MIUIThemeManagerGlobal.apk`). Essa versão **remove o botão de importar temas locais** que existe na versão China — forçando uso exclusivo da loja oficial Xiaomi.

**Evidência:** dumpsys mostra activities `ThemeResourceTabActivity`, `ThemeTabListActivity`, `ThemeDetailActivity`, mas nenhuma delas exposta como handler para `.mtz` do filesystem. O scheme custom `ViewLocalResource://view.local.resource/...` existe mas redireciona para `OnlineThemeDetailActivity` (busca na loja).

**Bypass conhecido:**
- Versão China do app (`MIUIThemeManagerCN.apk`) — tem o botão
- Módulo Magisk `MIUIGlobalthemepatch.zip` — patcha o Global pra restaurar o botão
- Theme Manager modificado de terceiros (ex.: `Mods-Center/Theme-Manager`)

### 2. Sem handler MIME nativo para `.mtz`

Tocar em um `.mtz` no Gerenciador de Arquivos não abre o Theme Manager — cai em handlers aleatórios.

**Evidência:** `pm query-activities -a android.intent.action.VIEW -d file:///sdcard/Themes/x.mtz` retorna `com.google.android.googlequicksearchbox.ViewerLauncher` como único handler padrão. Nenhum app da Xiaomi registra MIME `application/vnd.xiaomi.theme` ou similar.

**Bypass:** instalar MTZ Tester APK (`com.arteneta.miuithemetester`) — registra handler para `.mtz`. Mas isso esbarra na camada 3.

### 3. Install via ADB bloqueado silenciosamente

`adb install app.apk` retorna `Success` mas o pacote **não é registrado** pelo PackageManager (`pm list packages | grep x` volta vazio). É rejeição silenciosa do Mi Security Center.

**Evidência técnica via logcat:**

```
ActivityRecord com.miui.securitycenter/com.miui.permcenter.install.AdbInstallActivity
    isTopActivityTransparent=true
    visibleRequested=false
```

A `AdbInstallActivity` é criada (intercepta o install do shell), mas fica **invisível e nunca solicita UI** ao usuário. Em condições normais deveria mostrar um diálogo "Allow install via USB?" — o diálogo não aparece.

Também observado:
```
verifyInstallFromShell → AdbInstallActivity → onDestructor()
```
em milissegundos, sem render.

**Ativar "Instalar via USB" nas Opções do Desenvolvedor não basta.** A opção foi ativada na sessão e o bloqueio persistiu — a Xiaomi exige login Mi Account com região China para habilitar de verdade.

Ações que **não** destravam (testadas na sessão):

| Tentativa | Resultado |
|---|---|
| `adb install -r` | Success falso, não registra |
| `adb install -r -d --bypass-low-target-sdk-block` | idem |
| `adb install --user 0 -g` | idem |
| `adb shell cmd package install` | SecurityException |
| `am start -n .../ScanActivity` (forçando installer MIUI) | SecurityException (requer `com.miui.securitycenter.permission.GLOBAL_PACKAGEINSTALLER`) |
| `pm clear-preferred-activities` | "Unknown command" |
| `pm disable com.itau/...` | "Shell cannot change component state" |
| Force-stop Mi Security e retry | idem |

**Bypass real:**
- Root + módulo Magisk que remove a verificação do Security
- Captcha Mi Account região-China (conhecido workaround via VPN + conta nova)
- Install via gerenciador de arquivos manualmente, **se** nenhuma activity agressiva interceptar (ver camada 4)

### 4. Intent filters de apps terceiros interceptam APKs

Apps como `com.itau` e `com.uptodown` registram filters amplos (`VIEW` + `application/vnd.android.package-archive`) e aparecem como handler default quando o usuário toca num APK no gerenciador de arquivos.

**Evidência:**

```
Activity br.com.itau.navigator.NavigatorActivity
    priority=0 preferredOrder=0 isDefault=true
```

O Itaú aparece como primeiro handler porque:
- Foi instalado depois do Uptodown → prioridade temporal
- Usuário deve ter tocado em algum deep link do Itaú antes e definido como padrão sem perceber

**Bypass:** Configurações → Apps → Itaú → "Abrir por padrão" → **Limpar padrões**. Depois escolher "Instalar aplicativo" no seletor.

## Rotas para HYP-7 (validação real)

Em ordem de facilidade:

1. **Celular Android não-Xiaomi de backup** — zero proteção, instala MTZ Tester, vê preview visual (valida paleta/ícones/estrutura, não HyperOS-específico)
2. **Emulador AVD com imagem sem HyperOS** — também sem proteção, já temos `scripts/emulador/setup_avd.sh` pronto
3. **Root (Magisk/KernelSU)** no Xiaomi + módulo `MIUIGlobalthemepatch` — valida na stack real
4. **Mi Account região China** via VPN → habilita "Instalar via USB" legítimo → ADB install funciona
5. **Intent hook sem root** (seção 2.3 do CONTEXTO.md) — serviço de acessibilidade que responde a `miui.intent.action.CHECK_TIME_UP` e reaplica tema antes do rollback. Complexo mas sem root.

## Quando reabrir

Este documento fica como base de HYP-7 futuro. Gatilhos para retomar:

- Usuário consegue root no Xiaomi pessoal
- Usuário arruma celular secundário
- Alguém da comunidade publica APK/módulo que destrave a camada 3 em HyperOS 3
- Xiaomi lança HyperOS 4 e muda as proteções (pode ficar melhor OU pior)

## Observações laterais

- **`.mtz` continua sendo reversível 100%**. Mesmo que um bypass seja descoberto e algo der errado, "Personalização → Temas → Padrão do Sistema" volta. Zero risco de brick.
- **A camada 3 afeta apenas instalação via ADB**, não via Play Store. Apps da Play passam livremente pelo Mi Security. O problema é que MTZ Tester e Theme Editor China **não estão na Play Store**.
- **Desinstalar o Itaú "resolveu" a camada 4** mas não tocou nas camadas 1-3. Se reinstalar pela Play Store, volta ao estado anterior mas o default handler não é restaurado automaticamente.
