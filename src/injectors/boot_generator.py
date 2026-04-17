"""Converte um GIF em `bootanimation.zip` no formato Android.

Formato esperado pelo Android (e aceito pelo HyperOS):

    bootanimation.zip (ZIP_STORED)
    ├── desc.txt             # "WIDTH HEIGHT FPS\\np 0 0 part0\\n"
    └── part0/
        ├── 0001.png
        ├── 0002.png
        └── ...

Referência: https://android.googlesource.com/platform/frameworks/base/+/master/cmds/bootanimation/FORMAT.md
"""

from __future__ import annotations

import io
import logging
import zipfile
from pathlib import Path

from PIL import Image, ImageSequence

log = logging.getLogger(__name__)

LIMITE_FRAMES = 120


def _extrair_frames(gif_path: Path, limite: int = LIMITE_FRAMES) -> list[Image.Image]:
    """Extrai até `limite` frames do GIF em modo RGB (sem transparência).

    HyperOS esperava PNGs opacos — converter para RGB evita artefatos no boot.
    """
    with Image.open(gif_path) as gif:
        frames: list[Image.Image] = []
        for i, frame in enumerate(ImageSequence.Iterator(gif)):
            if i >= limite:
                log.warning(
                    "GIF tem mais que %d frames; truncado no frame %d",
                    limite,
                    limite,
                )
                break
            frames.append(frame.convert("RGB").copy())
    if not frames:
        raise ValueError(f"Nenhum frame extraído de {gif_path}")
    return frames


def gerar_bootanimation(
    gif_path: Path,
    saida: Path,
    fps: int = 30,
    limite_frames: int = LIMITE_FRAMES,
) -> Path:
    """Converte um GIF em `bootanimation.zip`.

    Args:
        gif_path: arquivo .gif de origem.
        saida: caminho do `bootanimation.zip` resultante.
        fps: frames por segundo (padrão 30).
        limite_frames: máximo de frames a incluir (evita .zip gigantes).

    Returns:
        Path do `bootanimation.zip` gerado.
    """
    frames = _extrair_frames(gif_path, limite=limite_frames)
    largura, altura = frames[0].size

    desc = f"{largura} {altura} {fps}\np 0 0 part0\n"

    saida.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(saida, "w", zipfile.ZIP_STORED) as zf:
        zf.writestr("desc.txt", desc)
        for i, frame in enumerate(frames, start=1):
            buffer = io.BytesIO()
            frame.save(buffer, format="PNG", optimize=True)
            zf.writestr(f"part0/{i:04d}.png", buffer.getvalue())

    log.info(
        "bootanimation.zip: %d frames %dx%d @ %d fps em %s",
        len(frames),
        largura,
        altura,
        fps,
        saida,
    )
    return saida


def main() -> None:
    import argparse

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Gera bootanimation.zip a partir de GIF.")
    parser.add_argument("gif", type=Path)
    parser.add_argument("saida", type=Path)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--limite", type=int, default=LIMITE_FRAMES)
    args = parser.parse_args()

    gerar_bootanimation(args.gif, args.saida, fps=args.fps, limite_frames=args.limite)
    print(f"Gerado: {args.saida}")


if __name__ == "__main__":
    main()


# "Tempus edax rerum." -- o tempo, devorador de todas as coisas.
