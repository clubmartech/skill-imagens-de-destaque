# imagens-de-destaque

> Skill para agentes de IA (Claude Code, Codex, Antigravity e outros que leem `SKILL.md`) · grupo **Design e visual**
> Autor: **Dionatha Rodrigues - Club Martech** · licença MIT

Gerar imagem de destaque (capa) de artigo, verbete e notícia via CLI de modelo de imagem em três etapas: prompt como metáfora física concreta do conteúdo (nunca ilustração genérica), geração em lote sequencial e idempotente, upload e associação no CMS via CLI conferindo os metadados.

**Quando usar.** Use para gerar, criar ou associar capa de blog, glossário ou notícia — "imagem pra esses posts", "artigos sem capa", "gera as imagens dos verbetes novos".

**Quando não usar.** NÃO use para peça visual educativa (`infograficos`) nem carrossel (`carrossel`).

Funciona para qualquer empresa, nicho, mercado e país: o que é do seu negócio vem da configuração abaixo,
não do texto da skill.

## Como usar

1. Configure o executor de imagem e as variáveis do projeto (modelo, pasta de saída, acesso ao CMS) conforme references/contexto-do-projeto.md.
2. Liste os conteúdos sem capa e peça o plano: um prompt por conteúdo, com metáfora física concreta do assunto.
3. Gere em lote sequencial e idempotente; só depois envie ao CMS e associe a imagem de destaque.
4. Confira metadados (texto alternativo, dimensões, associação) e abra amostras de cada lote antes de aprovar.

## Exemplo

**Pedido ao agente:**

> Preciso das capas de cinco artigos de um blog de contabilidade em Luanda, estilo colagem de papel, sem texto na imagem.

**O que você recebe:**

Plano com cinco prompts em inglês (cena concreta, ambiente, ângulo, restrição de 'sem letras'), cinco imagens 1536x1024 geradas uma a uma, conversão para WebP, upload com texto alternativo descritivo, associação como imagem de destaque e relatório listando qualquer capa reprovada para regerar.

**Script da skill, para conferir instalação e opções** — rode dentro da pasta da skill (`imagens-de-destaque/` neste repositório ou `~/.claude/skills/imagens-de-destaque/` depois de instalar):

```bash
python3 scripts/png_para_webp.py --help
```

## O que vem no repositório

```
SKILL.md
references/
  bug-upload-base64-plugin-mcp.md
  catalogo-prompts.md
  contexto-do-projeto.md
  estilos-de-capa.md
  interface.md
  prompts-exemplo.md
  validacao-e-auditoria.md
scripts/
  baixar_logo.py
  conferir_capas.py
  gerar_lote.py
  png_para_webp.py
```

## Configuração

## Contexto do projeto

A skill se adapta ao seu negócio, mercado e país pelo arquivo `CONTEXTO-DO-PROJETO.md` na raiz do projeto
(ou o caminho em `CONTEXTO_PROJETO`). O modelo completo vem neste repositório
(`CONTEXTO-DO-PROJETO.modelo.md`); a skill lê só os campos abaixo. Se faltar algum, o agente pergunta só o que
a tarefa precisa e oferece gravar — nunca inventa.

| Campo | O que é / exemplo |
| --- | --- |
| `marca.nome` | Empresa Exemplo |
| `marca.descricao` | uma frase sobre o que a empresa faz e para quem |
| `marca.tom_de_voz` | ex.: direto e próximo; técnico e sóbrio; divertido |
| `marca.palavras_evitar` | termos que a marca não usa |
| `marca.config_visual` | caminho do `marca.json` (paleta, fontes, logo) |
| `mercado.paises` | ex.: Brasil; Portugal; México; Estados Unidos |
| `mercado.idioma` | ex.: pt-BR, pt-PT, es-MX, en-US |
| `canais.cms` | ex.: WordPress, Webflow, Ghost, Shopify, site estático |
| `canais.cms_conector` | nome do conector MCP ou API do CMS, se houver |
| `operacao.aprovacao` | quem aprova antes de publicar |
| `operacao.repositorio_ativos` | onde ficam imagens, vídeos, sons (ver `ATIVOS_DIR`) |
| `operacao.regras_do_projeto` | arquivo de regras/guardrails do projeto, se houver |

Detalhes, exemplos e o que acontece sem cada campo: `references/contexto-do-projeto.md` dentro da skill.

### Variáveis de ambiente

| Variável | Obrigatória | Segredo | Para que serve | Como preencher |
| --- | --- | --- | --- | --- |
| `ACERVO_UA` | não | não | User-Agent do baixar_logo.py | padrão neutro |
| `ATIVOS_DIR` | não | não | Pasta de ativos (imagens, vídeos, sons, logos). | padrões do contrato Ex.: `./ativos`. |
| `CAPA_ALTURA` | não | não | dimensão do acervo de capas | padrão 1536x1024 (gerar_lote.py e conferir_capas.py) Ex.: `1536 / 1024`. |
| `CAPA_LARGURA` | não | não | dimensão do acervo de capas | padrão 1536x1024 (gerar_lote.py e conferir_capas.py) Ex.: `1536 / 1024`. |
| `CMS_MCP` | não | não | conector MCP do CMS | fallback sem SSH |
| `CMS_SSH_HOST` | não | não | alias SSH do servidor do CMS | obrigatório só para upload por wp-cli (documentado, sem script) Ex.: `meu-servidor`. |
| `CMS_WP_PATH` | não | não | pasta do WordPress no servidor | idem Ex.: `domains/exemplo.com/public_html`. |
| `CODEX_MODELO` | não | não | modelo e reserva do Codex | trocar pelos que a conta aceita Ex.: `gpt-5.6-luna`. |
| `CODEX_MODELO_RESERVA` | não | não | modelo e reserva do Codex | trocar pelos que a conta aceita Ex.: `gpt-5.6-luna`. |
| `LOGOS_DIR` | não | não | pasta de logos de terceiros | padrão $ATIVOS_DIR/midia/logos-de-ferramentas Ex.: `./ativos/midia/logos-de-ferramentas`. |
| `MARCA_CONFIG` | não | não | Caminho do `marca.json` (paleta, fontes, logo). | padrões do contrato Ex.: `./ativos`. |
| `PROJETO_RAIZ` | não | não | Raiz do seu projeto. | padrões do contrato Ex.: `./ativos`. |
| `SITE_URL` | não | não | URL pública do site | conferir HTML publicado Ex.: `https://exemplo.com`. |

## Identidade visual (`marca.json`)

Os scripts e modelos visuais leem cores, fontes e logo do `marca.json` (caminho em `MARCA_CONFIG`; padrão
`marca.json` na raiz do projeto). Sem ele, usam uma paleta neutra e avisam. Partida: `marca.exemplo.json`
deste repositório. Para criar a identidade do zero, use a skill
[`identidade-de-marca`](https://github.com/clubmartech/skill-identidade-de-marca).

## Requisitos

**Programas de linha de comando**

- `codex` — `npm i -g @openai/codex` e `codex login`
- `ssh` — acesso SSH ao servidor (alias em `~/.ssh/config`)
- `wp` — wp-cli no servidor (acesso por SSH)

**Pacotes Python** (Python 3.10+)

```bash
python3 -m pip install pillow
```

## Instalação

```bash
gh repo clone clubmartech/skill-imagens-de-destaque
cd skill-imagens-de-destaque
./instalar.sh                                  # Claude Code, para você (~/.claude/skills)
./instalar.sh claude --projeto ~/meu-projeto   # só num projeto (recomendado: já prepara o contexto)
```

Outros agentes: `./instalar.sh codex` (`~/.agents/skills`), `./instalar.sh antigravity`
(`~/.antigravity/skills`) ou `./instalar.sh todos`. Qualquer agente que leia `SKILL.md` com frontmatter
`name` + `description` funciona: copie a pasta da skill para onde ele procura skills.

Versão já instalada é guardada ao lado como `.<nome>.antes-<data>`; nada é apagado.

Com `--projeto`, o instalador também cria no projeto o `CONTEXTO-DO-PROJETO.md` (a partir do modelo) e o
`marca.json` (a partir do exemplo), **só se ainda não existirem**. Preencha os dois com os dados do seu negócio.

Em terminal interativo, o `instalar.sh` pergunta cada variável do `.env.example` e grava em
`~/.config/skills/skills.env` (permissão 600); as chaves de API que os scripts sabem ler do Keychain do macOS
podem ir para lá. Para carregar as variáveis em todo terminal:

```bash
echo '[ -f "$HOME/.config/skills/skills.env" ] && source "$HOME/.config/skills/skills.env"' >> ~/.zshrc
```

Prefere à mão? `cp .env.example .env`, preencha e rode `set -a; source .env; set +a` antes dos scripts.

Depois, abra uma sessão nova do agente.

## Como conferir

1. Abra uma sessão nova e peça algo que case com "Quando usar".
2. O agente deve carregar a skill `imagens-de-destaque` (no Claude Code, `/skills` lista as instaladas).
3. Rode um script com `--help` para conferir dependências e variáveis antes do uso real.

## Skills relacionadas

Da mesma suíte (cada uma tem repositório próprio e todas estão em [`Skills`](https://github.com/clubmartech/Skills)). Sem elas, esta skill funciona e só não encaminha:

- [`acervo-de-midia`](https://github.com/clubmartech/skill-acervo-de-midia)
- [`carrossel`](https://github.com/clubmartech/skill-carrossel)
- [`componentes-visuais-layout`](https://github.com/clubmartech/skill-componentes-visuais-layout)
- [`identidade-de-marca`](https://github.com/clubmartech/skill-identidade-de-marca)
- [`infograficos`](https://github.com/clubmartech/skill-infograficos)
- [`roteador-de-skills`](https://github.com/clubmartech/skill-roteador-de-skills)
- [`site-wordpress`](https://github.com/clubmartech/skill-site-wordpress)

---

**Autor:** Dionatha Rodrigues - Club Martech · [clubmartech.com.br](https://clubmartech.com.br) · Licença [MIT](LICENSE): use, adapte e redistribua mantendo o aviso de copyright.
