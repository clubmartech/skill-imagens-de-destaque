# Contexto do projeto — imagens de destaque

Camada de configuração desta skill: o que muda de um negócio para outro. O `SKILL.md` descreve o método; aqui ficam os campos do contexto, as variáveis, o template de prompt e a operação (gerar, subir, associar). Estilos de capa por família: [`estilos-de-capa.md`](estilos-de-capa.md). Validação, auditoria e limpeza: [`validacao-e-auditoria.md`](validacao-e-auditoria.md).

## Campos usados

O contexto do projeto é o arquivo `CONTEXTO-DO-PROJETO.md` (raiz do projeto, ou o caminho em `CONTEXTO_PROJETO`). Modelo completo: `CONTEXTO-DO-PROJETO.modelo.md` da suíte.

| Campo | Para que serve | Exemplo neutro | Obrigatório? |
| --- | --- | --- | --- |
| `marca.nome` | `[MARCA]` nos prompts; logo e identidade das capas | Empresa Exemplo | recomendado |
| `marca.descricao` | `[DESCRIÇÃO DA MARCA]`: dá o registro e o universo das cenas | clínica odontológica em Lisboa; SaaS de RH para PMEs | recomendado |
| `marca.tom_de_voz` | decide `dramatic` ou `soft` e o clima das cenas | sóbrio e técnico; caloroso | opcional |
| `marca.palavras_evitar` | temas e símbolos que a marca não usa em imagem | cifrões, aperto de mão | opcional |
| `marca.config_visual` | caminho do `marca.json`: cores (`primaria`, `secundaria`, `destaque`, `fundo`, `texto`), fontes e logo | ./marca.json | recomendado |
| `mercado.paises` e `mercado.idioma` | região das pessoas e cenários; idioma do `alt` e do título da imagem | México; es-MX | recomendado |
| `canais.cms` | decide a via de upload e associação | WordPress | obrigatório para subir |
| `canais.cms_conector` | conector MCP ou API do CMS (fallback sem SSH) | MCP do WordPress | opcional |
| `operacao.aprovacao` | quem aprova subir lote e imagem de pessoa real | editora-chefe | recomendado |
| `operacao.repositorio_ativos` | onde ficam as matrizes PNG e os logos (`ATIVOS_DIR`) | ./ativos | opcional |
| `operacao.regras_do_projeto` | guardrails do projeto (apagar, gastar, publicar) | ./REGRAS.md | opcional |

**Sem o campo:** sem `marca.json` a paleta é neutra (azul `#2563EB`, `#0F172A`, branco, destaque `#F59E0B`) e o script avisa no stderr; sem `marca.descricao`, o prompt usa só a cena física, que já carrega o método; sem `canais.cms`, gere as imagens e pare antes do upload, perguntando onde publicar. Nunca invente valores: pergunte só o que falta para a tarefa atual e ofereça gravar no arquivo.

## Variáveis de ambiente

| Variável | Para que serve | Padrão |
| --- | --- | --- |
| `PROJETO_RAIZ`, `ATIVOS_DIR`, `MARCA_CONFIG` | raiz, pasta de ativos e `marca.json` | diretório atual · `$PROJETO_RAIZ/ativos` · `$PROJETO_RAIZ/marca.json` |
| `LOGOS_DIR` | pasta de logos de terceiros (`baixar_logo.py`) | `$ATIVOS_DIR/midia/logos-de-ferramentas` |
| `CAPA_LARGURA`, `CAPA_ALTURA` | dimensão do acervo de capas | 1536 × 1024 (3:2) |
| `CODEX_MODELO`, `CODEX_MODELO_RESERVA` | modelo do Codex e reserva | `gpt-5.6-luna` e `gpt-6-astra` (use os que a sua conta aceita) |
| `CMS_SSH_HOST` | alias SSH do servidor do CMS (upload por wp-cli) | sem padrão; obrigatório para o caminho recomendado |
| `CMS_WP_PATH` | pasta do WordPress a partir do home do usuário SSH | sem padrão |
| `SITE_URL` | URL pública do site, para conferir o HTML publicado | sem padrão |
| `CMS_MCP` | nome do conector MCP do CMS, se houver | sem padrão |

## Template de prompt (em inglês)

Um prompt por conteúdo, sempre neste molde (em inglês, que rende melhor mesmo para conteúdo em português ou espanhol):

```
Create an ultra-realistic photograph with rich full details and natural textures.
Highlight **[objeto ou cena física concreta]** in a setting that conveys **[a ideia
abstrata do conteúdo, traduzida em atmosfera]**. Use a specific photographic angle,
such as **[ângulo fotográfico]**, with high-definition lenses focused on **[o que
exatamente está em foco]**. The background should include **[cenário físico]**.
The predominant colors should be **[PALETA DA MARCA: cores do marca.json, com hex]**,
with **[dramatic|soft]** lighting. Do not include illustrations, visible text,
virtual or holographic elements.
```

Se o seu acervo já publicado usa "ultra-realistic 8K image", mantenha a frase para não quebrar a consistência; em lote novo, "photograph" costuma render menos aspecto plástico (teste A/B com 4 capas antes de trocar).

### A regra editorial que faz a diferença: metáfora concreta, não ilustração de conceito

O prompt não descreve o tema do conteúdo; descreve **uma cena física real que funciona como metáfora dele**. "Idempotência" não vira "diagrama de API": vira duas balanças de latão segurando o mesmo objeto, uma visivelmente mais pesada (ou um botão de elevador). "Overfitting" não vira "gráfico de machine learning": vira uma chave usinada para uma fechadura específica que não abre outra. A alternativa óbvia ("uma imagem sobre IA", "uma imagem sobre SEO", repetidamente) produz dezenas de imagens intercambiáveis (o clichê de circuito azul ou cérebro digital) que não diferenciam nada na listagem. Para achar a metáfora, pergunte: qual é o **erro, tensão ou mecanismo concreto** que este conteúdo explica, e que objeto físico ilustra exatamente essa dinâmica? Vale para qualquer nicho: um conteúdo de odontologia, logística, finanças ou direito tem o seu mecanismo.

Exemplos (tecnologia; refaça o raciocínio no seu nicho):

| Conteúdo | Metáfora escolhida |
|---|---|
| Prompt injection (ataque) | Uma folha de papel forjada intrometida numa pilha de formulários legítimos |
| Overfitting | Uma chave usinada perfeitamente para uma fechadura específica, que não abre outra |
| Janela de contexto | Um documento longo desenrolado numa mesa, só o início e o fim sob luz, o meio na sombra |
| Vector database | Um fichário simples bastando para o trabalho de uma máquina especializada maior, parada ao lado |
| MoE (mixture of experts) | Uma parede de gavetas de ferramentas especializadas, só algumas abertas por vez |

### Regras fixas de estilo (não variam entre imagens)

- **Cores dominantes: as do `marca.json`.** Nunca cinza neutro nem azul-ciano genérico de "tech stock photo" se isso não for a paleta da marca.
- **Na modalidade fotográfica: sem texto, número ou letra visível e sem elemento holográfico ou de interface virtual.** As modalidades aprovadas por família (próxima seção) prevalecem sobre este template fotográfico.
- **Sem o clichê de "pessoa de jaleco apontando para dashboard"** ou qualquer variação de cientista/executivo genérico olhando tela.
- **Iluminação `dramatic` é o padrão**; use `soft` quando a cena pede leitura calma ou positiva (algo que funciona bem, não um erro).
- **Não gere duas imagens com metáfora igual ou muito parecida** no mesmo lote, mesmo que os temas sejam próximos.

### Cuidado com prompts contraditórios

Um prompt que pede "mostrar passos intermediários visíveis" e "sem texto visível" ao mesmo tempo gera uma imagem cheia de fórmulas e texto legível: o modelo prioriza a instrução de conteúdo sobre a de estilo. Releia o prompt e cheque se alguma parte do "highlight" pede, implicitamente, texto, número ou interface.

### Duas peças sobre o mesmo termo, duas metáforas

Quando o mesmo termo existe como verbete de glossário e como artigo de blog, escreva **dois prompts deliberadamente diferentes**: um na definição (mais estático, "o que é"), outro no risco, processo ou consequência (mais dinâmico, "o que acontece"). A mesma cena nas duas páginas dá duas capas quase idênticas.

## Texto dentro da imagem

Capa de blog normalmente sai sem texto. Se a peça levar título na imagem, use a tipografia do `marca.json` (`fontes.titulo`) em peso médio-alto (600), nunca 800/900; em prompt de IA, `semi-bold geometric sans-serif with clean, even strokes, not extra-black`. Texto de verdade entra por composição HTML sobre a imagem, não pelo gerador.

## Direção editorial por família

A modalidade visual da capa **vem do briefing e do padrão vigente da família**, e prevalece sobre o template fotográfico acima quando o projeto decidiu outra coisa. Registre no projeto uma tabela como esta (preencha com o que o seu time decidiu; as linhas abaixo são o **modelo**):

| Família | Thumbnail (capa) | Corpo do conteúdo |
| --- | --- | --- |
| Artigos de blog | direção editorial contextual do briefing; ex.: colagem de papel e objetos (ver [`estilos-de-capa.md`](estilos-de-capa.md)) | diagramas, mockups, dicas visuais e infográficos ligados a uma seção concreta; capturas reais quando a interface for o assunto |
| Notícias | modelo próprio, ex.: colagem de manchete com logo da marca do fato; captura editorial só sob comando específico | mostrar a consequência humana quando útil; a emoção é interpretação editorial, não efeito comprovado; não encenar depoimento real nem fabricar interface documental |
| Verbetes de glossário | ilustração realista 3D limpa, um exemplo central | quando o termo é de uma marca, logo uma vez |
| Conteúdo com mascote ou personagem (se a marca tiver) | personagem como protagonista, com identidade e cores conferidas no arquivo oficial da marca | cenas que expliquem ação, evidência e consequência |

**Gate do mapa e da produção** (para imagens internas e lotes): mapeie ID, tipo, estado, hash da fonte editorial, seção exata, trecho de ancoragem, função da imagem, formato, conteúdo a representar e mídia já existente. Uma candidatura extraída automaticamente é provisória até revisão semântica; não afirme que todos os textos foram revisados manualmente. Priorize redução de dúvida, explicação de mecanismo ou consequência humana; dispense decoração e repetição da capa. Antes de produzir, confira a fonte atual, identidade, paleta, pertinência, fatos e origem dos prints. Antes de inserir, faça revisão visual e humana, acessibilidade, legenda e leitura em desktop e celular. Mapear não autoriza gerar o lote nem publicar. Preserve arquivos anteriores e histórico.

**Padrões visuais por posição** (blog, Stories, feed, carrossel, LinkedIn, banners, popup): consulte [estruturas, configurações e presets](../../componentes-visuais-layout/references/estruturas-e-posicionamentos.md). Cards centralizam verticalmente o texto; identidade, dados reais, legibilidade e publicação autorizada continuam obrigatórios.

**Troca de cor pedida pelo usuário:** quando o usuário pedir outras cores ou cores complementares, substitua a cor primária nos elementos que a recebiam (linhas, contornos, títulos, nós, destaques, grafismos e efeitos) pela cor escolhida da paleta oficial. Preserve fundos e composição; o pedido não autoriza preencher o slide ou a cena de cor. Fundo colorido exige pedido explícito. Confira o contraste do acento substituto. Logo oficial e cores nativas dos emojis permanecem.

## Etapa 2 — Gerar o PNG via Codex CLI

Use `scripts/gerar_lote.py`, que encapsula o padrão testado em produção (sequencial, com timeout, idempotente, log de erro por item). Antes de rodar, prepare um `plano.json` na mesma pasta com um objeto por slug:

```json
{
  "slug-do-conteudo": {
    "prompt": "Create an ultra-realistic photograph...",
    "alt": "Texto alternativo no idioma do site, descrevendo a cena",
    "title": "Título editorial da imagem — costuma repetir o título do post",
    "description": "Legenda/descrição mais longa, opcional"
  }
}
```

```bash
python3 scripts/gerar_lote.py                 # gera todos os pendentes do plano.json
python3 scripts/gerar_lote.py --lote 5         # só os 5 primeiros pendentes
python3 scripts/gerar_lote.py slug-especifico  # só um slug
```

O script salva em `imgs/{slug}.png`, 1536×1024 (3:2, paisagem; troque por `CAPA_LARGURA`/`CAPA_ALTURA` **antes do primeiro lote** e não mude depois sem decidir quebrar a consistência visual do acervo).

**Sequencial, nunca paralelo:** o Codex não paraleliza bem geração de imagem, e várias chamadas `codex exec` ao mesmo tempo sobrecarregam e derrubam parte do lote sem aviso claro. Não paralelize com `&` ou `xargs -P`.

**Timeout de 900 s por imagem** é intencional. Se uma chamada falhar, o script grava `{slug}.erro.log` com stdout/stderr e segue para a próxima.

**Idempotente:** rodar de novo pula qualquer slug cujo PNG já existe em `imgs/` **e passa na conferência**. Para forçar a regeração, apague (mova para a lixeira) o PNG.

**Conferência do arquivo:** antes de aceitar um PNG, o script confere assinatura, `IHDR`, `IEND` e dimensão, além de um piso de 50 KB. Um arquivo truncado tem cabeçalho válido e só a falta do `IEND` denuncia; sem a checagem ele viraria permanente, porque a idempotência olhava apenas `os.path.exists`. O que reprova é movido para `imgs/_invalidos/` e volta a contar como pendente.

**Uma imagem nunca derruba o lote:** `subprocess.run(..., timeout=900)` **levanta** `TimeoutExpired`; timeout, `codex` fora do PATH e qualquer erro inesperado viram `{slug}.erro.log` e o lote segue.

## Etapa 3 — Subir e associar como imagem de destaque

**Caminho recomendado para WordPress: SSH + wp-cli** (importa, gera miniaturas e associa numa chamada). Prefira-o ao plugin MCP de mídia: o plugin só aceita URL pública, e a via de base64 de alguns plugins já teve bugs de PHP (histórico e causa raiz em [`bug-upload-base64-plugin-mcp.md`](bug-upload-base64-plugin-mcp.md)). Em outro CMS (Webflow, Ghost, Shopify, site estático), use a API ou o conector do CMS (`canais.cms_conector`) e mantenha as mesmas conferências.

**Acesso:** alias SSH em `CMS_SSH_HOST`, caminho do WordPress em `CMS_WP_PATH`.

```bash
# 0. Converte a matriz PNG em WebP (1200 px, q80). O PNG fica no acervo; só o WebP sobe
python3 scripts/png_para_webp.py imgs/{slug}.png

# 1. Envia o WebP para o servidor (pasta temporária, não a de mídia — o wp-cli decide onde organizar)
scp imgs/{slug}.webp "$CMS_SSH_HOST":/tmp/{slug}.webp

# 2. Importa como anexo, já associado ao post certo como imagem de destaque, numa chamada só
ssh "$CMS_SSH_HOST" "cd $CMS_WP_PATH && \
  wp media import /tmp/{slug}.webp \
    --post_id={ID_DO_POST} \
    --title='{título editorial}' \
    --alt='{texto alternativo}' \
    --desc='{descrição, opcional}' \
    --featured_image \
    --porcelain"

# 3. Limpa o temporário do servidor depois de confirmar (comando do seu servidor; no servidor,
#    apague só o arquivo que você mesmo enviou)
ssh "$CMS_SSH_HOST" "rm -f /tmp/{slug}.webp"
```

O `--porcelain` devolve só o ID do anexo criado: guarde-o no log do lote. `wp media import` roda dentro do bootstrap completo do WordPress (diferente de um plugin REST, que pode não carregar `wp-admin/includes/image.php`), então as miniaturas (`thumbnail`, `medium`, `large`, `medium_large`) e o `_wp_attachment_metadata` (width/height) saem corretos de uma vez.

**Antes de rodar em lote,** confirme o `post_id` de cada slug (pelo conector do CMS, `read`/`list` por `slug`); `wp media import` também aceita `--post_name={slug}`, se o slug for único e exato.

**Depois de importar,** confira o anexo antes de fechar o lote:

```bash
ssh "$CMS_SSH_HOST" "cd $CMS_WP_PATH && wp post meta get {attachment_id} _wp_attachment_metadata --format=json"
```

Espere `width: 1536`, `height: 1024` (ou o que você definiu; se o WebP foi reduzido a 1200 px de largura, a largura esperada é 1200) e pelo menos 4–5 entradas em `sizes`. Anexo com campos `null` ou `sizes` vazio é importação incompleta: apague (`wp post delete {attachment_id} --force`, só do anexo que você acabou de criar) e reimporte; não conserte o anexo malformado no lugar.

### Se o SSH não estiver disponível (fallback pelo conector do CMS)

O caminho alternativo é o conector MCP/API do CMS, com as limitações já vistas: upload só por URL HTTP pública (nem arquivo local nem base64 sem testar antes) e, em alguns plugins, o token do conector **não autentica na REST nativa** (`POST /wp-json/wp/v2/media` devolve 401 `rest_cannot_create`). Depois que as imagens estão na biblioteca, associe cada uma ao post certo, sem assumir que casar por nome de arquivo basta:

- **Cartões de glossário (ex.: 1200×630) e imagens de destaque de blog (1536×1024) podem colidir no nome** quando o slug do verbete é igual ao de um post. Filtre também pela dimensão exata do anexo.
- **A busca do conector casa por nome de arquivo E por título.** Depois que você grava o `title` editorial, buscar pelo slug original não acha mais o anexo: busque pelos dois termos para reexecutar o script sem perder o que ele já processou.

Depois de associar, **releia o anexo e o post** para confirmar que `title`, `alt_text`, `description` e `featured_image` persistiram. Contagem de itens processados também não é prova de correção: já houve correspondência por nome truncado (sufixo `-1`, `-2` removido) que associou a imagem errada.

## Referências

- [`prompts-exemplo.md`](prompts-exemplo.md): mais de 50 prompts de exemplo por tema, para calibrar o tom antes de escrever os seus.
- [`bug-upload-base64-plugin-mcp.md`](bug-upload-base64-plugin-mcp.md): histórico dos dois bugs de PHP que quebravam o upload por base64 em plugins de MCP, para quem for corrigir o plugin em vez de contornar por SSH.
