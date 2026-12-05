# Interface — imagens-de-destaque

**Quando entra:** Gerar imagem de destaque (capa) de artigo, verbete e notícia via CLI de modelo de imagem em três etapas: prompt como metáfora física concreta do conteúdo (nunca ilustração genérica), geração em lote sequencial e idempotente, upload e associação no CMS via CLI conferindo os metadados. Use para gerar, criar ou associar capa de blog, glossário ou notícia — "imagem pra esses posts", "artigos sem capa", "gera as imagens dos verbetes novos". NÃO use para peça visual educativa (`infograficos`) nem carrossel (`carrossel`).

**Recebe:** conteúdo final, metáfora física, dimensões e destino

**Entrega:** capa validada e, quando autorizado, associação ao conteúdo conferida

**Fronteira:** Aplica o método transferível. Contexto específico vem das referências; uma peça de canal usa a skill de produção do canal, quando houver. Não reabre decisões nem amplia a autorização.

## Componentes de contexto

Os caminhos abaixo são relativos à pasta desta skill (as skills da suíte ficam lado a lado na pasta de skills); se a skill citada não estiver instalada, siga sem ela. Abra somente o componente necessário ao pedido. A instrução atual do usuário e as permissões do ambiente prevalecem sobre estes contratos.

- **Contrato comum** — `../roteador-de-skills/references/interfaces/contrato.md`. Para preservar objetivo, autorização, fontes e passagem de trabalho.
- **Interlocutor** — `../roteador-de-skills/references/interfaces/interlocutor.md`. Ao conversar com o usuário ou distinguir interlocutor de autor da peça.
- **Negócio** — `../roteador-de-skills/references/interfaces/negocio.md`. Quando produto, público, promessa, números ou decisão da empresa importarem.
- **Escrita e linguagem** — `../roteador-de-skills/references/interfaces/linguagem.md`. Quando houver texto destinado a um público ou pessoa que assina.
- **Imagem e componentes visuais** — `../roteador-de-skills/references/interfaces/imagens.md`. Quando houver capa, fotografia, infográfico, carrossel ou visual de apoio.
- **Formatos e documentos** — `../roteador-de-skills/references/interfaces/formatos.md`. Ao escolher o artefato, o canal e o executor de documento ou peça.
- **Evidência de mercado e decisão** — `../roteador-de-skills/references/interfaces/mercado.md`. Quando conteúdo, planejamento, análise ou sistema depender de mercado, comportamento, oferta ou delegação de tarefas; dispensar pesquisa em tarefa simples.

## Relações

- **Se for preciso localizar mídia com origem → acervo-de-midia** (`propria:acervo-de-midia`). Entregue: capa validada e, quando autorizado, associação ao conteúdo conferida; decisões, fontes, restrições e pendências preservadas. Localização: `../acervo-de-midia/SKILL.md`.
- **Se for necessário obter alteração ou consulta conferida no estado real do CMS → site-wordpress** (`propria:site-wordpress`). Entregue: capa validada e, quando autorizado, associação ao conteúdo conferida; decisões, fontes, restrições e pendências preservadas. Localização: `../site-wordpress/SKILL.md`.
- **Obrigatório antes de especificar ou produzir a composição gráfica de imagem ou vídeo → componentes-visuais-layout** (`propria:componentes-visuais-layout`). Entregue: componente, função, referência, formato, estado/tempo e evidência renderizada; exceções justificadas na ficha. Localização: `../componentes-visuais-layout/SKILL.md`.

## Passagem e verificação

Passe objetivo, fatos com fonte, decisões já tomadas, artefatos, restrições e pendências. Reutilize o briefing; pergunte somente o que ainda muda materialmente a execução. Encaminhamento não é autorização para delegar a outro agente, publicar, enviar, gastar ou alterar outro sistema.

Conferir dimensões, proporção, legibilidade, identidade, integridade do arquivo e relação entre visual e mensagem.

A skill seguinte preserva a distinção entre fato, hipótese, exemplo e proposta. Memória pessoal, voz assinada e fatos do negócio permanecem nas respectivas fontes.
