# Histórico do bug de upload por base64 no plugin MCP

Contexto: por que a skill recomenda SSH + wp-cli em vez do plugin de MCP do WordPress (ferramenta de mídia) para subir imagem. Este arquivo documenta a causa raiz exata, para o caso de alguém decidir corrigir o plugin em vez de contornar via SSH.

## Sintoma original

Toda chamada de a ferramenta de mídia do plugin com `base64` (ações `upload`, `upload_and_attach`, `upload_and_attach_batch`) retornava HTTP 500:

```
wp_handle_sideload(): Argument #1 ($file) could not be passed by reference
```

**Causa**: o handler do plugin passava o retorno de uma função diretamente para `wp_handle_sideload()`, que no PHP exige que o primeiro argumento seja passado por referência (uma variável de verdade, não uma expressão avaliada na hora). Passar um array literal ou o retorno de outra chamada onde o PHP espera uma referência gera esse erro fatal.

**Correção**: atribuir o array a uma variável antes de chamar a função, em vez de passar o valor computado direto:

```php
// quebra:
wp_handle_sideload( montar_array_do_arquivo(), $overrides );

// funciona:
$f = montar_array_do_arquivo();
wp_handle_sideload( $f, $overrides );
```

**Armadilha ao testar**: `dry_run: true` **não detecta este bug**. Ele valida payload, mime type, permissão e existência do post, e devolve `valid: true` sem nunca chamar `wp_handle_sideload()` de fato — os testes com dry_run passavam 100% enquanto toda execução real falhava.

## Segundo bug, exposto depois de corrigir o primeiro

Corrigido o problema de referência, apareceu um erro diferente na linha seguinte do mesmo fluxo:

```
Call to undefined function Vendor\WpMcp\Tools\wp_generate_attachment_metadata()
```

**Causa**: `wp_generate_attachment_metadata()` vive em `wp-admin/includes/image.php`, que o WordPress **não carrega automaticamente** numa requisição REST comum (só em contexto de wp-admin). O handler do plugin chamava a função sem garantir que o arquivo que a declara estivesse incluído.

**Correção**: adicionar os três `require_once` que faltavam no topo do handler de upload:

```php
require_once ABSPATH . 'wp-admin/includes/image.php';
require_once ABSPATH . 'wp-admin/includes/file.php';
require_once ABSPATH . 'wp-admin/includes/media.php';
```

**Por que este bug era pior que o primeiro**: o primeiro falhava *antes* de gravar qualquer coisa — nenhum dado corrompido, só a chamada retornava erro. Este segundo bug gravava **pela metade**: o arquivo era efetivamente salvo em disco (HTTP 200 na URL do arquivo) e um post de anexo era criado no banco, mas sem `width`/`height` preenchidos e sem gerar nenhuma miniatura derivada — porque a função que faz esse trabalho (`wp_generate_attachment_metadata`) simplesmente não existia no escopo da chamada e o fluxo seguia adiante silenciosamente. Um anexo assim quebra a listagem de mídia e qualquer card social que dependa de tamanho derivado, mas não dá nenhum erro visível na resposta da API.

## Resolvido — mas verifique antes de assumir

Depois das duas correções, upload por base64 funcionou ponta a ponta: anexo com `width`/`height` corretos, 9 tamanhos derivados gerados, todos os arquivos acessíveis por HTTP 200 — testado inclusive com `upload_and_attach` e `replace: true`.

**Isso não significa que o caminho base64 do plugin seja hoje tão robusto quanto SSH + wp-cli.** wp-cli roda dentro do bootstrap completo do WordPress por padrão (sempre carrega tudo que uma requisição de admin carregaria), então a classe inteira de bug "função não carregada no contexto REST" simplesmente não existe nesse caminho. O plugin MCP depende de alguém ter lembrado de incluir manualmente cada dependência que uma chamada de upload precisa — um regression futuro no mesmo estilo (outra função de `wp-admin/includes/*` sendo chamada sem o require correspondente) é plausível e não seria pego por `dry_run`.

**Como validar upload pelo plugin, se for usá-lo apesar de tudo** (a resposta "sucesso" da API não é suficiente):
1. `read` do anexo e conferir que `width`/`height` vieram preenchidos, não `null`.
2. Conferir que `len(sizes) >= 5` — um anexo com poucas ou nenhuma miniatura é sinal do segundo bug tendo voltado.
3. Fazer HEAD HTTP em pelo menos uma URL de tamanho derivado (ex: a versão `-300x200`) — foi exatamente isso que expôs o segundo bug originalmente, porque a resposta da chamada de upload em si reportava sucesso com o anexo já pela metade.

**Armadilha adicional ao checar imagem de destaque de post em rascunho**: a REST pública (`/wp-json/wp/v2/{post_type}/{id}`) devolve HTTP 401 para post com `status: draft` — não é falha de upload, é a visibilidade normal de rascunho. Para conferir `featured_image` em draft, use o MCP (a ferramenta de conteúdo do conector MCP (conteúdo customizado ou posts) action `read`, campo `featured_image_id`), que funciona independentemente do status de publicação.
