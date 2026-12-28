# Scripts em um comentário

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Provar um XSS armazenado e escapar cada valor para o lugar em que aparece

## Pré-requisitos

[No que o navegador confia](../what-the-browser-trusts/README.pt-BR.md).

## Conceitos

O navegador protege o portal das outras origens. Ele não consegue proteger o portal das próprias páginas. Se o Bruno consegue colocar um script dentro da página de um pedido, o navegador vê um script do Stockgate. Ele roda com a sessão de quem está lendo e pode fazer tudo o que essa pessoa pode. Quando quem lê é a Carla, ele pode aprovar um preço.

Isso é XSS, cross-site scripting. Aqui ele é **armazenado**: o texto espera no banco, e todo leitor o recebe. É de novo a causa do M02. O texto de um visitante entra na linguagem de um interpretador, e agora o interpretador é o navegador.

A defesa é **escapar**: escrever os caracteres de um jeito que o navegador mostra e não obedece. Para um texto entre tags, `&lt;` aparece na tela como um sinal de menor e nunca começa uma tag. Mas uma página tem várias linguagens, e cada lugar precisa da sua forma:

| Lugar | O que protege |
|---|---|
| Texto entre tags | Escape de HTML, que o Jinja2 faz sozinho no portal |
| Valor de um atributo | Escape de HTML **e** aspas em volta do valor. Sem aspas, um espaço o termina |
| Endereço em `href` | Aceite só `http` e `https`, e depois escape. Um endereço que começa com `javascript:` é um programa sem nenhum caractere especial |
| Valor dentro de um script | Um texto JSON, com o sinal de menor escrito como código. O escape de HTML não serve aqui |

Escape quando a página é escrita, e não quando o comentário é salvo. O banco guarda o que a pessoa digitou, e só a página conhece o lugar.

## Exemplos

Faça login como `ana`, abra o pedido 1 e envie este comentário. Ele é inofensivo: a imagem não existe, então o navegador executa `onerror`, que só troca o título da aba por uma soma.

```html
<img src="x" onerror="document.title = 111 * 111">
```

Agora a prova como teste, em `tests/test_security.py`. Ela não precisa de script. Se uma tag entra, um script também entra:

```python
def test_a_comment_is_only_text(log_in):
    page = log_in("ana").post("/orders/1/comments", data={"text": "<b>bold</b> & more"}).text
    assert "<b>bold</b>" not in page
    assert "&lt;b&gt;bold&lt;/b&gt; &amp; more" in page
```

A causa é uma palavra em `app/templates/order.html`. O Jinja2 escapa todos os valores desta página, e `safe` manda não escapar. Apague a linha da marca e mude a lista:

```html
<ul>{% for comment in comments %}<li>{{ comment.author }}: {{ comment.text }}</li>{% endfor %}</ul>
```

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py script-in-a-comment
```

## Resultados esperados

Antes da correção, o título da aba vira `12321`, e o teste mostra a tag dentro da página, encurtado aqui:

```text
E       assert '<b>bold</b>' not in '<!doctype h...dy>\n</html>'
```

Depois dela, inicie o portal de novo. O comentário antigo continua no banco, e agora é só um texto estranho na tela. Você não precisou limpar os dados. Vimos os dois casos no Chromium 159, no Linux. Os testes passam, e o verificador mostra:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

## Erros comuns

Tirar a palavra `script` dos comentários: a imagem acima não a contém, e um texto honesto perde uma palavra. Recusar todo sinal de menor: `boxes < 5 kg` é um bom comentário, e os comentários antigos continuam rodando. Escapar ao salvar: a página escapa de novo e mostra `&lt;` ao leitor. Usar `safe` para resolver isso: a falha voltou. Achar que `HttpOnly` basta: o script não precisa ler o cookie, porque já age dentro da página.

## Segurança

Uma soma em um título prova a falha por completo. Uma prova nunca precisa ler um cookie nem chamar outro endereço. Em um sistema que não é seu, até um texto armazenado inofensivo aparece para pessoas reais, então ele também precisa de permissão e de um plano para removê-lo.

## Atividade guiada

1. Copie o exercício, na pasta que contém `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m05/scripts-in-a-comment labels
cd labels
python try_label.py
```

A função `label`, em `label.py`, escreve quatro textos de um fornecedor em quatro lugares. Antes de executar, diga do que cada lugar precisa. Depois conserte `label` até que as nove linhas terminem em `ok`. O leitor ainda deve ver cada texto como foi digitado. Não abra `fixed.py` antes de terminar.

2. A Nortefrio quer negrito nos comentários, e um colega propõe devolver o `safe`. Proponha dois outros jeitos.
3. Escreva um teste que falhe se alguém usar `safe` de novo em um template do portal.

Compare com a [resposta](../answers/README.pt-BR.md#scripts-em-um-comentário).

## Resumo

O texto de um visitante vira script quando a página o escreve como parte da própria linguagem. Escape na hora de escrever, na forma do lugar: texto, atributo, endereço ou script. Deixe o template fazer isso, e trate cada `safe` como uma pergunta.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: No que o navegador confia](../what-the-browser-trusts/README.pt-BR.md) · [Próxima: Política de conteúdo (CSP)](../content-security-policy/README.pt-BR.md)
