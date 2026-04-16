#!/usr/bin/env python3
"""
gerar_mockup_html.py — gera um mockup HTML que simula o launcher HyperOS com
a paleta Dracula aplicada. Util para validar visualmente o design sem precisar
de dispositivo Xiaomi fisico.

Le:
- dracula_palette.json (cores)
- incoming_assets/icons_app/*.png (icones portados do Dracula_OS-Theme)
- Fallback: icones em ../Dracula_OS-Theme/dist/icons/Dracula-Icones/256x256/apps/

Saida:
- output/mockup.html — HTML estatico autocontido (pode abrir no Chrome/Firefox)

Uso:
    python3 scripts/gerar_mockup_html.py

Apos abrir no navegador, use DevTools > Device Toolbar (Ctrl+Shift+M) +
selecione "Galaxy S20 Ultra" ou similar para ver em proporcoes mobile.
"""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PALETA_JSON = REPO / "dracula_palette.json"
SAIDA_HTML = REPO / "output" / "mockup.html"
ICONES_LOCAIS = REPO / "incoming_assets" / "icons_app"
ICONES_FALLBACK = Path.home() / "Desenvolvimento/Dracula_OS-Theme/dist/icons/Dracula-Icones/256x256/apps"


def carregar_paleta() -> dict:
    return json.loads(PALETA_JSON.read_text(encoding="utf-8"))


def png_para_base64(caminho: Path) -> str:
    return base64.b64encode(caminho.read_bytes()).decode("ascii")


def coletar_icones() -> list[tuple[str, Path]]:
    """Retorna lista [(nome_app, caminho_png)] priorizando incoming_assets."""
    itens: list[tuple[str, Path]] = []
    if ICONES_LOCAIS.is_dir():
        itens = [(p.stem, p) for p in sorted(ICONES_LOCAIS.glob("*.png"))]
    if not itens and ICONES_FALLBACK.is_dir():
        # Amostra dos apps mais relevantes do Dracula_OS-Theme
        alvos = [
            "whatsapp", "discord", "spotify", "obsidian", "telegram",
            "gimp", "krita", "firefox", "edge", "opera",
            "clapper", "qbittorrent", "ghostwriter", "apostrophe",
            "kitty", "ulauncher", "tweaks", "seahorse",
            "gradia", "warehouse", "flatseal",
        ]
        for alvo in alvos:
            p = ICONES_FALLBACK / f"{alvo}.png"
            if p.is_file():
                itens.append((alvo, p))
    return itens[:20]  # limitar a 20 pra caber no mockup


def gerar_html(paleta: dict, icones: list[tuple[str, Path]]) -> str:
    rgb = paleta["rgb"]
    bg = rgb["background"]
    fg = rgb["foreground"]
    purple = rgb["purple"]
    pink = rgb["pink"]
    comment = rgb["comment"]
    current_line = rgb["current_line"]
    cyan = rgb["cyan"]

    # Renderiza icones em base64 (HTML autocontido)
    icones_html: list[str] = []
    for nome, caminho in icones:
        try:
            b64 = png_para_base64(caminho)
            icones_html.append(
                f'''
                <div class="app">
                    <div class="icon-wrap">
                        <img src="data:image/png;base64,{b64}" alt="{nome}" />
                    </div>
                    <span class="label">{nome[:12]}</span>
                </div>'''
            )
        except Exception:
            continue

    grid_icones = "\n".join(icones_html) or '<p style="color:#ff5555">Nenhum ícone disponível. Rode <code>scripts/portar_icones_do_linux.py</code>.</p>'

    # Swatches da paleta
    swatches_html: list[str] = []
    for nome, hex_ in rgb.items():
        swatches_html.append(
            f'''<div class="swatch" style="background:{hex_}">
                <span>{nome}</span><span class="hex">{hex_}</span>
            </div>'''
        )
    swatches = "\n".join(swatches_html)

    html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<title>Dracula_Hyper-OS3 — Mockup</title>
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    font-family: 'Fira Mono', 'Courier New', monospace;
    background: linear-gradient(135deg, {bg} 0%, #1a1b24 100%);
    color: {fg};
    min-height: 100vh;
    padding: 40px 20px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 40px;
}}
h1, h2 {{ color: {purple}; }}
h1 {{ font-size: 2em; margin-bottom: 10px; }}
h2 {{ font-size: 1.3em; margin: 30px 0 15px 0; }}
.subtitle {{ color: {comment}; font-size: 0.9em; margin-bottom: 20px; }}

/* === Mockup do device === */
.device {{
    width: 380px;
    height: 800px;
    background: {bg};
    border-radius: 40px;
    border: 8px solid {current_line};
    padding: 30px 20px 20px 20px;
    box-shadow: 0 20px 60px rgba(189, 147, 249, 0.3),
                inset 0 0 40px rgba(40, 42, 54, 0.6);
    position: relative;
    overflow: hidden;
}}
.device::before {{
    content: "";
    position: absolute;
    top: 10px;
    left: 50%;
    transform: translateX(-50%);
    width: 80px; height: 20px;
    background: #0a0a0f;
    border-radius: 10px;
}}

/* Status bar */
.status-bar {{
    display: flex;
    justify-content: space-between;
    color: {fg};
    font-size: 0.75em;
    padding: 0 10px 15px 10px;
    margin-top: 20px;
    border-bottom: 1px solid rgba(189, 147, 249, 0.15);
}}
.status-right {{ color: {cyan}; }}

/* Search bar */
.search {{
    margin: 20px 0;
    background: rgba(68, 71, 90, 0.5);
    border: 1px solid {purple};
    border-radius: 12px;
    padding: 10px 15px;
    color: {fg};
    backdrop-filter: blur(10px);
}}
.search::before {{
    content: "⚲ ";
    color: {purple};
}}

/* Grid de apps */
.apps-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20px 10px;
    padding: 10px 5px;
}}
.app {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    transition: transform 0.2s;
}}
.app:hover {{ transform: scale(1.08); }}
.icon-wrap {{
    width: 60px; height: 60px;
    border-radius: 16px;
    overflow: hidden;
    display: flex; align-items: center; justify-content: center;
    background: rgba(68, 71, 90, 0.3);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
}}
.icon-wrap img {{
    width: 100%; height: 100%;
    object-fit: contain;
}}
.label {{
    color: {fg};
    font-size: 0.65em;
    text-align: center;
    max-width: 70px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}}

/* Dock */
.dock {{
    position: absolute;
    bottom: 20px;
    left: 20px;
    right: 20px;
    background: rgba(40, 42, 54, 0.55);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(189, 147, 249, 0.3);
    border-radius: 20px;
    padding: 12px;
    display: flex;
    justify-content: space-around;
}}
.dock .icon-wrap {{ width: 45px; height: 45px; border-radius: 10px; }}

/* === Painel de paleta === */
.palette {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
    gap: 10px;
    max-width: 900px;
    width: 100%;
}}
.swatch {{
    padding: 20px 15px;
    border-radius: 10px;
    color: {bg};
    font-weight: 600;
    display: flex;
    justify-content: space-between;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
}}
.swatch .hex {{ opacity: 0.7; font-size: 0.85em; }}

/* Painéis laterais */
.sections {{ display: flex; gap: 40px; flex-wrap: wrap; justify-content: center; }}
.section-info {{
    max-width: 400px;
    padding: 20px;
    background: rgba(68, 71, 90, 0.4);
    border-left: 3px solid {purple};
    border-radius: 8px;
}}
.section-info h3 {{ color: {pink}; margin-bottom: 10px; }}
.section-info p {{ color: {comment}; font-size: 0.85em; line-height: 1.6; }}
.section-info code {{
    background: rgba(40, 42, 54, 0.7);
    color: {cyan};
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 0.85em;
}}

footer {{
    color: {comment};
    font-size: 0.8em;
    text-align: center;
    padding: 20px;
}}
footer a {{ color: {cyan}; }}
</style>
</head>
<body>

<header>
    <h1>Dracula_Hyper-OS3 — Mockup</h1>
    <p class="subtitle">Simulação visual do launcher HyperOS 3 com paleta e ícones Dracula</p>
</header>

<section class="sections">
    <div class="device">
        <div class="status-bar">
            <span>9:41</span>
            <span class="status-right">⚡ 87% · 5G</span>
        </div>
        <div class="search">Pesquisar apps...</div>
        <div class="apps-grid">
            {grid_icones}
        </div>
        <div class="dock">
            {grid_icones[:500] if grid_icones else ""}
        </div>
    </div>

    <div class="section-info">
        <h3>Como usar este mockup</h3>
        <p>Abra este arquivo no Chrome/Firefox. Use <code>Ctrl+Shift+M</code> para ativar o modo mobile do DevTools e emular um Xiaomi (ou Galaxy S20 Ultra, Pixel 7, etc.) para ver as proporções corretas.</p>
        <p>Os ícones mostrados são puxados de <code>incoming_assets/icons_app/</code> ou, como fallback, de <code>~/Desenvolvimento/Dracula_OS-Theme/dist/icons/Dracula-Icones/256x256/apps/</code>.</p>
        <p>O backdrop-filter blur do dock simula o Liquid Glass que aplicaremos ao <code>.mtz</code> real.</p>
    </div>
</section>

<section>
    <h2>Paleta Dracula</h2>
    <div class="palette">
        {swatches}
    </div>
</section>

<footer>
    <p>Gerado por <code>scripts/gerar_mockup_html.py</code> — <a href="https://github.com/AndreBFarias/Dracula_Hyper-OS3">Dracula_Hyper-OS3</a></p>
</footer>

</body>
</html>
"""
    return html


def main() -> None:
    if not PALETA_JSON.is_file():
        print(f"ERRO: {PALETA_JSON} nao encontrado", file=sys.stderr)
        sys.exit(1)

    paleta = carregar_paleta()
    icones = coletar_icones()

    if not icones:
        print("AVISO: nenhum icone encontrado. Mockup sera gerado sem icones.")
    else:
        print(f"Icones coletados: {len(icones)}")

    html = gerar_html(paleta, icones)
    SAIDA_HTML.parent.mkdir(parents=True, exist_ok=True)
    SAIDA_HTML.write_text(html, encoding="utf-8")
    print(f"Mockup gerado: {SAIDA_HTML}")
    print(f"Abra em: file://{SAIDA_HTML}")


if __name__ == "__main__":
    main()

# "Design is not just what it looks like. Design is how it works." -- Steve Jobs
