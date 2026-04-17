#!/usr/bin/env python3
"""Gera HTML de preview visual de um .mtz Dracula gerado.

Valida sem emulador: extrai cores reais, wallpapers, preview JPGs do .mtz e
monta uma página que renderiza (a) comparação antes/depois da paleta, (b)
simulação de statusbar + painel de notificações com Liquid Glass, (c) grid
de ícones injetados, (d) estatísticas da injeção.

Uso:
    python3 scripts/gerar_preview_mtz.py output/cli_teste.mtz
    python3 scripts/gerar_preview_mtz.py output/cli_teste.mtz --saida output/preview.html
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import re
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PALETA_JSON = REPO / "dracula_palette.json"

# Fontes dos assets Dracula originais (ecossistema Linux)
DRACULA_OS_THEME = Path.home() / "Desenvolvimento" / "Dracula_OS-Theme"
DRACULA_ICONS_256 = DRACULA_OS_THEME / "dist/icons/Dracula-Icones/256x256/apps"
DRACULA_LOGO = DRACULA_OS_THEME / "assets/logo.png"

REGEX_COR = re.compile(r"#[0-9a-fA-F]{8}")


def extrair_arquivo_container(mtz: Path, container: str, interno: str) -> bytes | None:
    """Lê `interno` de dentro do container aninhado `container` do .mtz."""
    with zipfile.ZipFile(mtz, "r") as mtz_zip:
        if container not in mtz_zip.namelist():
            return None
        bytes_container = mtz_zip.read(container)
    try:
        with zipfile.ZipFile(io.BytesIO(bytes_container), "r") as z:
            if interno not in z.namelist():
                return None
            return z.read(interno)
    except zipfile.BadZipFile:
        return None


def listar_arquivos_container(mtz: Path, container: str) -> list[str]:
    with zipfile.ZipFile(mtz, "r") as mtz_zip:
        if container not in mtz_zip.namelist():
            return []
        bytes_container = mtz_zip.read(container)
    try:
        with zipfile.ZipFile(io.BytesIO(bytes_container), "r") as z:
            return z.namelist()
    except zipfile.BadZipFile:
        return []


def extrair_cores_xml(texto_xml: str) -> list[str]:
    return sorted(set(m.upper() for m in REGEX_COR.findall(texto_xml)))


def classificar_alpha(cor: str) -> str:
    alpha = int(cor[1:3], 16)
    if alpha < 0x40:
        return "quase_transparente"
    if alpha < 0x90:
        return "translucido"
    if alpha < 0xD5:
        return "liquid_glass"
    return "opaco"


def calcular_estatisticas_mtz(mtz: Path) -> dict[str, object]:
    stats: dict[str, object] = {
        "arquivo": mtz.name,
        "tamanho_mb": mtz.stat().st_size / (1024 * 1024),
        "containers": {},
    }
    containers = (
        "com.android.systemui",
        "miui.systemui.plugin",
        "com.miui.home",
        "lockscreen",
    )
    for c in containers:
        internos = listar_arquivos_container(mtz, c)
        xmls = [n for n in internos if n.endswith(".xml")]
        cores_todas: set[str] = set()
        for nome_xml in xmls:
            dados = extrair_arquivo_container(mtz, c, nome_xml)
            if not dados:
                continue
            texto = dados.decode("utf-8", errors="ignore")
            cores_todas.update(extrair_cores_xml(texto))
        liquid_glass = [c for c in cores_todas if classificar_alpha(c) == "liquid_glass"]
        stats["containers"][c] = {
            "total_arquivos": len(internos),
            "xmls": len(xmls),
            "cores_unicas": len(cores_todas),
            "liquid_glass": sorted(liquid_glass),
            "amostra_cores": sorted(cores_todas)[:30],
        }
    return stats


def extrair_preview_jpgs(mtz: Path, limite: int = 4) -> list[tuple[str, str]]:
    """Retorna lista (nome, data_uri) das primeiras `limite` previews JPG."""
    resultado: list[tuple[str, str]] = []
    with zipfile.ZipFile(mtz, "r") as zf:
        nomes_jpg = sorted(
            n for n in zf.namelist() if n.startswith("preview/") and n.endswith(".jpg")
        )
        for nome in nomes_jpg[:limite]:
            dados = zf.read(nome)
            b64 = base64.b64encode(dados).decode("ascii")
            resultado.append((nome, f"data:image/jpeg;base64,{b64}"))
    return resultado


def extrair_wallpapers(mtz: Path) -> list[tuple[str, str]]:
    resultado: list[tuple[str, str]] = []
    with zipfile.ZipFile(mtz, "r") as zf:
        for nome in sorted(zf.namelist()):
            if nome.startswith("wallpaper/") and nome.endswith((".jpg", ".png")):
                dados = zf.read(nome)
                b64 = base64.b64encode(dados).decode("ascii")
                mime = "image/jpeg" if nome.endswith(".jpg") else "image/png"
                resultado.append((nome, f"data:{mime};base64,{b64}"))
    return resultado


def extrair_icones_amostra(mtz: Path, limite: int = 16) -> list[tuple[str, str]]:
    """Amostra de ícones em drawable-xxhdpi do container icons do .mtz (HyperOS)."""
    resultado: list[tuple[str, str]] = []
    dados_icons = None
    with zipfile.ZipFile(mtz, "r") as mtz_zip:
        if "icons" in mtz_zip.namelist():
            dados_icons = mtz_zip.read("icons")
    if not dados_icons:
        return resultado
    try:
        with zipfile.ZipFile(io.BytesIO(dados_icons), "r") as z:
            nomes = sorted(
                n
                for n in z.namelist()
                if n.startswith("res/drawable-xxhdpi/") and n.endswith(".png")
            )
            for nome in nomes[:limite]:
                dados = z.read(nome)
                b64 = base64.b64encode(dados).decode("ascii")
                nome_simples = nome.rsplit("/", 1)[-1]
                resultado.append((nome_simples, f"data:image/png;base64,{b64}"))
    except zipfile.BadZipFile:
        pass
    return resultado


def carregar_png_como_data_uri(caminho: Path) -> str | None:
    if not caminho.is_file():
        return None
    b64 = base64.b64encode(caminho.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def extrair_icones_dracula(limite: int = 24) -> list[tuple[str, str]]:
    """Amostra de ícones Dracula originais (Linux) do Dracula_OS-Theme."""
    if not DRACULA_ICONS_256.is_dir():
        return []
    resultado: list[tuple[str, str]] = []
    for caminho in sorted(DRACULA_ICONS_256.glob("*.png"))[:limite]:
        uri = carregar_png_como_data_uri(caminho)
        if uri:
            resultado.append((caminho.stem, uri))
    return resultado


def parear_hyperos_vs_dracula(mtz: Path, limite: int = 12) -> list[dict[str, str]]:
    """Lê mapping.json do Dracula_OS-Theme e parea ícone HyperOS vs Dracula.

    Retorna lista de dicts com `nome`, `hyperos_uri`, `dracula_uri`. Para cada
    ícone HyperOS (do container icons/ do .mtz), busca equivalente Dracula
    pelo stem do pacote. Sem mapeamento exato, ignora.
    """
    mapping_json = DRACULA_OS_THEME / "mapping.json"
    if not mapping_json.is_file() or not DRACULA_ICONS_256.is_dir():
        return []

    dracula_files = {p.stem: p for p in DRACULA_ICONS_256.glob("*.png")}

    dados_icons = None
    with zipfile.ZipFile(mtz, "r") as mtz_zip:
        if "icons" in mtz_zip.namelist():
            dados_icons = mtz_zip.read("icons")
    if not dados_icons:
        return []

    pares: list[dict[str, str]] = []
    try:
        with zipfile.ZipFile(io.BytesIO(dados_icons), "r") as z:
            for nome in z.namelist():
                if not (nome.startswith("res/drawable-xxhdpi/") and nome.endswith(".png")):
                    continue
                pacote_android = nome.rsplit("/", 1)[-1][:-4]
                candidato = _adivinhar_dracula(pacote_android, dracula_files)
                if candidato is None:
                    continue
                hyperos_bytes = z.read(nome)
                hyperos_uri = "data:image/png;base64," + base64.b64encode(
                    hyperos_bytes
                ).decode("ascii")
                dracula_uri = carregar_png_como_data_uri(candidato)
                if dracula_uri is None:
                    continue
                pares.append(
                    {
                        "nome": pacote_android,
                        "hyperos_uri": hyperos_uri,
                        "dracula_uri": dracula_uri,
                    }
                )
                if len(pares) >= limite:
                    break
    except zipfile.BadZipFile:
        pass
    return pares


def _adivinhar_dracula(pacote_android: str, dracula_files: dict[str, Path]) -> Path | None:
    """Heurística simples de pareamento entre pacote Android e ícone Dracula."""
    chaves_diretas = {
        "com.google.android.apps.maps": "google-maps",
        "com.android.chrome": "chrome",
        "com.whatsapp": "whatsapp",
        "com.spotify.music": "spotify",
        "com.instagram.android": "instagram",
        "com.android.settings.Settings": "settings",
        "com.android.settings": "settings",
        "com.android.gallery3d": "gallery",
        "com.android.contacts": "contacts",
        "com.android.dialer": "phone",
        "com.android.messaging": "messaging",
        "com.miui.player": "music",
        "com.miui.notes": "notes",
        "com.miui.calculator": "calculator",
        "com.miui.weather2": "weather",
        "com.android.camera": "camera",
        "com.android.deskclock": "clock",
        "com.mi.android.globalFileexplorer": "file-manager",
        "com.android.email": "email",
        "com.android.vending": "play-store",
    }
    if pacote_android in chaves_diretas and chaves_diretas[pacote_android] in dracula_files:
        return dracula_files[chaves_diretas[pacote_android]]
    ultimo = pacote_android.rsplit(".", 1)[-1].lower()
    if ultimo in dracula_files:
        return dracula_files[ultimo]
    for chave, caminho in dracula_files.items():
        if chave.lower() in pacote_android.lower():
            return caminho
    return None


def gerar_html(
    mtz: Path,
    stats: dict[str, object],
    wallpapers: list[tuple[str, str]],
    previews: list[tuple[str, str]],
    icones_hyperos: list[tuple[str, str]],
    icones_dracula: list[tuple[str, str]],
    pares_antes_depois: list[dict[str, str]],
    logo_dracula_uri: str | None,
    paleta: dict[str, object],
) -> str:
    rgb = paleta["rgb"]

    def swatch(nome: str, cor: str) -> str:
        contraste = "#282a36" if nome in ("foreground", "yellow", "cyan", "green") else "#f8f8f2"
        return (
            f'<div class="sw" style="background:{cor};color:{contraste}">'
            f"<strong>{nome}</strong><small>{cor}</small></div>"
        )

    swatches_html = "".join(swatch(n, rgb[n]) for n in (
        "background", "current_line", "foreground", "comment",
        "purple", "pink", "cyan", "green", "yellow", "orange", "red",
    ))

    cards_container = []
    for nome_c, dados_c in stats["containers"].items():
        if not isinstance(dados_c, dict):
            continue
        liquid = dados_c["liquid_glass"]
        amostra = dados_c["amostra_cores"]
        chips = "".join(
            f'<span class="chip" style="background:{c};color:{"#fff" if int(c[3:5],16)+int(c[5:7],16)+int(c[7:9],16)<380 else "#000"}">{c}</span>'
            for c in amostra[:24]
        )
        chips_lg = "".join(
            f'<span class="chip lg" style="background:{c}">{c}</span>'
            for c in liquid[:10]
        )
        cards_container.append(f"""
        <div class="card">
          <h3>{nome_c}</h3>
          <div class="stats">
            <span>{dados_c['total_arquivos']} arquivos</span>
            <span>{dados_c['xmls']} XMLs</span>
            <span>{dados_c['cores_unicas']} cores únicas</span>
            <span class="lg-count">{len(liquid)} Liquid Glass</span>
          </div>
          <div class="chips">{chips}</div>
          {f'<div class="chips-lg">Liquid Glass (alpha 0x90–0xD4): {chips_lg}</div>' if chips_lg else ''}
        </div>
        """)

    wallpapers_html = "".join(
        f'<figure><img src="{uri}" alt="{nome}"/><figcaption>{nome.rsplit("/", 1)[-1]}</figcaption></figure>'
        for nome, uri in wallpapers
    )
    previews_html = "".join(
        f'<figure><img src="{uri}" alt="{nome}"/><figcaption>{nome.rsplit("/", 1)[-1]}</figcaption></figure>'
        for nome, uri in previews
    )
    icones_hyperos_html = "".join(
        f'<figure><img src="{uri}" alt="{nome}"/><figcaption>{nome}</figcaption></figure>'
        for nome, uri in icones_hyperos
    )
    icones_dracula_html = "".join(
        f'<figure><img src="{uri}" alt="{nome}"/><figcaption>{nome}</figcaption></figure>'
        for nome, uri in icones_dracula
    )
    pares_html = "".join(
        f'''<div class="par">
          <div class="par-lado">
            <img src="{p["hyperos_uri"]}" alt="hyperos"/>
            <small>HyperOS</small>
          </div>
          <span class="seta">→</span>
          <div class="par-lado">
            <img src="{p["dracula_uri"]}" alt="dracula"/>
            <small>Dracula</small>
          </div>
          <div class="par-nome">{p["nome"]}</div>
        </div>'''
        for p in pares_antes_depois
    )

    simulacao_statusbar = f"""
    <div class="phone">
      <div class="sb" style="background:{rgb['background']}CC;color:{rgb['foreground']}">
        <span>21:37</span>
        <span class="dot" style="background:{rgb['green']}"></span>
        <span class="dot" style="background:{rgb['cyan']}"></span>
        <span>100%</span>
      </div>
      <div class="notif" style="background:{rgb['current_line']}CC;color:{rgb['foreground']}">
        <div class="notif-item">
          <span class="badge" style="background:{rgb['purple']}">App</span>
          <div class="notif-text">
            <strong>Dracula theme aplicado</strong>
            <small>Injeção simulada · alpha 0xCC no painel</small>
          </div>
        </div>
        <div class="notif-item">
          <span class="badge" style="background:{rgb['pink']}">Msg</span>
          <div class="notif-text">
            <strong>Liquid Glass ativo</strong>
            <small>{stats['containers'].get('com.android.systemui',{}).get('cores_unicas',0)} cores únicas no SystemUI</small>
          </div>
        </div>
      </div>
      <div class="dock" style="background:{rgb['background']}CC">
        {"".join(f'<div class="app-ic" style="background:{rgb[c]};color:{rgb["background"]}">•</div>' for c in ("purple","pink","cyan","green"))}
      </div>
    </div>
    """

    tamanho = stats["tamanho_mb"]
    logo_html = (
        f'<img src="{logo_dracula_uri}" class="logo" alt="Dracula logo"/>'
        if logo_dracula_uri else ""
    )
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8"/>
<title>Preview — {stats['arquivo']}</title>
<style>
  :root {{
    --bg: {rgb['background']};
    --line: {rgb['current_line']};
    --fg: {rgb['foreground']};
    --cm: {rgb['comment']};
    --pu: {rgb['purple']};
    --pk: {rgb['pink']};
  }}
  * {{ box-sizing: border-box }}
  body {{ margin: 0; font-family: system-ui, sans-serif; background: var(--bg); color: var(--fg); }}
  header {{ padding: 32px; border-bottom: 1px solid var(--line); }}
  h1 {{ margin: 0 0 8px; color: var(--pu); }}
  .meta {{ color: var(--cm); font-size: 14px; }}
  main {{ display: grid; grid-template-columns: 1fr 340px; gap: 24px; padding: 24px; max-width: 1400px; }}
  @media (max-width: 900px) {{ main {{ grid-template-columns: 1fr }} }}
  section {{ margin-bottom: 32px; }}
  section h2 {{ color: var(--pk); border-bottom: 1px dashed var(--line); padding-bottom: 8px; }}
  .swatches {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr)); gap: 8px; }}
  .sw {{ padding: 16px; border-radius: 8px; display: flex; flex-direction: column; }}
  .sw strong {{ font-size: 14px; }}
  .sw small {{ font-size: 12px; opacity: .85; font-family: monospace; }}
  .card {{ background: var(--line); border-radius: 8px; padding: 16px; margin-bottom: 16px; }}
  .card h3 {{ margin: 0 0 8px; color: var(--pu); font-family: monospace; }}
  .stats {{ display: flex; gap: 16px; color: var(--cm); font-size: 13px; margin-bottom: 12px; flex-wrap: wrap; }}
  .lg-count {{ color: var(--pk); font-weight: bold; }}
  .chips {{ display: flex; flex-wrap: wrap; gap: 4px; }}
  .chip {{ padding: 2px 8px; border-radius: 4px; font-family: monospace; font-size: 11px; }}
  .chip.lg {{ border: 2px solid {rgb['pink']}; }}
  .chips-lg {{ margin-top: 8px; color: var(--cm); font-size: 12px; }}
  figure {{ margin: 0; }}
  figure img {{ width: 100%; border-radius: 6px; background: var(--line); }}
  figcaption {{ font-size: 11px; color: var(--cm); text-align: center; padding-top: 4px; font-family: monospace; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(120px, 1fr)); gap: 12px; }}
  .grid-icons {{ grid-template-columns: repeat(auto-fill, minmax(80px, 1fr)); gap: 8px; }}
  .grid-previews {{ grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); }}
  .pares {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 16px; }}
  .par {{ background: var(--line); border-radius: 8px; padding: 12px; text-align: center; position: relative; }}
  .par-lado {{ display: inline-block; }}
  .par-lado img {{ width: 56px; height: 56px; object-fit: contain; background: var(--bg); border-radius: 8px; padding: 4px; }}
  .par-lado small {{ display: block; color: var(--cm); font-size: 10px; margin-top: 2px; }}
  .par .seta {{ font-size: 20px; color: var(--pu); margin: 0 8px; vertical-align: top; line-height: 56px; }}
  .par-nome {{ font-family: monospace; font-size: 10px; color: var(--cm); margin-top: 8px; word-break: break-all; }}
  .logo {{ width: 48px; height: 48px; vertical-align: middle; margin-right: 12px; }}
  .phone {{ width: 280px; margin: 0 auto; border: 2px solid var(--line); border-radius: 24px; overflow: hidden; backdrop-filter: blur(16px); }}
  .sb {{ display: flex; justify-content: space-between; padding: 10px 16px; font-size: 12px; align-items: center; }}
  .dot {{ width: 8px; height: 8px; border-radius: 50%; display: inline-block; }}
  .notif {{ padding: 16px; min-height: 200px; }}
  .notif-item {{ display: flex; gap: 12px; padding: 8px 0; border-bottom: 1px solid {rgb['current_line']}88; }}
  .badge {{ padding: 4px 8px; border-radius: 4px; font-size: 11px; color: var(--bg); height: fit-content; }}
  .notif-text strong {{ display: block; font-size: 13px; }}
  .notif-text small {{ color: var(--cm); font-size: 11px; }}
  .dock {{ display: flex; justify-content: space-around; padding: 12px; }}
  .app-ic {{ width: 36px; height: 36px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-weight: bold; }}
  aside {{ position: sticky; top: 16px; align-self: flex-start; }}
  .legend {{ font-size: 11px; color: var(--cm); line-height: 1.6; }}
  code {{ background: var(--line); padding: 2px 6px; border-radius: 3px; font-size: 12px; }}
</style>
</head>
<body>
<header>
  <h1>{logo_html}Preview: {stats['arquivo']}</h1>
  <div class="meta">
    {tamanho:.2f} MB &middot;
    {sum(c.get('cores_unicas',0) for c in stats['containers'].values() if isinstance(c, dict))} cores únicas mapeadas &middot;
    {sum(len(c.get('liquid_glass',[])) for c in stats['containers'].values() if isinstance(c, dict))} Liquid Glass
  </div>
</header>

<main>
  <div>
    <section>
      <h2>Paleta Dracula injetada</h2>
      <div class="swatches">{swatches_html}</div>
    </section>

    <section>
      <h2>Containers patched</h2>
      {''.join(cards_container)}
    </section>

    <section>
      <h2>Ícones Dracula (fonte: Dracula_OS-Theme Linux)</h2>
      <p class="legend">Ícones originais do ecossistema Dracula para Linux em <code>{DRACULA_ICONS_256}</code>. Serão portados para Android via HYP-3.</p>
      <div class="grid grid-icons">{icones_dracula_html if icones_dracula_html else '<p class="legend">Dracula_OS-Theme não encontrado em ~/Desenvolvimento/Dracula_OS-Theme.</p>'}</div>
    </section>

    {"<section><h2>Antes → Depois (pareamento HyperOS ↔ Dracula)</h2>" + '<p class="legend">Mapeamento automático por heurística de nome de pacote. Os Dracula substituiriam os HyperOS na injeção de HYP-3.</p><div class="pares">' + pares_html + "</div></section>" if pares_html else ""}

    <section>
      <h2>Ícones do tema-base atual (HyperOS Hyper Glass)</h2>
      <p class="legend">Amostra do container <code>icons/</code> do <code>.mtz</code>. Serão substituídos pelos Dracula após HYP-3.</p>
      <div class="grid grid-icons">{icones_hyperos_html if icones_hyperos_html else '<p class="legend">Container icons/ vazio.</p>'}</div>
    </section>

    <section>
      <h2>Previews oficiais do tema-base</h2>
      <p class="legend">Screenshots originais do autor do Hyper Glass. <strong>Não</strong> refletem nossa injeção — servem de referência do layout HyperOS que o tema cobre.</p>
      <div class="grid grid-previews">{previews_html}</div>
    </section>

    <section>
      <h2>Wallpapers embutidos</h2>
      <div class="grid grid-previews">{wallpapers_html}</div>
    </section>
  </div>

  <aside>
    <section>
      <h2>Simulação SystemUI</h2>
      <p class="legend">Statusbar + painel de notificações renderizados com a paleta Dracula e alpha <code>0xCC</code> (Liquid Glass).</p>
      {simulacao_statusbar}
    </section>

    <section>
      <h2>Como validar</h2>
      <ul class="legend">
        <li>Paleta: 11 swatches acima devem casar com o Dracula oficial.</li>
        <li>SystemUI: fundos translúcidos na simulação.</li>
        <li>Container <code>com.android.systemui</code> deve ter cores em LG.</li>
        <li>Ícones: amostra visual deve mostrar estilo Dracula (se HYP-3 rodou).</li>
      </ul>
    </section>
  </aside>
</main>
</body>
</html>
"""


def gerar_preview(mtz: Path, saida: Path) -> Path:
    if not mtz.is_file():
        raise FileNotFoundError(mtz)
    paleta = json.loads(PALETA_JSON.read_text(encoding="utf-8"))
    stats = calcular_estatisticas_mtz(mtz)
    previews = extrair_preview_jpgs(mtz)
    wallpapers = extrair_wallpapers(mtz)
    icones_hyperos = extrair_icones_amostra(mtz)
    icones_dracula = extrair_icones_dracula()
    pares = parear_hyperos_vs_dracula(mtz)
    logo_uri = carregar_png_como_data_uri(DRACULA_LOGO)
    html = gerar_html(
        mtz,
        stats,
        wallpapers,
        previews,
        icones_hyperos,
        icones_dracula,
        pares,
        logo_uri,
        paleta,
    )
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(html, encoding="utf-8")
    return saida


def main() -> int:
    parser = argparse.ArgumentParser(description="Preview HTML de um .mtz gerado.")
    parser.add_argument("mtz", type=Path)
    parser.add_argument(
        "--saida",
        type=Path,
        default=REPO / "output" / "preview_mtz.html",
        help="caminho do HTML gerado",
    )
    args = parser.parse_args()

    saida = gerar_preview(args.mtz, args.saida)
    print(f"Preview gerado: {saida}")
    print(f"Abrir com: xdg-open {saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())


# "Pictura est poesis tacens." -- a pintura e poesia silenciosa.
