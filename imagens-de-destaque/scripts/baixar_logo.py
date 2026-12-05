#!/usr/bin/env python3
"""Baixa o logo oficial de uma marca e instala no acervo de logos.

Quando usar: capa de noticia de fato de marca precisa do logo de uma marca que nao esta na pasta de logos
($LOGOS_DIR, padrao $ATIVOS_DIR/midia/logos-de-ferramentas). Confira antes com --existe.

Download e uma acao com permissao: o script so instala com --confirmo, depois de o usuario aprovar a marca, a fonte
e o arquivo (ou de ele ter registrado uma autorizacao permanente nas regras do projeto, com estes mesmos limites).

Limites (a autorizacao vale so dentro deles):
  - fonte: Wikimedia Commons ou pagina/kit oficial da propria marca (passe --url do kit ou do arquivo);
  - so logo da marca, em SVG (ou PNG quando nao ha SVG), pequeno (limite de 3 MB);
  - uso nominativo: nao altera cor nem proporcao (so acrescenta viewBox quando falta, sem mudar o desenho);
  - nada de login, cadastro, aceite de termos nem arquivo de fonte nao oficial;
  - tudo fica registrado: manifesto CSV em $ATIVOS_DIR/_manifestos/<data>/ e entrada no logos.json.

Uso:
  python3 baixar_logo.py --existe "Braze"
  python3 baixar_logo.py "Marca Exemplo" --categoria "CRM e automação de marketing" [--dominio exemplo.com] [--arquivo marca-exemplo__oficial.svg] --confirmo
  python3 baixar_logo.py "Outra Marca" --categoria Produtividade --url https://exemplo.com/brand/logo.svg --confirmo
Sem --url, busca no Commons e mostra os candidatos; --escolha N instala o candidato N (olhe o desenho antes).
"""
import argparse, csv, datetime, json, os, re, sys, time, unicodedata, urllib.parse, urllib.request

ATIVOS = os.path.abspath(os.environ.get("ATIVOS_DIR") or os.path.join(os.environ.get("PROJETO_RAIZ") or os.getcwd(), "ativos"))
ACERVO = os.path.abspath(os.environ.get("LOGOS_DIR") or os.path.join(ATIVOS, "midia", "logos-de-ferramentas"))
MANIFESTOS = os.path.join(ATIVOS, "_manifestos")
UA = os.environ.get("ACERVO_UA") or "Mozilla/5.0 (compatible; LogoFetch/1.0)"
LIMITE = 3 * 1024 * 1024


def slug(s):
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def get(url, tentativas=3):
    for n in range(tentativas):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                dado = r.read(LIMITE + 1)
            if len(dado) > LIMITE:
                sys.exit(f"arquivo maior que {LIMITE // 1024 // 1024} MB: {url}")
            if b"Wikimedia Error" in dado[:400]:
                raise RuntimeError("limite de requisicoes do Commons")
            return dado
        except Exception as e:
            if n == tentativas - 1:
                sys.exit(f"falha ao baixar {url}: {e}")
            time.sleep(8)


def existe(marca):
    k = slug(marca).replace("-", "")
    achados = []
    for pasta, _, arqs in os.walk(ACERVO):
        if "_descartar" in pasta:
            continue
        for a in arqs:
            if a.lower().endswith((".svg", ".png")) and k in re.sub(r"[^a-z0-9]", "", a.lower()):
                achados.append(os.path.relpath(os.path.join(pasta, a), ACERVO))
    return sorted(achados)


def candidatos(marca):
    q = urllib.parse.quote(f"{marca} logo filetype:drawing")
    r = json.loads(get(f"https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch={q}&srnamespace=6&srlimit=10&format=json"))
    return [x["title"].replace("File:", "") for x in r["query"]["search"]]


def com_viewbox(svg):
    """Acrescenta viewBox quando falta (sem ele o SVG largo sai cortado ao virar referencia). Nao muda o desenho."""
    t = svg.decode("utf-8", "ignore")
    m = re.search(r"<svg\b[^>]*>", t, re.S)
    if not m or "viewBox" in m.group(0):
        return svg
    w = re.search(r'\swidth="([\d.]+)', m.group(0)); h = re.search(r'\sheight="([\d.]+)', m.group(0))
    if not (w and h):
        return svg
    return t.replace(m.group(0), m.group(0)[:-1] + f' viewBox="0 0 {w.group(1)} {h.group(1)}">', 1).encode("utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("marca")
    ap.add_argument("--existe", action="store_true", help="so confere se o acervo ja tem a marca")
    ap.add_argument("--categoria", help="pasta do acervo (ex.: 'Big techs')")
    ap.add_argument("--dominio")
    ap.add_argument("--arquivo", help="nome do arquivo (padrao: <marca>__oficial.svg)")
    ap.add_argument("--url", help="URL do arquivo oficial (kit da marca) em vez de buscar no Commons")
    ap.add_argument("--escolha", type=int, help="numero do candidato do Commons a instalar")
    ap.add_argument("--confirmo", action="store_true", help="o usuario aprovou este download (obrigatorio para instalar)")
    a = ap.parse_args()

    ja = existe(a.marca)
    if a.existe or ja:
        print("acervo ja tem:" if ja else "acervo nao tem a marca", *ja, sep="\n  ")
        if a.existe or not a.url and a.escolha is None:
            return
    if not a.categoria:
        sys.exit("informe --categoria (pasta do acervo)")
    if (a.url or a.escolha is not None) and not a.confirmo:
        sys.exit("download precisa de aprovacao do usuario: confirme marca, fonte e arquivo e rode de novo com --confirmo")
    if a.url:
        url, origem = a.url, a.url
        ext = os.path.splitext(urllib.parse.urlparse(a.url).path)[1].lower() or ".svg"
    else:
        cand = candidatos(a.marca)
        if a.escolha is None:
            print("candidatos no Commons (confira o desenho e rode de novo com --escolha N):")
            for n, c in enumerate(cand, 1):
                print(f"  {n}. {c}  https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(c.replace(' ', '_'))}")
            return
        nome = cand[a.escolha - 1].replace(" ", "_")
        url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(nome)
        origem = "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(nome); ext = os.path.splitext(nome)[1].lower() or ".svg"
    dado = get(url)
    if ext == ".svg":
        if b"<svg" not in dado[:2000]:
            sys.exit("o arquivo baixado nao e um SVG")
        dado = com_viewbox(dado)
    arq = a.arquivo or f"{slug(a.marca)}__oficial{ext}"
    pasta = os.path.join(ACERVO, a.categoria); os.makedirs(pasta, exist_ok=True)
    dest = os.path.join(pasta, arq)
    if os.path.exists(dest):
        sys.exit(f"ja existe {dest}; mova o antigo para a Lixeira antes de substituir")
    open(dest, "wb").write(dado)
    hoje = datetime.date.today().isoformat()
    lj = os.path.join(ACERVO, "logos.json"); d = json.load(open(lj, encoding="utf-8")) if os.path.exists(lj) else []
    if a.marca not in {x["nome"] for x in d}:
        d.append({"nome": a.marca, "categoria": a.categoria, "dominio": a.dominio, "mencoes": 0, "arquivos": [arq], "fonte": origem,
                  "marca_guia": None, "origem_" + hoje.replace("-", "_"): {"fonte": origem, "baixado_em": hoje, "arquivo": arq,
                  "nota": "logo oficial baixado para capa de noticia de fato de marca; uso nominativo; download aprovado pelo usuario"}})
        json.dump(d, open(lj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    mf = os.path.join(MANIFESTOS, hoje); os.makedirs(mf, exist_ok=True)
    novo = not os.path.exists(os.path.join(mf, "logos-baixados-noticias.csv"))
    with open(os.path.join(mf, "logos-baixados-noticias.csv"), "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if novo:
            w.writerow(["marca", "categoria", "arquivo", "fonte", "baixado_em", "bytes"])
        w.writerow([a.marca, a.categoria, arq, origem, hoje, len(dado)])
    print(f"instalado: {os.path.relpath(dest, ACERVO)} ({len(dado)} bytes) | fonte: {origem}")
    print("proximo passo: conferir a referencia (rodar_codex.ref_png) e usar o caminho relativo em logo_arquivo")


if __name__ == "__main__":
    main()
