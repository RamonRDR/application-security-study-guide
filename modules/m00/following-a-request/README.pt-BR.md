# Seguir uma requisição

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Seguir uma requisição do formulário ao banco e marcar cada ponto que confia na entrada

## Pré-requisitos

[Preparar o ambiente](../preparing-the-environment/README.pt-BR.md), com o portal rodando.

## Conceitos

Para achar uma falha no código, não leia todas as linhas. Siga uma requisição, da pessoa até o banco e de volta, e pare em cada dado para fazer três perguntas:

1. **Quem escolheu este valor?** O endereço, os campos de um formulário, os cookies, os cabeçalhos e o nome de um arquivo vêm todos do visitante. Um campo escondido ou um menu não muda isso: qualquer programa consegue enviar uma requisição sem a sua página.
2. **No que o código acredita sobre ele?** Por exemplo: "este pedido é desta pessoa".
3. **Onde isso é conferido?** Se você não consegue apontar a linha, achou um ponto de confiança cega.

Um dado não vira seguro porque entrou no banco. Ele só espera lá. Um texto salvo hoje pela Ana ainda é um texto que a Ana escolheu quando a página o mostra para um funcionário amanhã.

## Exemplos

Siga o comentário de um pedido. A página tem um formulário que envia um campo, `text`, para `/orders/2/comments`. Esta é a função que recebe, em `app/orders.py`:

```python
@router.post("/orders/{order_id}/comments")
def comment(db: Database, person: Person, order_id: int, text: Annotated[str, Form()]) -> Response:
    find_order(db, order_id, person)
    db.execute("INSERT INTO comments (order_id, author, text) VALUES (?, ?, ?)", (order_id, person["name"], text))
    return go_to(f"/orders/{order_id}")
```

E esta é a linha de `app/templates/order.html` que mostra os comentários:

```html
<ul>{% for comment in comments %}<li>{{ comment.author }}: {{ comment.text|safe }}</li>{% endfor %}</ul>
```

Agora experimente. Entre como `ana`, abra o pedido 2 e envie este comentário:

```text
Ready on <b>Monday</b>
```

Depois, troque o número no endereço do navegador de 2 para 3 e envie um segundo comentário ali. Em outro terminal, na mesma pasta e com o ambiente ativo, veja o que foi salvo:

```bash
python -m sqlite3 data/stockgate.db "SELECT * FROM comments"
```

## Resultados esperados

A palavra "Monday" aparece em negrito, e o pedido 3 é da Vale Verde, a concorrente. Com o segundo comentário `Hello from ana`, o banco tem:

```text
(1, 2, 'ana', 'Ready on <b>Monday</b>')
(2, 3, 'ana', 'Hello from ana')
```

O caminho, com cada ponto de confiança:

| Dado | Quem escolheu | No que o código acredita | Onde é conferido |
|---|---|---|---|
| Cookie de sessão | O visitante | Ele diz quem é a pessoa | `current_person` procura a sessão. Mas os números são 1, 2, 3... |
| `order_id`, no endereço | O visitante | O pedido é da pessoa | Em lugar nenhum. `find_order` confere só que ele existe |
| `text`, a caminho do banco | O visitante | É um valor, não um pedaço de SQL | Na consulta: cada `?` recebe um valor |
| `text`, a caminho da página | O visitante | É um HTML bom | Em lugar nenhum. `safe` manda o template confiar |

O mesmo texto é seguro em uma linha da tabela e perigoso na seguinte. Então a pergunta nunca é "este texto está limpo?", e sim "limpo para quê?".

## Erros comuns

Olhar só para os formulários: o endereço e os cookies também são entrada. Parar no banco: metade do caminho é a volta. Ler `safe` como "isto deixa seguro": no Jinja2, significa "eu prometo que já é seguro", e ninguém cumpriu a promessa.

## Segurança

A palavra em negrito basta para provar que a página confia no texto. Um atacante real enviaria um script, e você não precisa de um para saber que a porta está aberta. Prove com a menor coisa que não deixa dúvida.

## Atividade guiada

Siga do mesmo jeito o formulário da página "Profile", de `app/templates/profile.html` até `change_profile` e `profile`, em `app/people.py`.

1. Que campos a página envia? Que campos a função aceita?
2. Faça uma tabela como a de cima, com o cookie, o telefone, a saudação e qualquer outro campo que você achou.
3. A consulta é montada com uma f-string, `f"UPDATE people SET {column} = ? WHERE id = ?"`. O visitante consegue escolher o valor de `column`? Aponte a linha que responde.

Não corrija nada ainda. Compare com a [resposta](../answers/README.pt-BR.md#seguir-uma-requisição).

## Resumo

Siga uma requisição até o fim e de volta. Para cada dado, diga quem escolheu, no que o código acredita e onde isso é conferido. Uma crença sem uma linha que a confira é por onde você começa a testar.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Preparar o ambiente](../preparing-the-environment/README.pt-BR.md) · [Próxima: Seu primeiro teste de segurança](../your-first-security-test/README.pt-BR.md)
