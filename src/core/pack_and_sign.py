"""Pack de diretório de trabalho em .mtz com ZIP_STORED (formato HyperOS).

HyperOS rejeita MTZs comprimidos em varios contextos. O pack gera ZIPs sem
compressão (método 0, `ZIP_STORED`) tanto no .mtz externo quanto nos ZIPs
internos (containers como `com.android.systemui`, `icons`, etc.).

Fluxo reverso do `unpack_mtz.descompactar`:
    work/base/{description.xml, com.android.systemui/, icons/, ...}
    └── empacotar → output/base.mtz
         ├── description.xml
         ├── com.android.systemui    (ZIP_STORED do conteúdo da subpasta)
         ├── icons                   (idem)
         └── wallpaper/, preview/, etc.

A lista de containers vem do manifesto `.containers` escrito por `descompactar`.
Se o manifesto não existir, detectamos containers como subpastas cujo nome
confere com pacotes Android (ex.: contém ponto, ou nomes conhecidos).
"""

from __future__ import annotations

import io
import logging
import zipfile
from pathlib import Path

log = logging.getLogger(__name__)

# Nomes conhecidos de containers de primeiro nível em .mtz HyperOS 3.
CONTAINERS_CONHECIDOS = {
    "clock_2x4",
    "icons",
    "aod",
    "lockscreen",
    "miui.systemui.plugin",
    "framework-res",
    "framework-miui-res",
}

# Pastas "normais" (não reempacotar como ZIP) que aparecem no nível raiz do .mtz.
PASTAS_NORMAIS = {"wallpaper", "preview"}


def _ler_manifesto_containers(diretorio: Path) -> list[str]:
    manifesto = diretorio / ".containers"
    if not manifesto.is_file():
        return []
    return [
        linha.strip()
        for linha in manifesto.read_text(encoding="utf-8").splitlines()
        if linha.strip()
    ]


def _detectar_containers(diretorio: Path) -> list[str]:
    """Heurística quando não há manifesto: subpastas cujo nome é um container."""
    detectados: list[str] = []
    for item in diretorio.iterdir():
        if not item.is_dir() or item.name in PASTAS_NORMAIS:
            continue
        nome = item.name
        if nome in CONTAINERS_CONHECIDOS or "." in nome:
            detectados.append(nome)
    return detectados


def _zipar_container_em_memoria(pasta_container: Path) -> bytes:
    """Empacota o conteúdo de `pasta_container` como ZIP_STORED em bytes."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_STORED) as zf:
        for arquivo in sorted(pasta_container.rglob("*")):
            if arquivo.is_file():
                rel = arquivo.relative_to(pasta_container).as_posix()
                zf.write(arquivo, rel)
    return buffer.getvalue()


def empacotar(diretorio: Path, mtz_saida: Path) -> Path:
    """Reempacota `diretorio` para .mtz em `mtz_saida` com ZIP_STORED.

    Containers (subpastas listadas no manifesto ou detectadas por heurística)
    viram ZIPs internos STORED com o nome original (sem extensão).
    """
    diretorio = Path(diretorio)
    mtz_saida = Path(mtz_saida)
    mtz_saida.parent.mkdir(parents=True, exist_ok=True)

    containers = _ler_manifesto_containers(diretorio)
    if not containers:
        containers = _detectar_containers(diretorio)
    containers_set = set(containers)

    total_arquivos = 0
    with zipfile.ZipFile(mtz_saida, "w", zipfile.ZIP_STORED) as mtz:
        for item in sorted(diretorio.iterdir()):
            if item.name == ".containers":
                continue
            if item.is_dir() and item.name in containers_set:
                dados = _zipar_container_em_memoria(item)
                mtz.writestr(item.name, dados)
                total_arquivos += 1
                log.debug(
                    "Container reempacotado: %s (%d bytes)", item.name, len(dados)
                )
            elif item.is_dir():
                for sub in sorted(item.rglob("*")):
                    if sub.is_file():
                        rel = sub.relative_to(diretorio).as_posix()
                        mtz.write(sub, rel)
                        total_arquivos += 1
            else:
                mtz.write(item, item.name)
                total_arquivos += 1

    log.info(
        "Empacotado %s (%d entradas, %d containers) em %s",
        mtz_saida.name,
        total_arquivos,
        len(containers_set),
        mtz_saida,
    )
    return mtz_saida


def main() -> None:
    import argparse

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Empacota diretório em .mtz.")
    parser.add_argument("diretorio", type=Path)
    parser.add_argument("mtz_saida", type=Path)
    args = parser.parse_args()

    empacotar(args.diretorio, args.mtz_saida)
    print(f"Gerado: {args.mtz_saida}")


if __name__ == "__main__":
    main()


# "Quod bene inceptum est, dimidium facti est." -- o que bem comeca, meio feito esta.
