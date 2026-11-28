#!/usr/bin/env python3
"""Prepara uma foto 360 (equiretangular) exportada da câmera para a web.

Gera, numa pasta de saída:
  pano.jpg   versão reduzida para o visualizador (largura máxima 8192 px)
  thumb.jpg  miniatura plana da vista frontal (para galeria e card de embed)

Uso:
  python3 scripts/preparar_foto.py FOTO_ORIGINAL.jpg PASTA_DE_SAIDA [--largura 8192]
"""
import argparse
import os
import sys

from PIL import Image

Image.MAX_IMAGE_PIXELS = None  # fotos da X6 passam de 120 megapixels


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("origem")
    ap.add_argument("destino")
    ap.add_argument("--largura", type=int, default=8192,
                    help="largura máxima do panorama (padrão 8192, limite seguro de textura em celulares)")
    ap.add_argument("--qualidade", type=int, default=82)
    args = ap.parse_args()

    im = Image.open(args.origem)
    w, h = im.size
    if w != 2 * h:
        sys.exit(f"Erro: {args.origem} tem {w}x{h}; uma foto 360 equiretangular deve ter proporção 2:1.")

    os.makedirs(args.destino, exist_ok=True)
    largura = min(args.largura, w)
    im.draft("RGB", (largura, largura // 2))  # decodifica já reduzido quando possível (mais rápido)
    im = im.convert("RGB")
    pano = im.resize((largura, largura // 2), Image.LANCZOS)
    pano_path = os.path.join(args.destino, "pano.jpg")
    # Sem EXIF/XMP: remove metadados (GPS, câmera) e o gain map HDR, que não são usados no navegador.
    pano.save(pano_path, "JPEG", quality=args.qualidade, progressive=True, optimize=True)

    # Miniatura 16:9 do centro da imagem (direção para onde a câmera "olhava").
    pw, ph = pano.size
    cw, ch = pw // 4, int(pw // 4 * 9 / 16)
    left, top = (pw - cw) // 2, (ph - ch) // 2
    thumb = pano.crop((left, top, left + cw, top + ch)).resize((800, 450), Image.LANCZOS)
    thumb_path = os.path.join(args.destino, "thumb.jpg")
    thumb.save(thumb_path, "JPEG", quality=80, progressive=True, optimize=True)

    for p in (pano_path, thumb_path):
        print(f"{p}: {os.path.getsize(p) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
