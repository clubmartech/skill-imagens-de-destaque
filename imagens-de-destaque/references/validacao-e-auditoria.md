# Validação, auditoria e operação de um acervo de capas

Roteiros testados em acervos grandes de capas geradas por IA. Servem a qualquer marca; os números de exemplo mostram a ordem de grandeza, não metas.

## Validação de cada lote

O gerador acerta a maior parte das capas, mas os defeitos não aparecem na checagem do arquivo. Nenhum lote vai ao ar só porque "gerou".

1. **Checagem automática:** `python3 scripts/conferir_capas.py <pasta> --folhas <saida> [--contra <pasta antiga>]`. Reprova dimensão errada, transparência, imagem vazia e capa quase idêntica a outra (cópia). Gera folhas de 12 miniaturas com o nome de cada capa.
2. **Triagem visual em folhas:** olhe cada folha procurando os defeitos da lista abaixo. Em lote grande, divida as folhas entre agentes em paralelo, cada um devolvendo `{arquivo, defeito, gravidade}` em JSON. O agente aponta, não aprova.
3. **Confirmação em tamanho real:** abra cada suspeita inteira antes de corrigir. Miniatura engana nos dois sentidos.
4. **Correção:** instrução pontual que nomeia o objeto e a posição na capa e diz como deve ficar (edição com a capa e o logo oficial anexados; peça só a mudança e "keep everything else unchanged"). Depois de duas edições ignoradas, gere do zero com uma cena que descreva o objeto sem ambiguidade (conte as peças: "exactly four valves, each with one handwheel").
5. **Revisão humana por amostra** antes de dar o lote por fechado, e de novo depois de cada rodada de correção.
6. **Conferência no site:** a capa publicada de cada post precisa ser o anexo gravado no log de envio, com 0 divergências. Abra também a listagem do blog e das notícias depois de limpar o cache.

Defeitos que reprovam (todos apareceram em capas reais):

- **Objeto duplicado ou fundido:** fita métrica saindo dos dois lados, válvula ou torneira com dois volantes, duas mãos na mesma manga, microfones fundidos, elos de corrente deformados, tesoura com lâminas tortas, carrinho com rodas ou grade quebradas.
- **Figura incompleta:** pessoa ou boneco sem cabeça, mão com dedos a mais.
- **Logo:** repetido em mais de um objeto, inventado, redesenhado ou fora das cores oficiais (logo monocromático onde a marca usa cores; símbolo de outra marca no lugar do certo).
- **Texto:** letra, número ou palavra legível fora do logo.
- **Paleta:** em notícia, falta do elemento em cor natural; em artigo, cor fora da paleta além do logo.
- **Arquivo:** canto escuro (vinheta), área transparente, borda ou tarja.
- **Pessoa real reconhecível** ou rosto de frente.

### Geração por agente: prompt literal e imagem desta execução

Agentes mais baratos reescrevem o prompt (cerca de 1 em 4) e, quando o gerador devolve vazio, **copiam uma imagem antiga** para o destino e respondem como se tivessem gerado (4 de 815 capas num lote). As conferências embutidas, cada uma nascida de um defeito real:

- **`valido`:** assinatura, `IHDR`, `IEND`, dimensão e tamanho mínimo.
- **`gerada_agora`:** a imagem salva precisa bater (miniatura 32×32 em cinza, distância < 6) com uma imagem criada pelo gerador nesta execução, em `~/.codex/generated_images`. A comparação por md5 dava falso positivo porque o agente reconvertia o PNG.
- **`prompt_fiel`:** no log da sessão (`~/.codex/sessions`), a **última** chamada ao gerador precisa conter o começo e o fim do prompt. Se não chegou literal, refaça a capa com o modelo de reserva.
- **`opaco`:** misture sobre branco qualquer PNG com alfa (nunca descarte o canal alfa).

## Pipeline de produção em massa (referência de arquitetura)

Para centenas de capas, um pipeline fora da pasta de documentação segue: **plano de cenas → fila → geração → conferência → envio → cache**.

| Etapa | O que faz |
| --- | --- |
| Cenas | um JSON por post (`id, slug, conceito, objeto, relacao, cena, alt, marca, logo_arquivo` e o estilo da família); um arquivo de ajuste substitui a cena do lote |
| Fila | valida campos, termos proibidos, `[LOGO]` × marca e logo existente; ordena **sem destaque → mais recente → mais antigo** |
| Geração | supervisor + runner sequencial com modelo barato e reserva; no macOS, sob `caffeinate -i` (sem ele uma execução de teste travou por horas) |
| Envio | converte (WebP ou JPEG q88), envia em lotes de 10 com `replace`, confere dimensão e ≥ 4 tamanhos derivados, guarda `anexo`, `anexo_antigo` e `mtime` num log, limpa o cache do servidor |
| Correção | edita a capa atual com instrução pontual; o original vai para uma pasta "antes da correção" e o `mtime` novo faz o envio repetir |

Depois de reiniciar a máquina a fila não volta sozinha: confirme que o Codex responde (`codex exec -m <modelo> ... "Responda apenas: ok"`) e religue os processos. Quando o limite de uso estoura, um script de religar agendado retoma depois da data informada.

## Limpeza de mídia depois da refação

Cada reenvio com `replace` cria um anexo novo e deixa o anterior sem uso na biblioteca. O log guarda só o primeiro anexo antigo de cada post, e as versões intermediárias também ficam órfãs.

- **Inventário (somente leitura):** `wp eval-file` com um PHP que exporta os anexos e um texto com tudo que pode citar imagem (`post_content`, `post_excerpt`, `postmeta`, `options`, `termmeta`, `usermeta`), mais as URLs de `wp-content/uploads` nos arquivos estáticos do tema e das ferramentas. A análise roda local: indexe uma vez os nomes de arquivo e os IDs citados. Rodar a busca por anexo no servidor levou mais de 20 min de CPU e foi abandonado; em hospedagem compartilhada, `wp db query` pode não funcionar (`proc_open` desabilitado).
- **Ordem de grandeza:** num acervo de ~7.500 anexos havia ~2.100 sem uso (~2,6 GB), dos quais ~1.600 eram anexos antigos do próprio pipeline; a pasta `uploads` tinha mais que o dobro do tamanho dos anexos registrados.
- **Exclusão: nunca definitiva pela IA.** Ligue a lixeira de mídia (`define('MEDIA_TRASH', true)` no `wp-config.php`, com backup do arquivo; `EMPTY_TRASH_DAYS` = 30) e mova os anexos sem uso com `wp_trash_post`, que mantém os arquivos por 30 dias e permite restaurar. O script reconfere cada anexo antes de mover (não é destaque de nenhum post, nome não citado em conteúdo publicado) e grava um TSV do que fez. Com `EMPTY_TRASH_DAYS` zero o script não faz nada, porque aí a lixeira apaga na hora. Peça a aprovação do responsável antes de mover em lote.
- **Arquivos soltos:** `.bk.*` (backup de otimizador) e `.webp`/`.avif` de anexo sem uso vão para uma quarentena **fora** do `public_html`, com manifesto TSV origem → destino para desfazer. Depois de mover, confira páginas e `HEAD` das imagens das listagens e cruze as referências internas com a quarentena.
- **Não tocar:** anexos atuais do log de envio e anexos recentes de outras sessões (mídia nova sem uso pode ser trabalho em andamento). Entram na lixeira os `anexo_antigo` do pipeline e os antigos da biblioteca que nenhum texto cita.

## Verificação geral do acervo

Roteiro para checar o estado de tudo de uma vez:

1. **Destaque por tipo de conteúdo:** pela REST (`?_fields=id,featured_media`, paginando de 100 em 100), conte os conteúdos sem destaque e compare o anexo no ar com o log de envio. Páginas, snippets de page builder e depoimentos geralmente não usam destaque.
2. **Dimensão e tamanhos:** `media_details` de cada capa no ar (via `/media?include=` em lotes de 100): a dimensão da família (ex.: 1536×1024 em artigos, notícias e verbetes; outra só em ferramentas, se for regra) e nenhuma com menos de 4 tamanhos derivados.
3. **Imagens internas dos textos:** PHP somente leitura que extrai as URLs `wp-content/uploads` de `post_content` e dos dados do page builder e testa se o arquivo existe em disco. Referências ausentes em artigos antigos e em modelos de teste são comuns; priorize as de conteúdo publicado.
4. **Acervo local:** `scripts/conferir_capas.py imgs` (esperado: 0 reprovadas).
5. **Divergência por outra sessão:** capa no ar diferente da gravada não é erro quando outra sessão a trocou de propósito; mantenha uma lista "segurar".
6. **Conteúdo novo fora da fila:** conteúdo publicado depois da geração chega com um card de texto padrão; compare a lista de verbetes (ou notícias) do pipeline com a REST para achar os novos.

## Guard rails de prompt e auditoria de capas

Numa auditoria de todas as capas publicadas (~2.350, entre artigos, notícias e verbetes), 12 agentes olharam folhas de 9 miniaturas e apontaram 154; uma segunda passada em tamanho grande (4 por folha) **confirmou 85 e rejeitou 52**: cerca de 38% dos apontamentos em miniatura eram falsos alarmes. Por isso: **miniatura aponta, tamanho grande decide, e quem confirma é outro agente**, não o que apontou. Confirmadas: 70 para edição pontual e 14 para recriação com cena nova.

**Padrões de falha encontrados (já corrigidos nos prompts):**

| Padrão | Onde apareceu | Guard rail |
| --- | --- | --- |
| rosto desenhado em boneco (olhos, sorriso, óculos) ou foto realista de pessoa | artigos e verbetes | boneco com rosto totalmente liso; foto de pessoa só como mão recortada P&B |
| mão e manga realistas em verbete | verbetes | verbete só tem mão 3D simples, do mesmo material dos bonecos |
| papel amassado | artigos | proibido no prefixo e na lista de termos |
| névoa cinza ou fundo sem papel rasgado nítido | artigos | "bordas nítidas, sem névoa, fumaça ou cinza difuso" |
| lâmpada, engrenagem, cérebro, robô humanoide, quebra-cabeça, aperto de mão | artigos, notícias e verbetes | proibidos; o filtro de termos barra a cena antes de gerar |
| logo repetido, ou logo de marca que não é do fato | notícias e verbetes | cada marca do fato uma vez só; ícone de marca repetido em cartões vira forma lisa |
| texto, preço e número legíveis | notícias e artigos | "sem número, preço ou moeda"; tela em branco |
| cena realista (sala, porto, carro) em verbete | verbetes | verbete é só fundo claro e plataforma na cor primária |
| muitos elementos sem foco | artigos e verbetes | um exemplo central e no máximo dois de apoio |

**O que NÃO é defeito** (o auditor de miniatura errou aqui): objeto fotográfico realista em latão, madeira, vidro, metal ou papelão no estilo colagem (é parte do padrão); mão recortada P&B; boneco com cabelo e roupa mas sem traços faciais; um único wordmark de fonte em cartão **só na notícia**; cor do próprio logo da marca que é assunto.

**Fonte de dados em artigo é defeito:** um artigo sobre o mercado de um país saiu com o wordmark do instituto de pesquisa solto no canto, e a segunda passada o aceitou por engano, aplicando a regra de notícia. Artigo nunca mostra wordmark, logo ou nome de instituto de fonte; logo só quando o artigo é sobre a marca ou ferramenta. **O critério dos verificadores precisa dizer o tipo (artigo ou notícia) junto com cada exceção.**

**Onde cada regra mora:** na montagem da fila (`PREFIXO`/`SUFIXO` do estilo; `PROIBIDOS` vale sempre; `PROIBIDOS_NOVOS`, como papel amassado, traços faciais e mão realista, vale só para cena sem capa gerada, para não derrubar da fila cenas já publicadas; trava de `[LOGO]` mais de uma vez; verbete começa com `Central example:` e notícia com `Central subject:`) e no arquivo de modelos de notícia. **O filtro de termos reprova até a negação da palavra proibida** ("no brain"): para proibir algo na cena, escreva "plain shapes only" em vez de nomear o objeto.

**Como auditar de novo:**

1. Baixe a capa no ar de cada conteúdo (`media_details.sizes.medium_large`, 768 px) e monte folhas de 9 com `id slug` no rótulo; um agente por 25 folhas, separando por tipo (notícia, verbete, artigo), com o padrão e a lista de reprovações do tipo no prompt.
2. Segunda passada em folhas de 4, outro agente por lote, com a lista do que não é defeito; resultado por id (`CONFIRMA`/`REJEITA`, ação `editar` ou `recriar`, instrução em inglês).
3. Edite com a instrução do verificador + "Keep everything else unchanged" + "o logo fica como está e aparece uma vez"; recrie movendo o PNG para uma pasta "antes da auditoria" e gerando de novo com cena nova.
4. Confira as recriadas em folha e no tamanho cheio, envie, limpe o cache e compare o destaque no ar com o log de envio.
5. Capa de conteúdo que não está no pipeline (notícia nova de outra sessão) só se reporta, não se mexe.

**Logo de terceiro no acervo precisa ser a marca oficial:** um arquivo de "logo" que é na verdade um ícone genérico (por exemplo, um cérebro com linhas de velocidade) conflita com a regra "sem cérebro" e pode não ser a marca; confira antes de usar de novo.

## Varredura de distorções

A auditoria de estilo (regras de prompt) não vê **distorção de geração**: boneco com cabeça extra, corpos fundidos, mão sem braço, relógio sem ponteiros. O caso que revelou a lacuna: um artigo cujo segundo boneco tinha uma cabeça atrás da principal e os três estavam colados nos laptops e na esteira. A primeira varredura (folhas de 4 capas em 768 px, 15 agentes, 588 folhas) apontou 24 capas e só uma de 15 partes pegou o caso; a segunda (2 capas por folha em 1024 px, **registro obrigatório por capa**, 41 agentes, 1.175 folhas) apontou 56. Juntas: 70 candidatas, 35 confirmadas por verificadores em tamanho cheio e corrigidas por edição.

**Padrões encontrados:** mão sem braço ou antebraço brotando de objeto (o mais comum, 34 casos), bonecos fundidos em grupo (16), cronômetro ou relógio com mostrador em branco (6; sempre os de latão), balança que não equilibra (4: lado cheio mais alto), escada ou porta que atravessa a laje, corrente com elos achatados, rosto apagado em recorte P&B.

**O que a segunda passada rejeitou (não corrigir):** multidão de bonecos sobrepostos que é estilo, mão P&B recortada que sai pela borda do papel rasgado (cabe na colagem), indicador só um pouco longo, boneco de argila com perna escondida.

**Como rodar de novo:** monte folhas de 2 capas em 1024 px com `id tipo slug` no rótulo (`media_details.sizes.large`), escreva uma rubrica em arquivo (anatomia, geometria, objetos que o gerador deforma) e exija uma linha por capa com o número de figuras conferidas; até 20 agentes simultâneos, cerca de 29 folhas por agente; depois confirme cada apontamento com outro agente, olhando o local indicado, e só então edite (instrução curta, em inglês, só com a mudança). **O auditor que aponta nunca é o que confirma.**

**Guard rails nos prompts:** uma cabeça por boneco, bonecos separados entre si e dos móveis, grupos pequenos com espaço (até três), mão sempre ligada a braço e corpo, relógio com mostrador e dois ponteiros, balança com o lado pesado mais baixo, corrente com elos fechados, escada e porta ligadas ao piso.

**Geometria de objetos funcionais:** antes de aprovar, amplie controles, ponteiros, escalas, marcadores e peças mecânicas (um metrônomo cujo marcador saiu distorcido não foi detectado pelo validador de arquivo). Confira bordas, alinhamento, intervalos das marcações, perspectiva, encaixe e quantidade de componentes; edite a região e reinspecione.

## Logos de marcas do fato nas notícias

Numa auditoria de ~120 notícias contra a regra "um logo por marca do fato": 85 ok, 25 com logo faltando, 10 sem marca específica e 1 incerta. Os logos que o acervo já tinha foram adicionados por edição; os que faltavam foram baixados com `scripts/baixar_logo.py`, **com aprovação do usuário** (fonte oficial da marca ou Wikimedia Commons; só o logo, em SVG, até 3 MB; sem login, cadastro nem aceite de termos; uso nominativo sem alterar cor nem proporção; registrado no manifesto e no `logos.json`). SVG largo sem `viewBox` sai cortado na referência: o script acrescenta o `viewBox`. Ao criar notícia de fato de marca, confira o acervo antes de escrever a cena e peça o logo que faltar. Logo de produto (um chatbot, um modelo) não é o da empresa: use o símbolo da empresa quando o fato é da empresa. Para logo branco, a referência sai sobre fundo escuro.
