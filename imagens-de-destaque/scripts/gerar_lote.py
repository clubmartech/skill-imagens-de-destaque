#!/usr/bin/env python3
"""Gera imagens de destaque via Codex CLI, em lote.

Uma chamada `codex exec` por imagem, sequencial: o Codex nao paraleliza bem
geracao de imagem, e lotes grandes disparados de uma vez sobrecarregam e
derrubam parte do lote sem aviso claro. Pula o que ja existe E esta valido,
para ser re-executavel sem custo duplicado.

Duas garantias que o lote depende:
  - Nenhuma falha de uma imagem derruba o lote. Timeout, codex ausente ou
    erro inesperado viram `{slug}.erro.log` e o lote segue.
  - "Arquivo existe" nao e' "imagem valida". Todo PNG e' conferido (assinatura,
    IHDR, IEND e dimensao); o que reprova vai para `imgs/_invalidos/` e volta
    a contar como pendente, em vez de virar permanente por causa da
    idempotencia.

Espera um `plano.json` na mesma pasta deste script (ou passado via --plano),
um objeto por slug: {"slug": {"prompt": "...", "alt": "...", "title": "...", ...}}.
Só o campo "prompt" é obrigatório para a geração em si — os demais (alt, title,
description) servem para a etapa de associação no CMS (WordPress, Webflow, Ghost...), feita à parte.

Uso:  python3 gerar_lote.py                    (todos os pendentes)
      python3 gerar_lote.py <slug> [<slug> ...] (slugs especificos)
      python3 gerar_lote.py --lote 5            (5 primeiros pendentes)
      python3 gerar_lote.py --plano outro.json  (plano em outro arquivo)
"""
import argparse
import datetime
import json
import os
import struct
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))

LARGURA = int(os.environ.get("CAPA_LARGURA", 1536))   # dimensao do acervo (3:2) — ver SKILL.md antes de mudar
ALTURA = int(os.environ.get("CAPA_ALTURA", 1024))
MIN_BYTES = 50 * 1024             # abaixo disso o PNG saiu truncado ou vazio
TIMEOUT = 900                     # geracao as vezes demora; intencional

# Quem desenha e a ferramenta de imagem embutida do Codex; o modelo so repassa o prompt e salva o arquivo.
# Modelos menores gastam menos cota com a mesma imagem, mas as vezes reescrevem o prompt (cerca de 1 em 4);
# o lote confere no log da sessao e refaz com a RESERVA quando isso acontece. Troque pelos que sua conta aceita.
MODELO = os.environ.get("CODEX_MODELO", "gpt-5.6-luna")
RESERVA = os.environ.get("CODEX_MODELO_RESERVA", "gpt-6-astra")

INSTRUCAO = (
    "Chame a ferramenta de geracao de imagem uma unica vez, passando o prompt abaixo EXATAMENTE como esta, "
    "caractere por caractere: nao resuma, nao traduza, nao reescreva e nao acrescente nada.\n\n{prompt}\n\n"
    "Proporcao 3:2 (paisagem, {largura}x{altura}). Salve o PNG em {destino} "
    "com esse nome exato. Responda apenas com o caminho."
)


def prompt_fiel(destino, prompt, desde):
    """Confere no log da sessao do Codex se o prompt chegou literal ao gerador de imagem.

    A imagem salva vem da ultima chamada (o agente as vezes chama duas vezes).
    True/False quando acha a chamada; None quando nao acha o log (nao bloqueia).
    """
    import glob
    sessoes = [f for f in glob.glob(os.path.expanduser("~/.codex/sessions/*/*/*/*.jsonl"))
               if os.path.getmtime(f) >= desde - 5]
    for f in sorted(sessoes, key=os.path.getmtime, reverse=True):
        texto = open(f, encoding="utf-8", errors="ignore").read()
        if destino not in texto:
            continue
        ultima = None
        for linha in texto.splitlines():
            try:
                p = json.loads(linha).get("payload", {})
            except ValueError:
                continue
            entrada = p.get("input", "") if p.get("type") == "custom_tool_call" else ""
            if "image_gen__imagegen(" in entrada:
                ultima = entrada
        if ultima is not None:
            return prompt[:200] in ultima and prompt[-120:] in ultima
    return None


def carregar_plano(caminho):
    if not os.path.exists(caminho):
        sys.exit(
            f"Nao encontrei {caminho}.\n"
            "Crie um plano.json com um objeto por slug, campo obrigatorio "
            '"prompt". Ver SKILL.md para o formato completo e o template '
            "de prompt esperado."
        )
    return json.load(open(caminho, encoding="utf-8"))


def conferir_png(caminho):
    """(valido, descricao). Le a assinatura, o IHDR e o IEND — sem dependencia.

    Um PNG truncado tem cabecalho correto e IHDR plausivel: so a falta do
    chunk final denuncia. E dimensao errada so aparece na etapa de upload,
    tarde demais, se ninguem conferir aqui.
    """
    if not os.path.exists(caminho):
        return False, "ausente"
    tam = os.path.getsize(caminho)
    if tam < MIN_BYTES:
        return False, f"{tam} bytes — truncado ou vazio"
    try:
        with open(caminho, "rb") as f:
            cab = f.read(33)
            f.seek(-12, os.SEEK_END)
            fim = f.read(12)
    except OSError as e:
        return False, f"ilegivel ({e})"
    if len(cab) < 33 or cab[:8] != b"\x89PNG\r\n\x1a\n" or cab[12:16] != b"IHDR":
        return False, "nao e' PNG (assinatura ou IHDR invalido)"
    if b"IEND" not in fim:
        return False, "PNG sem chunk IEND — arquivo cortado antes do fim"
    larg, alt = struct.unpack(">II", cab[16:24])
    if (larg, alt) != (LARGURA, ALTURA):
        return False, f"{larg}x{alt}, esperado {LARGURA}x{ALTURA}"
    return True, f"{larg}x{alt}  {tam / 1024:.0f}KB"


def quarentenar(caminho, motivo, imgs_dir):
    """Tira o arquivo reprovado do caminho da idempotencia, sem apagar nada."""
    pasta = os.path.join(imgs_dir, "_invalidos")
    os.makedirs(pasta, exist_ok=True)
    carimbo = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    base = os.path.basename(caminho)[:-4]
    alvo = os.path.join(pasta, f"{base}.{carimbo}.png")
    os.replace(caminho, alvo)
    with open(alvo[:-4] + ".motivo.txt", "w") as f:
        f.write(motivo + "\n")
    return alvo


def pendentes(plano, imgs_dir):
    """Pendente e' o que nao existe ou o que existe invalido."""
    fora = []
    for s in plano:
        ok, _ = conferir_png(os.path.join(imgs_dir, s + ".png"))
        if not ok:
            fora.append(s)
    return fora


def registrar_erro(imgs_dir, slug, motivo, stdout="", stderr=""):
    with open(os.path.join(imgs_dir, slug + ".erro.log"), "w") as f:
        f.write(motivo + "\n")
        if stdout or stderr:
            f.write("\n=== STDOUT ===\n" + stdout[-4000:])
            f.write("\n=== STDERR ===\n" + stderr[-2000:])


def gerada_agora(destino, desde):
    """Quando o gerador devolve vazio, o agente as vezes copia uma imagem antiga (outra capa ou outra sessao)
    para o destino. Vale so se a imagem bater visualmente com uma criada pelo gerador
    nesta execucao. Sem Pillow, nao bloqueia."""
    try:
        from PIL import Image
    except ImportError:
        return True
    import glob

    def mini(p):
        return list(Image.open(p).convert("L").resize((32, 32)).getdata())

    alvo = mini(destino)
    for f in glob.glob(os.path.expanduser("~/.codex/generated_images/*/*.png")):
        if os.path.getmtime(f) >= desde - 5:
            m = mini(f)
            if sum(abs(a - b) for a, b in zip(alvo, m)) / len(m) < 6:
                return True
    return False


def gerar(slug, plano, imgs_dir, modelo=MODELO):
    destino = os.path.join(imgs_dir, slug + ".png")

    ok, nota = conferir_png(destino)
    if ok:
        print(f"  [ja existe] {slug}  {nota}")
        return True
    if os.path.exists(destino):
        # existe mas reprovou: sai da frente para nao virar permanente
        alvo = quarentenar(destino, nota, imgs_dir)
        print(f"  [invalido ] {slug}  {nota} — movido para {os.path.relpath(alvo, imgs_dir)}")

    if slug not in plano:
        print(f"  [sem plano] {slug} — nao encontrado no plano.json")
        return False

    msg = INSTRUCAO.format(
        prompt=plano[slug]["prompt"], destino=destino, largura=LARGURA, altura=ALTURA
    )
    t0 = time.time()
    # Nenhuma falha de um item pode derrubar o lote: timeout, codex ausente e
    # qualquer erro inesperado viram erro.log e a proxima imagem segue.
    try:
        r = subprocess.run(
            ["codex", "exec", "-m", modelo, "--skip-git-repo-check", "--sandbox", "workspace-write", msg],
            cwd=imgs_dir,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
        )
        saida, erro = r.stdout, r.stderr
    except subprocess.TimeoutExpired as e:
        dt = time.time() - t0
        print(f"  [TIMEOUT] {slug}  {dt:.0f}s (limite {TIMEOUT}s)")
        registrar_erro(
            imgs_dir, slug, f"timeout de {TIMEOUT}s estourado",
            (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or ""),
            (e.stderr or b"").decode("utf-8", "replace") if isinstance(e.stderr, bytes) else (e.stderr or ""),
        )
        return False
    except FileNotFoundError:
        print(f"  [FALHOU ] {slug}  — comando `codex` nao encontrado no PATH")
        registrar_erro(imgs_dir, slug, "comando `codex` nao encontrado no PATH")
        return False
    except Exception as e:  # nao previsto: registra e segue, nunca derruba o lote
        dt = time.time() - t0
        print(f"  [FALHOU ] {slug}  {dt:.0f}s  {type(e).__name__}: {e}")
        registrar_erro(imgs_dir, slug, f"{type(e).__name__}: {e}")
        return False

    dt = time.time() - t0
    ok, nota = conferir_png(destino)
    if ok and not gerada_agora(destino, t0):
        alvo = quarentenar(destino, f"{modelo} copiou uma imagem antiga em vez de gerar", imgs_dir)
        print(f"  [COPIADA ] {slug}  {os.path.relpath(alvo, imgs_dir)}")
        if modelo != RESERVA:
            return gerar(slug, plano, imgs_dir, RESERVA)
        ok, nota = False, "imagem copiada, nao gerada"
    if ok and modelo != RESERVA and prompt_fiel(destino, plano[slug]["prompt"], t0) is False:
        alvo = quarentenar(destino, f"prompt reescrito pelo {modelo}", imgs_dir)
        print(f"  [REESCRITO] {slug}  {modelo} alterou o prompt — {os.path.relpath(alvo, imgs_dir)}; refazendo com {RESERVA}")
        return gerar(slug, plano, imgs_dir, RESERVA)
    print(f"  [{'OK     ' if ok else 'FALHOU '}] {slug}  {dt:.0f}s  {nota}  [{modelo}]")
    if not ok:
        motivo = f"imagem reprovou na conferencia: {nota}"
        if os.path.exists(destino):
            alvo = quarentenar(destino, motivo, imgs_dir)
            motivo += f" (arquivo em {os.path.relpath(alvo, imgs_dir)})"
        registrar_erro(imgs_dir, slug, motivo, saida, erro)
    elif os.path.exists(os.path.join(imgs_dir, slug + ".erro.log")):
        os.remove(os.path.join(imgs_dir, slug + ".erro.log"))  # tentativa anterior falhou, esta deu certo
    return ok


def main():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--plano", default=os.path.join(AQUI, "plano.json"))
    ap.add_argument("--lote", type=int, default=None)
    ap.add_argument("slugs", nargs="*")
    args = ap.parse_args()

    plano = carregar_plano(args.plano)
    imgs_dir = os.path.join(os.path.dirname(os.path.abspath(args.plano)), "imgs")
    os.makedirs(imgs_dir, exist_ok=True)

    if args.lote is not None:
        alvos = pendentes(plano, imgs_dir)[: args.lote]
    elif args.slugs:
        alvos = args.slugs
    else:
        alvos = pendentes(plano, imgs_dir)

    print(f"Gerando {len(alvos)} imagem(ns). Pendentes no total: {len(pendentes(plano, imgs_dir))}")
    okc = sum(gerar(s, plano, imgs_dir) for s in alvos)
    print(f"\n{okc}/{len(alvos)} geradas. Ainda pendentes: {len(pendentes(plano, imgs_dir))}")


if __name__ == "__main__":
    main()
