#!/usr/bin/env python3
"""Conferencia automatica de um lote de capas antes de subir, e folhas de revisao para o olho humano.

Checagens por arquivo (reprovam):
  - dimensao diferente da do acervo (padrao 1536x1024; CAPA_LARGURA/CAPA_ALTURA)
  - canal alfa ou pixels transparentes (achatar sobre branco, nunca descartar o alfa)
  - imagem quase vazia (gerador devolveu quadro liso)
  - quase identica a outra capa do lote ou a uma imagem de --contra (copia de imagem antiga)

A vinheta escura nos cantos nasce de descartar o alfa; a checagem de transparencia pega a causa (medir cantos
confunde vinheta com papel preto legitimo). O que o script NAO ve, e por isso as folhas existem: objeto duplicado ou fundido, logo repetido,
inventado ou fora das cores oficiais, letra solta, pessoa reconhecivel, falta do elemento em cor natural.

Uso:
  python3 conferir_capas.py PASTA [--contra PASTA2] [--folhas SAIDA] [--por-folha 12]
Saida: relatorio no terminal, SAIDA/reprovadas.json e SAIDA/folha-NNN.jpg (miniaturas com rotulo).
Somente leitura sobre as capas: nada e movido nem apagado.
"""
import argparse, glob, json, os, sys
from PIL import Image, ImageDraw

EXT = (".png", ".jpg", ".jpeg", ".webp")
LARGURA, ALTURA = int(os.environ.get("CAPA_LARGURA", 1536)), int(os.environ.get("CAPA_ALTURA", 1024))


def miniatura(im):
    return list(im.convert("L").resize((32, 32)).getdata())


def distancia(a, b):
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)


def conferir(caminho):
    problemas = []
    im = Image.open(caminho)
    if im.size != (LARGURA, ALTURA):
        problemas.append(f"dimensao {im.size[0]}x{im.size[1]}")
    if im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info:
        alfa = im.convert("RGBA").getchannel("A")
        if alfa.getextrema()[0] < 255:
            problemas.append("tem transparencia (achatar sobre branco)")
    rgb = im.convert("RGB")
    lo, hi = rgb.convert("L").resize((64, 64)).getextrema()
    if hi - lo < 30:
        problemas.append("quase vazia (sem contraste)")
    return problemas, miniatura(rgb)


def folhas(itens, saida, por_folha):
    cols, lado_w, lado_h, rot = 4, 384, 256, 22
    for n in range(0, len(itens), por_folha):
        grupo = itens[n:n + por_folha]
        linhas = (len(grupo) + cols - 1) // cols
        folha = Image.new("RGB", (cols * lado_w, linhas * (lado_h + rot)), "white")
        d = ImageDraw.Draw(folha)
        for k, (caminho, problemas) in enumerate(grupo):
            x, y = (k % cols) * lado_w, (k // cols) * (lado_h + rot)
            folha.paste(Image.open(caminho).convert("RGB").resize((lado_w, lado_h)), (x, y + rot))
            d.text((x + 4, y + 4), os.path.basename(caminho)[:52], fill="red" if problemas else "black")
        folha.save(os.path.join(saida, f"folha-{n // por_folha + 1:03d}.jpg"), quality=85)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta")
    ap.add_argument("--contra", help="pasta com imagens antigas para detectar copia")
    ap.add_argument("--folhas", help="pasta de saida das folhas de revisao e do relatorio")
    ap.add_argument("--por-folha", type=int, default=12)
    a = ap.parse_args()
    arquivos = sorted(f for f in glob.glob(os.path.join(a.pasta, "*")) if f.lower().endswith(EXT))
    if not arquivos:
        sys.exit("nenhuma imagem na pasta")
    res, minis = {}, {}
    for f in arquivos:
        try:
            res[f], minis[f] = conferir(f)
        except Exception as e:
            res[f], minis[f] = [f"ilegivel: {e}"], None
    # quase identicas dentro do lote (copia de outra capa)
    vistos = [f for f in arquivos if minis[f]]
    for i, f in enumerate(vistos):
        for g in vistos[i + 1:]:
            if distancia(minis[f], minis[g]) < 6:
                res[g].append(f"quase identica a {os.path.basename(f)}")
    if a.contra:
        antigas = [g for g in glob.glob(os.path.join(a.contra, "*")) if g.lower().endswith(EXT)]
        mini_antigas = {g: miniatura(Image.open(g).convert("RGB")) for g in antigas}
        for f in vistos:
            for g, m in mini_antigas.items():
                if os.path.basename(g) != os.path.basename(f) and distancia(minis[f], m) < 6:
                    res[f].append(f"quase identica a imagem antiga {os.path.basename(g)}")
                    break
    reprovadas = {os.path.basename(f): p for f, p in res.items() if p}
    print(f"conferidas {len(arquivos)} | reprovadas {len(reprovadas)}")
    for nome, p in reprovadas.items():
        print(f"  {nome}: {'; '.join(p)}")
    if a.folhas:
        os.makedirs(a.folhas, exist_ok=True)
        json.dump(reprovadas, open(os.path.join(a.folhas, "reprovadas.json"), "w"), ensure_ascii=False, indent=1)
        folhas([(f, res[f]) for f in arquivos], a.folhas, a.por_folha)
        print(f"folhas em {a.folhas} (rotulo vermelho = reprovada na checagem automatica)")


if __name__ == "__main__":
    main()
