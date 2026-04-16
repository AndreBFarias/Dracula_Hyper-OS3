# Theme Editor oficial Xiaomi (MIUI New Theme Editor) via Wine

A Xiaomi distribui um editor oficial de temas `.mtz` em `https://zhuti.designer.intl.xiaomi.com/tutorial/guide/`. Ele gera pacotes limpos (sem proteção anti-extract) e é a forma **oficial** de criar templates de tema. Como o editor é Windows-only, no Linux rodamos via Wine.

## Por que usar este caminho

- Gera `.mtz` **garantidamente abertos** (zero engenharia reversa).
- Fonte oficial Xiaomi — compatibilidade plena com HyperOS 3.
- Útil para criar templates vazios quando não houver tema comunitário adequado.

No fluxo atual do projeto, a base é **Hyper Glass** (tema comunitário aberto), que já atende. Este editor fica como **backup** caso:

1. Precisemos criar um tema do absoluto zero sem base.
2. O Hyper Glass seja retirado da web ou fique incompatível.
3. Queiramos experimentar formatos internos específicos.

## Dependências

- **Wine** instalado no Linux.
- Acesso ao portal de designers Xiaomi (`zhuti.designer.intl.xiaomi.com/tutorial/guide/`) — em inglês.
- ~200 MB livres em disco.

Instalar Wine no Ubuntu/Debian:

```bash
sudo apt update && sudo apt install -y wine winetricks
```

## Uso

```bash
bash scripts/baixar_theme_editor.sh
```

O script:

1. Verifica se Wine está instalado (se não, imprime instruções e sai).
2. Cria `~/.local/share/miui-theme-editor/`.
3. Se o editor ainda não está lá, pede download manual do portal (o link muda com frequência, então não automatizamos essa parte).
4. Lança `wine MIUINewThemeEditor.exe`.

No editor:

- Crie um tema vazio (File → New).
- Exporte como `.mtz` (File → Export) para `base_mtz/candidatos/template_xiaomi.mtz`.

Depois rode `python3 scripts/dissecar_mtz.py base_mtz/candidatos/template_xiaomi.mtz docs/TEMPLATE_XIAOMI_SPEC.md` para validar que o `.mtz` é extraível sem proteção.

## Troubleshooting

### `wine: cannot find L"C:\\..."`

Wine não achou o executável. Confirme que o `.exe` está em `~/.local/share/miui-theme-editor/` e rode:

```bash
cd ~/.local/share/miui-theme-editor && wine MIUINewThemeEditor.exe
```

### Fonte chinesa quebrada no Wine

Instale fontes chinesas:

```bash
winetricks corefonts cjkfonts
```

### Editor trava ao exportar

Possível incompatibilidade de .NET Framework no Wine. Instale:

```bash
winetricks dotnet472
```

Reinicie o editor.

## Alternativa: VM Windows

Se Wine travar demais, uma VM Windows (VirtualBox/VMware) com Windows 10+ roda o editor nativamente. Exporte o `.mtz` dentro da VM e copie para o host.
