# O pedido de outra pessoa

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Provar que login não é permissão e conferir o dono de cada pedido

## Pré-requisitos

[Erros comuns com JWT](../../m03/mistakes-with-jwt/README.pt-BR.md) e a sua pasta `my-stockgate`, com as correções do M03. Opcional: [autenticação e autorização](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/authn-vs-authz/README.pt-BR.md) no guia de HTTP.

## Conceitos

Depois do M03, o portal sabe muito bem quem é a Ana. Ele ainda não pergunta o que ela pode ver. A Ana abre o seu pedido 2, troca o número do endereço por 3 e lê o preço do Bruno, o concorrente. Não há truque nem senha quebrada. O portal fez o que ela pediu.

O login responde "quem é você?". A permissão responde "você pode fazer isto, com este pedido?". A segunda pergunta precisa de duas coisas: a pessoa e o registro. Uma função que recebe um número do visitante e não compara o dono tem essa falha. A lista de pedidos estava certa desde o começo, e por isso a falha passa despercebida: a página mostra só dois links para a Ana, e ninguém digita o terceiro.

Um pedido também tem muitas portas: a página, os comentários, o preço, os documentos e o rastreamento. Cada uma recebe o mesmo número, então cada uma precisa da mesma pergunta.

O que a recusa deve dizer? "Este pedido não é seu" confirma que ele existe. No M01 a equipe escolheu 404, com o mesmo texto de um pedido que não existe. O custo é pequeno: quem erra um número não recebe uma ajuda melhor.

## Exemplos

Inicie o portal, entre como `ana` e abra `http://127.0.0.1:8000/orders/3`. Depois transforme isso em prova. A primeira você escreveu no M01: em `tests/test_requirements.py`, apague a marca `xfail` que diz `T4, waits for M04`. Deixe a outra marca por enquanto.

Esse teste olha uma porta. Este, em `tests/test_security.py`, tenta todas, com um pedido do Bruno e com um que não existe:

```python
def test_an_order_of_another_company_looks_like_no_order(log_in):
    ana, bruno = log_in("ana"), log_in("bruno")
    note = {"document": ("note.txt", b"practice")}
    bruno.post("/orders/4/documents", files=note)
    for order in (4, 999):
        answers = [ana.get(f"/orders/{order}"),
                   ana.post(f"/orders/{order}/comments", data={"text": "I was here"}),
                   ana.post(f"/orders/{order}/price", data={"price": "1"}),
                   ana.post(f"/orders/{order}/documents", files=note),
                   ana.get(f"/orders/{order}/document", params={"name": "note.txt"}),
                   ana.post(f"/orders/{order}/tracking", data={"address": "http://127.0.0.1:9/"})]
        assert {(answer.status_code, answer.text) for answer in answers} == {(404, '{"detail":"No such order"}')}
    page = bruno.get("/orders/4").text
    assert "I was here" not in page and "1900 cents" in page
```

Execute os testes e veja duas falhas. A boa notícia está em `app/orders.py`: toda porta já passa por `find_order`. Substitua essa função:

```python
def find_order(db: sqlite3.Connection, order_id: int, person: sqlite3.Row) -> sqlite3.Row:
    order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order is None or (person["role"] != "staff" and order["company"] != person["company"]):
        raise HTTPException(404, "No such order")
    return order
```

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py order-of-another-company
```

## Resultados esperados

Antes da correção, o teste do M01 mostra a falha, e o segundo lista o que a Ana recebeu. Entre páginas de HTML está o documento do Bruno (saída encurtada):

```text
E       assert 200 == 404
E             Extra items in the left set:
E             (200, 'practice')
```

Depois dela, os dois passam, e o verificador mostra:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Os comandos deste módulo foram executados no Linux.

## Erros comuns

Esquecer os funcionários, só com `order["company"] != person["company"]`: a Carla trabalha na Nortefrio, que não é dona de nenhum pedido, então perde todos. O verificador diz `this no longer works: the staff opens the order of a supplier`. Comparar depois da mudança: o preço já foi salvo. Pegar a empresa do formulário ou de um campo escondido: a Ana escreve ali o que quiser. Ela precisa vir da sessão.

## Segurança

Trocar um número no endereço é fácil, e isso não o torna permitido. Em um sistema que não é seu, um número pode mostrar os dados de uma pessoa real. Aqui, duas empresas inventadas bastam para a prova.

## Atividade guiada

1. Um colega pôs a comparação só em `order_page`, depois de `find_order`. Para cada uma das seis requisições do teste, com o pedido 4, preveja o status que a Ana recebe e o que o Bruno encontra depois na página dele. Depois experimente e desfaça.
2. Outra pessoa da equipe diz: "troque 1, 2, 3 por identificadores longos e aleatórios, e ninguém vai adivinhar o pedido dos outros". O que isso melhora? Dê duas maneiras de a Ana ainda ter o identificador de um pedido do Bruno.
3. Olhe `/profile`, `/mail` e `/second-factor`. Eles também mostram dados privados, e ninguém compara um dono ali. Por que não têm esta falha?

Compare com a [resposta](../answers/README.pt-BR.md#o-pedido-de-outra-pessoa).

## Resumo

Login não é permissão. Sempre que um número vem do visitante, compare o registro com a pessoa da sessão, em toda porta desse registro e antes de qualquer mudança. Dê a mesma resposta para "não é seu" e "não existe".

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Próxima: Funções que só o menu esconde](../functions-hidden-by-the-menu/README.pt-BR.md)
