"""Bypass para .mtz com offsets da central directory mentirosos (proteção Xiaomi).

O `.mtz` do HyperOS protegido tem duas sabotagens: (1) `header_offset` da CD
deslocado ~1003 bytes em relação aos locais reais; (2) `compress_size` zerado
no local header — o valor verdadeiro só aparece no data descriptor
(`PK\\x07\\x08`) que vem DEPOIS dos dados comprimidos.

Contornamos varrendo o arquivo por assinaturas e casando entradas por nome
contra a CD (que continua confiável para nomes e CRCs).
"""

from __future__ import annotations

import logging
import re
import struct
import zipfile
import zlib
from pathlib import Path

ASSINATURA_LOCAL_HEADER = b"PK\x03\x04"
ASSINATURA_DATA_DESCRIPTOR = b"PK\x07\x08"
ASSINATURA_CENTRAL_DIR = b"PK\x01\x02"
FLAG_DATA_DESCRIPTOR = 0x0008

log = logging.getLogger(__name__)


def _ler_local_header(mtz: bytes, offset: int) -> dict[str, object] | None:
    """Decodifica um local header em `offset`. Retorna `None` se inválido."""
    if mtz[offset : offset + 4] != ASSINATURA_LOCAL_HEADER:
        return None
    fixed = mtz[offset : offset + 30]
    if len(fixed) < 30:
        return None
    flag = struct.unpack("<H", fixed[6:8])[0]
    method = struct.unpack("<H", fixed[8:10])[0]
    compress_size = struct.unpack("<I", fixed[18:22])[0]
    uncompress_size = struct.unpack("<I", fixed[22:26])[0]
    fname_len = struct.unpack("<H", fixed[26:28])[0]
    extra_len = struct.unpack("<H", fixed[28:30])[0]
    nome_bytes = mtz[offset + 30 : offset + 30 + fname_len]
    try:
        nome = nome_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return None
    offset_fixo = offset + 30
    offset_dados = offset_fixo + fname_len + extra_len
    return {
        "offset": offset,
        "offset_pos_fixo": offset_fixo,
        "offset_dados": offset_dados,
        "flag": flag,
        "method": method,
        "compress_size": compress_size,
        "uncompress_size": uncompress_size,
        "nome": nome,
    }


def _mapear_headers_raiz(mtz: bytes) -> dict[str, dict[str, object]]:
    """Varre o arquivo inteiro e devolve só os headers de nível raiz.

    Critério: `flag & 0x0008` ligado e tamanhos zerados no local header
    (assinatura típica das entradas sabotadas do .mtz protegido).
    """
    mapa: dict[str, dict[str, object]] = {}
    for match in re.finditer(re.escape(ASSINATURA_LOCAL_HEADER), mtz):
        header = _ler_local_header(mtz, match.start())
        if header is None:
            continue
        if not (header["flag"] & FLAG_DATA_DESCRIPTOR):
            continue
        if header["compress_size"] != 0 or header["uncompress_size"] != 0:
            continue
        mapa[str(header["nome"])] = header
    return mapa


def _ler_data_descriptor(
    mtz: bytes,
    offset_dados: int,
    csize_hint: int = 0,
) -> tuple[int, int, int] | None:
    """Localiza o data descriptor após `offset_dados`.

    Se `csize_hint > 0` (valor da central directory), tenta primeiro o offset
    exato `offset_dados + csize_hint` — isso evita falso positivo em arquivos
    grandes onde `PK\\x07\\x08` pode aparecer coincidentemente nos bytes DEFLATE
    comprimidos. Fallback: primeira ocorrência após `offset_dados`.
    """
    if csize_hint > 0:
        pos_esperado = offset_dados + csize_hint
        if mtz[pos_esperado : pos_esperado + 4] == ASSINATURA_DATA_DESCRIPTOR:
            crc32 = struct.unpack("<I", mtz[pos_esperado + 4 : pos_esperado + 8])[0]
            return pos_esperado, csize_hint, crc32

    pos = mtz.find(ASSINATURA_DATA_DESCRIPTOR, offset_dados)
    if pos < 0 or pos + 16 > len(mtz):
        return None
    crc32 = struct.unpack("<I", mtz[pos + 4 : pos + 8])[0]
    compress_size = pos - offset_dados
    return pos, compress_size, crc32


def _descomprimir(dados: bytes, metodo: int) -> bytes:
    """Tenta descomprimir; se DEFLATE falhar, cai para STORED com busca de PK.

    Os `.mtz` protegidos marcam tudo como DEFLATE na CD, mas os ZIPs-container
    aninhados (icons, com.android.systemui, lockscreen, etc.) estão na verdade
    STORED. O início do ZIP aninhado pode vir alguns bytes depois do começo dos
    dados (Xiaomi deixa padding/lixo entre header e ZIP real), então buscamos
    `PK\\x03\\x04` nos primeiros 64 bytes e cortamos daí.
    """
    if metodo == zipfile.ZIP_STORED:
        return dados
    if metodo == zipfile.ZIP_DEFLATED:
        try:
            return zlib.decompress(dados, -zlib.MAX_WBITS)
        except zlib.error as e:
            inicio_pk = dados[:64].find(ASSINATURA_LOCAL_HEADER)
            if inicio_pk >= 0:
                log.debug(
                    "DEFLATE falhou (%s); tratando como STORED a partir do byte %d",
                    e,
                    inicio_pk,
                )
                return dados[inicio_pk:]
            raise
    raise ValueError(f"Método de compressão não suportado: {metodo}")


def bypass_unpack(
    mtz_path: Path,
    destino: Path,
    validar_crc: bool = True,
) -> dict[str, object]:
    """Extrai um .mtz protegido via scan de assinaturas + casamento por nome."""
    destino.mkdir(parents=True, exist_ok=True)
    mtz = mtz_path.read_bytes()

    with zipfile.ZipFile(mtz_path, "r") as zf:
        infos = [i for i in zf.infolist() if not i.is_dir()]

    mapa_raiz = _mapear_headers_raiz(mtz)
    log.info(
        "Headers de nível raiz encontrados: %d (esperado: %d)",
        len(mapa_raiz),
        len(infos),
    )

    relatorio: dict[str, object] = {
        "extraidos": 0,
        "falhados": [],
        "crc_invalido": [],
    }

    for info in infos:
        nome = info.filename
        header = mapa_raiz.get(nome)
        if header is None:
            log.warning("Header local não localizado para %s", nome)
            relatorio["falhados"].append((nome, "header não achado no scan"))
            continue

        offset_dados = int(header["offset_dados"])
        desc = _ler_data_descriptor(mtz, offset_dados, csize_hint=info.compress_size)
        if desc is None:
            log.warning("Data descriptor ausente para %s", nome)
            relatorio["falhados"].append((nome, "data descriptor ausente"))
            continue
        _, compress_size, crc_descriptor = desc

        dados_comprimidos = mtz[offset_dados : offset_dados + compress_size]
        try:
            dados = _descomprimir(dados_comprimidos, int(header["method"]))
        except Exception as e:
            log.warning("Decompressão falhou em %s: %s", nome, e)
            relatorio["falhados"].append((nome, f"decompressão: {e}"))
            continue

        crc_esperado = info.CRC or crc_descriptor
        if validar_crc and crc_esperado and zlib.crc32(dados) != crc_esperado:
            log.warning("CRC32 inválido para %s", nome)
            relatorio["crc_invalido"].append(nome)

        saida = destino / nome
        saida.parent.mkdir(parents=True, exist_ok=True)
        saida.write_bytes(dados)
        relatorio["extraidos"] = int(relatorio["extraidos"]) + 1
        log.info("Extraído: %s (%d bytes)", nome, len(dados))

    return relatorio


def main() -> None:
    import argparse

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser(description="Bypass de .mtz protegido.")
    parser.add_argument("mtz", type=Path)
    parser.add_argument("destino", type=Path)
    parser.add_argument("--no-crc", action="store_true")
    args = parser.parse_args()

    rel = bypass_unpack(args.mtz, args.destino, validar_crc=not args.no_crc)
    print(
        f"Extraídos: {rel['extraidos']}  ·  "
        f"Falhados: {len(rel['falhados'])}  ·  "
        f"CRC inválido: {len(rel['crc_invalido'])}"
    )
    if rel["falhados"]:
        for nome, motivo in rel["falhados"]:
            print(f"  - {nome}: {motivo}")


if __name__ == "__main__":
    main()


# "Per aspera ad astra." -- pelos caminhos ásperos chega-se às estrelas.
