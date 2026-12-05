#!/usr/bin/env python3
"""Converte o PNG gerado (matriz) em WebP leve para subir ao site.

Regra de formato: toda imagem é GERADA e GUARDADA em PNG (matriz, sem perda);
o que sobe para o site é sempre WebP. O PNG nunca é enviado nem apagado.

Uso:
  python3 png_para_webp.py imgs/slug.png [outro.png ...]          # grava imgs/slug.webp
  python3 png_para_webp.py imgs/ --largura 1200 --qualidade 80    # pasta inteira

Padrão: largura máxima 1200 px (mínimo do Google Discover; mantém a proporção),
qualidade 80, canal alfa preservado. Imagem mais estreita que o limite não é ampliada.
Saída: uma linha por arquivo (origem -> destino, KB antes/depois). Código 1 se algum falhar.
"""
import argparse
import sys
from pathlib import Path

from PIL import Image


def converter(src: Path, largura: int, qualidade: int) -> Path:
    dst = src.with_suffix(".webp")
    with Image.open(src) as im:
        im.load()
        tem_alfa = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        im = im.convert("RGBA" if tem_alfa else "RGB")
        if im.width > largura:
            alt = round(im.height * largura / im.width)
            im = im.resize((largura, alt), Image.LANCZOS)
        im.save(dst, "WEBP", quality=qualidade, method=6)
    return dst


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("caminhos", nargs="+")
    ap.add_argument("--largura", type=int, default=1200)
    ap.add_argument("--qualidade", type=int, default=80)
    a = ap.parse_args()

    arquivos = []
    for c in a.caminhos:
        p = Path(c)
        arquivos += sorted(p.glob("*.png")) if p.is_dir() else [p]

    falhas = 0
    for src in arquivos:
        try:
            dst = converter(src, a.largura, a.qualidade)
            print(f"{src} -> {dst}  {src.stat().st_size // 1024}KB -> {dst.stat().st_size // 1024}KB")
        except Exception as e:  # um arquivo ruim não derruba o lote
            falhas += 1
            print(f"FALHOU {src}: {e}", file=sys.stderr)
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
