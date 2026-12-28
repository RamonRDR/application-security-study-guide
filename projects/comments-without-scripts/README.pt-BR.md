# Comentários sem scripts

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Mostrar comentários como texto em todos os lugares de uma página e acrescentar uma política como segunda defesa.

**Nível:** Junior · **Tempo:** 4-6 horas · **Antes:** [Política de conteúdo (CSP)](../../modules/m05/content-security-policy/README.pt-BR.md)

## Contexto

Um grupo de caminhada tem uma página para cada trilha, e os visitantes deixam comentários: a ponte está fechada, leve água, aqui estão as minhas fotos. Qualquer pessoa escreve, sem login. A página também tem um script pequeno, que mostra só os comentários com uma palavra.

O mesmo comentário aparece em quatro lugares da página: como texto, dentro de um atributo, como dados para o script e como link. Cada lugar tem as suas regras, e a página as quebra de quatro jeitos diferentes. Um comentário estranho já está no banco.

Conserte os quatro, e depois acrescente uma política que proteja a página no dia em que alguém errar de novo. O grupo gosta do seu `<3` e dos seus acentos, e não aceita perdê-los.

## Requisitos

1. Cada comentário é um `article` com a classe `comment` e o atributo `data-author`, que tem o nome completo. O texto fica em um `p` com a classe `text`. Os dois aparecem como foram digitados.
2. Um comentário nunca acrescenta um elemento ou um atributo à página. Todo comentário acrescenta os mesmos.
3. Os dados para o script ficam em um `script` com o tipo `application/json` e o id `comments-data`: uma lista, na ordem da página, de objetos com `author`, `text` e `link`.
4. Um link é um endereço completo, `http://` ou `https://` com um host. Em `POST /comments`, qualquer outro recebe 422, e um vazio significa sem link. A página o mostra em um `a` com a classe `link`.
5. Os comentários que já estão no banco continuam aparecendo. Um link ruim entre eles não vira um `a`.
6. Toda resposta, também uma recusa, tem uma `Content-Security-Policy` com exatamente `default-src 'none'`, `script-src 'self'`, `form-action 'self'` e `base-uri 'none'`. Você pode acrescentar outras.
7. Os scripts da página são arquivos de `/static/`, e nenhum elemento tem um atributo como `onclick`. O filtro continua funcionando.

## Início

Execute os dois comandos na pasta do guia, com o ambiente do seu Stockgate ativo. O primeiro cria o projeto ao lado do guia. O segundo o verifica quantas vezes você quiser, e nunca o muda:

```bash
python practice/exercise.py start m09/comments-without-scripts ../comments-without-scripts
python practice/exercise.py check m09/comments-without-scripts ../comments-without-scripts
```

Na pasta nova, `python -m app` inicia o serviço em `http://127.0.0.1:8010`, e Ctrl+C o para. O que ele salva fica na pasta `data`. Pare o serviço e apague essa pasta para começar de novo.

Abra a página e aperte F12, para ver o console e os elementos. Prove cada falha com um texto inofensivo: `document.title='practice'` muda o nome da aba, e isso basta. Tente um comentário para cada um dos quatro lugares e anote qual funcionou e por quê.

## O que o verificador vê

O verificador envia comentários e lê a página como um navegador: elementos, atributos e textos. Ele compara o que um comentário estranho acrescenta com o que um comum acrescenta. Também lê a política em três endereços.

Ele não executa JavaScript. Então não vê se o seu filtro funciona, nem se o seu script escreve a palavra do visitante como HTML. Abra a página, use o filtro com `<b>`, procure linhas vermelhas no console e compare com a [solução](solution/README.pt-BR.md).

## Rubrica

| Critério | Precisa melhorar | Bom | Muito bom |
|---|---|---|---|
| Cada lugar | Um escape para tudo | Texto, atributo, dados e link têm a defesa do lugar | Você sabe dizer o que aconteceria com a defesa de outro lugar |
| Momento | Muda o comentário ao salvar | Guarda o que foi digitado e escapa ao mostrar | Também pensa no que foi salvo antes da regra |
| Links | Uma lista de começos ruins | Uma lista curta do que é aceito | A mesma função decide na chegada e na exibição |
| Política | Tem `'unsafe-inline'`, ou a página parou de funcionar | Rígida, e o filtro funciona | Você a testou sozinha, com uma das outras defesas desligada |

## Extensões

1. O grupo quer que as fotos dos visitantes apareçam na página, de qualquer site. O que você responde?
2. Com a política no lugar, devolva o `safe` ao texto do comentário por um momento. Quais ataques ainda fazem algo?
3. Um link aceito ainda pode levar a uma página falsa. O que o serviço pode fazer?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Pedidos só para o dono](../orders-only-for-their-owner/README.pt-BR.md) · [Próximo: Serviço de recuperação de senha](../password-reset-service/README.pt-BR.md)
