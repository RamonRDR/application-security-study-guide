# M04: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## O pedido de outra pessoa

1. Nós executamos, e isto é o que a Ana recebe, na ordem do teste:

```text
page       404
comment    404
price      404
document   404
read       200 practice
tracking   400
```

As linhas perigosas são as que parecem certas. O comentário, o preço e o documento foram salvos, e depois o portal mandou a Ana para a página do pedido, que respondeu 404. O Bruno encontra o texto "I was here", um arquivo novo e um preço de 1 centavo. Por isso o teste olha a página do Bruno no fim, e não só os status da Ana. O 400 do rastreamento também não é uma defesa: o portal abriu o endereço, e nada respondeu lá.

2. Impede quem tenta um número depois do outro e esconde quantos pedidos existem. Não responde à pergunta "você pode?". O identificador está no endereço, então aparece no histórico de um computador compartilhado, em uma mensagem com o link, em um log ou em um relatório. Quem saiu da empresa também guarda os links antigos. Uma boa resposta aceita o identificador aleatório como mais uma camada e mantém a comparação.

3. Eles não recebem número nenhum. As funções usam `person["id"]`, que vem da sessão, então não há o que trocar no endereço. Quando uma página é sempre sobre quem pede, esse é o melhor desenho: uma pergunta que ninguém esquece, porque ela não existe.

[Voltar para a aula](../the-order-of-someone-else/README.pt-BR.md)

## Funções que só o menu esconde

1. Antes da correção, a Carla recebe 200 e o preço muda. O teste:

```python
def test_the_staff_does_not_change_a_price(log_in):
    carla = log_in("carla")
    assert carla.post("/orders/2/price", data={"price": "1"}).status_code == 403
    assert "3500 cents, open" in carla.get("/orders/2").text
```

As primeiras linhas de `change_price`:

```python
    if person["role"] != "supplier":
        raise HTTPException(403, "Only the supplier changes the price")
```

Um lado propõe o preço e o outro aceita. Se os funcionários pudessem fazer os dois, uma só pessoa poderia escrever qualquer preço em nome de um fornecedor e aprovar por conta própria. Mais poder do que o trabalho pede é um risco mesmo com gente honesta, porque uma sessão roubada tem o mesmo poder.

2. (a) 403: ela pode ver o pedido, e a função não é para o papel dela. (b) Também 403: o papel é conferido primeiro, e a resposta é igual para qualquer número, então não diz nada sobre o pedido 4. (c) 404: ele não existe. (d) 403: a função não é para fornecedores. (e) 404: o documento pertence a um registro que ela não pode saber que existe.

3. `/feed/orders` e `/webhooks/deliveries`, que outros sistemas chamam, `/health`, e `/docs` com a descrição em `/openapi.json`. As páginas não falam deles, então a lista precisa vir do código: procure `@router` e `@app`, ou abra `/docs`. Uma boa resposta olha as rotas, e não as telas. Em [Testar cada papel](../testing-every-role/README.pt-BR.md) um teste vai fazer essa lista para você.

[Voltar para a aula](../functions-hidden-by-the-menu/README.pt-BR.md)

## Campos que ninguém deveria enviar

1. Quatro chamadas precisam dos dois campos. Em `tests/test_security.py`, elas estão em `test_the_phone_is_a_phone`, `test_long_texts_are_refused` e `test_the_greeting_does_not_run`:

```python
        assert ana.post("/profile", data={"phone": phone, "greeting": "Hello"}).status_code == 422
```

```python
    assert ana.post("/profile", data={"phone": "555-0101", "greeting": "a" * 201}).status_code == 422
```

```python
    page = log_in("ana").post("/profile", data={"phone": "555-0101", "greeting": "{{ 111 * 111 }} for {{ company }}"}).text
```

A última está em `tests/test_portal.py`, em `test_the_greeting_cannot_reach_the_machine`. Ele nunca olhou o status, então o formulário recusado deixou lá a saudação antiga, e o teste ficou contente:

```python
    ana.post("/profile", data={"phone": "555-0101", "greeting": "{{ company.__class__.__mro__ }}"})
```

Para provar que um teste ficou inútil, tire a defesa e veja se ele percebe. Tiramos a conferência do telefone e o limite de 200 caracteres. Antes deste conserto, nenhum outro teste falhou. Depois dele, `test_the_phone_is_a_phone` e `test_long_texts_are_refused` falham, como devem. Devolva as duas defesas.

2. Recusar avisa cedo que alguém está testando campos, ou que um programa tem um erro de digitação: `prise=100` recebe um erro, e não um silêncio. O custo é que uma página com um campo a mais para de funcionar, por exemplo depois de uma versão nova do formulário. Para o perfil, ignorar basta, porque a lista já protege o papel. Para um programa que envia pedidos, recuse: um nome de campo errado é um engano que os dois lados querem conhecer. Outra escolha com um motivo também é boa.

3. Um exemplo:

| Coluna | Quem muda | Onde aparece |
|---|---|---|
| `name`, `company`, `role` | Ninguém no portal. A Nortefrio decide fora dele | O próprio perfil e a página dos funcionários |
| `phone` | A própria pessoa, no perfil | O próprio perfil e a página dos funcionários |
| `password` | A própria pessoa, pela recuperação com um código | Em lugar nenhum, nem como hash |
| `second_factor` | A própria pessoa, na página dele e com um código válido | Uma vez, para a pessoa, antes de ser ligado |

Uma boa tabela tem pelo menos uma coluna que ninguém pode mudar por formulário e separa "quem muda" de "quem vê".

[Voltar para a aula](../fields-nobody-should-send/README.pt-BR.md)

## Separar as empresas

1. O comentário chega à empresa pelo pedido dele, então a consulta junta as duas tabelas e usa a mesma regra. Na classe `Orders`:

```python
    def count_comments(self) -> int:
        query = f"SELECT COUNT(*) FROM comments JOIN orders ON orders.id = comments.order_id WHERE {self.rule}"
        return self.db.execute(query, {"company": self.company}).fetchone()[0]
```

O teste:

```python
from app.store import Orders


def test_comments_are_counted_by_company(portal, log_in):
    log_in("bruno").post("/orders/3/comments", data={"text": "On Monday"})
    db = connect(portal.state.folder)
    people = db.execute("SELECT * FROM people ORDER BY name").fetchall()
    found = {person["name"]: Orders(db, person).count_comments() for person in people}
    db.close()
    assert found == {"ana": 0, "bruno": 1, "carla": 1}
```

Sem `WHERE {self.rule}`, a Ana recebe 1: ela fica sabendo que um concorrente está conversando com a Nortefrio. Um número também é um dado. Apague o método e o teste quando terminar, porque nenhuma página os usa.

2. Só a primeira. A segunda tem letras minúsculas, a terceira recebe o nome de uma variável, e na quarta a palavra antes de `orders` é outra. O teste pega o engano honesto de um colega que escreve como o resto do código. Não impede quem quer passar. Você pode melhorar a expressão, e não consegue torná-la completa, então a revisão do código continua necessária.

3. Nada: o papel não é `staff`, então a regra é `company = 'Nortefrio'`, e nenhum pedido a tem. A pessoa vai reclamar, e ninguém terá visto demais. Esse é um bom padrão. A mudança fica em `Orders.__init__`, o único lugar que transforma uma pessoa em regra, com uma tabela que diz que empresas cada auditor pode ler. Uma boa resposta:

- Não dá ao auditor o papel `staff` "por enquanto", porque os funcionários também aprovam.
- Guarda as empresas nos dados, e não em uma lista de nomes no código.
- Percebe que ler é uma pergunta e mudar é outra. A segunda é o assunto da próxima aula.

[Voltar para a aula](../separating-companies/README.pt-BR.md)

## Um só lugar para decidir

1. Os dois recebem 500, "Something went wrong", com uma referência. A política saiu sem procurar uma pessoa, e a função pediu uma. O log diz:

```text
AttributeError: 'State' object has no attribute 'person'
```

Nada vazou, porque o único caminho para saber quem é a pessoa passa pela política. Mas um erro não é uma boa recusa, e o teste antigo `test_pages_need_a_login` falha e mostra o engano antes do visitante.

2. Um exemplo:

- `POST /logout` para qualquer um está certo: ele encerra só a sessão do cookie que chega, e quem já tem a sessão vencida não deve receber um erro.
- `POST /webhooks/deliveries` diz `PARTNER`, o que promete que a função confere quem chama. Leia a função: ela não confere. É a falha `notice-without-a-signature`, aberta até o M07. A tabela mostra a promessa, e só o código mostra se ela é cumprida.
- `POST /orders/{order_id}/tracking` para os dois papéis é uma pergunta para a Nortefrio: quem realmente usa? Menos gente com uma função significa menos sessões que valem o roubo.

Uma boa resposta abre as funções das regras `ANYONE` e `PARTNER`, porque nada mais confere essas requisições.

3. Abre a aprovação a todos os fornecedores, para todos os pedidos deles, e "esta semana" não está escrito em lugar nenhum. Cada um poderia escrever um preço e aprovar por conta própria. Melhor: outra pessoa da equipe da Nortefrio aprova, com a própria conta. Se não há ninguém, o pedido espera, e a Nortefrio precisa de uma segunda pessoa com esse papel. Uma boa resposta mantém separados quem propõe e quem aprova, e não empresta a senha da Carla.

[Voltar para a aula](../one-place-to-decide/README.pt-BR.md)

## Abusar de uma regra de negócio

1. Com o método antigo, o teste falha: o estado era `open` quando foi lido, e o preço de um pedido aprovado virou 99000. Com o novo ele passa, porque o comando olha o estado no momento da mudança.

```text
E       Failed: DID NOT RAISE HTTPException
```

No portal em execução, essa brecha estava fechada por acidente. Cada requisição de uma pessoa com login primeiro escreve a hora na sessão, e o SQLite deixa só uma conexão escrever por vez, então as requisições esperam na fila. Se a sessão ou o banco mudar, o acidente acaba. O comando novo não depende dele.

2. Um exemplo:

| Caso | Requisição válida | Regra que faltava e lugar |
|---|---|---|
| (a) | O mesmo cupom no segundo pedido, ou duas vezes no primeiro | Um uso por fornecedor. A tabela de cupons usados aceita cada fornecedor uma vez (`UNIQUE`), então duas requisições ao mesmo tempo também não passam |
| (b) | `quantity=-5`, ou 10 caixas de um pedido de 4, ou as mesmas 4 devolvidas duas vezes | De 1 até o que foi entregue menos o que já voltou, no mesmo comando que registra a devolução |
| (c) | O Bruno reserva todas as horas da semana, e a Ana não consegue descarregar | Um limite de reservas abertas por empresa, e cada uma ligada a um pedido aprovado |

Uma boa resposta tem uma requisição que passa por toda conferência de tipo e de login, uma regra nas palavras do negócio e uma conferência no servidor no momento da mudança.

3. Uma linha nova: `"canceled": ("open", "approved")`. As outras três funções não precisam de nada. O preço e a aprovação pedem `open`, e a entrega pede `approved` ou `sent`, então já recusam um estado que não existia quando foram escritas. Esse é o valor de uma lista do que é permitido. O cancelamento em si precisa de um método, de um endereço com a sua regra na política e de uma pergunta para a Nortefrio: um fornecedor pode cancelar depois da aprovação sem avisar ninguém?

[Voltar para a aula](../abusing-a-business-rule/README.pt-BR.md)

## Testar cada papel

1. A tabela inteira está no arquivo da etapa. Estas são as linhas em que é mais fácil errar:

```python
    ("GET", "/", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: OPEN}),
    ("POST", "/orders/{order_id}/price", {VISITOR: {401}, SUPPLIER: OPEN, STAFF: {403}}),
    ("POST", "/orders/{order_id}/approval", {VISITOR: {401}, SUPPLIER: {403}, STAFF: OPEN}),
    ("POST", "/webhooks/deliveries", {VISITOR: OPEN, SUPPLIER: OPEN, STAFF: OPEN}),
```

A primeira é 401 para um visitante, embora a regra seja `ANYONE`: a página só manda o navegador para `/orders`, e essa pede o login. A última está aberta porque um aviso vazio recebe 422, e não 401. A tabela mostra uma falha que o M07 vai fechar, e então esta linha muda.

2. O que vimos, com o arquivo da etapa no lugar:

- (a) `test_every_role_on_every_address[GET /staff/people-ana]`, e também o seu teste do M00.
- (b) Só `test_no_address_is_missing_from_the_table`. A política tem a regra, e a tabela não tem a linha. Ao escrever a linha, a pessoa precisa decidir o que a Ana recebe, e o engano aparece.
- (c) Nenhuma linha da tabela. Cinco outros testes falham, os que olham o pedido de outra empresa. A tabela conhece portas, e não donos.

3. Um exemplo da lista:

- Tabela de testes: uma coluna nova `auditor`, com `OPEN` nas páginas que leem pedidos e `{403}` em tudo que os muda. Uma pessoa com esse papel nos dados da prática.
- Política: `AUDITOR`, acrescentado às regras da lista, da página de um pedido e do documento. `PEOPLE` não o inclui sem você pedir, então todo o resto começa fechado.
- `Orders`: o `__init__` dá todos os pedidos a `staff` e agora a `auditor`. Sem isso, a pessoa vê uma lista vazia.
- Páginas: em `order.html`, o botão da aprovação aparece para todos que não são fornecedores. O auditor o veria e receberia 403. Ele precisa de `person.role == "staff"`.

O engano mais perigoso é acrescentar o auditor a `PEOPLE`, que é rápido e abre os comentários e os documentos para escrita. Uma boa resposta lê cada uso dos papéis antigos, e não só acrescenta um nome.

[Voltar para a aula](../testing-every-role/README.pt-BR.md)

## Revisar o controle de acesso

1. Plantamos cinco problemas, e o primeiro era o exemplo. Estes são os outros quatro, na ordem que nós escolheríamos:

| Lugar | Prova | Impacto | Correção |
|---|---|---|---|
| `remove_booking` | `rosa DELETE "/bookings/3"` responde 200 | Qualquer pessoa com login, até Noa, apaga a reserva de qualquer transportadora, e também a de quem já chegou | Levar este endereço antigo a `cancel_booking`, que tem as conferências |
| `move_booking` | `rosa POST "/bookings/3/move" carrier="Via Norte" hour=17` responde 200 | Alguém escreve o nome de uma concorrente e muda o horário do caminhão dela. Vacinas esperam do lado de fora | Pegar a transportadora do login, com `may_reach`, e ignorar o campo |
| `read_bookings` | `rosa GET "/bookings/1,3"` mostra as duas | Só o primeiro número é conferido. Uma reserva própria abre todas as outras | Conferir cada reserva da lista e recusar tudo se uma falhar |
| `read_report` | `rosa GET "/reports/1"` responde 200 | A criação exige o papel de planejamento, e a leitura não. Os números são 1, 2, 3 | Pedir o papel nos dois passos |

Mudar dados dos outros vem antes de ler, e apagar vem primeiro porque só precisa de um número. Outra ordem com um motivo também é boa. O seu relatório está bom quando:

- Cada prova pode ser copiada, executada e vista por alguém que não leu o código.
- Cada impacto diz quem perde o quê, e não só "acesso não autorizado".
- Cada correção fecha a causa. Recusar Noa pelo nome, ou o número 3, não fecha.
- Ele não relata `opening_hours`, que é público pela regra.

2. Um exemplo:

- `POST /bookings/N/cancel`: Rosa com a sua reserva 1 (200), com a reserva 2, que já chegou (409), com a reserva 3, de outra transportadora (404), e com o número 9, que não existe (404, o mesmo texto). Não achei nada aqui.
- `POST /reports`: Rosa e Noa (403), Mara (200). Não achei nada aqui.
- Fora desta revisão: o login. O serviço recebe o nome da pessoa pronto.

3. Uma solução está em `fixed.py`, que roda do mesmo jeito: `python fixed.py rosa GET "/bookings/1,3"`. As duas primeiras funções dele:

```python
def list_bookings(person, form):
    # One question for every role, so a role that nobody thought of receives an empty list.
    return 200, [booking for booking in BOOKINGS.values() if may_reach(person, booking)]


def read_bookings(person, form, numbers):
    found = [BOOKINGS.get(int(number)) for number in numbers.split(",")]
    if not all(booking and may_reach(person, booking) for booking in found):
        return MISSING
    return 200, found
```

Os usos normais para repetir: Rosa lê, move e cancela a reserva 1, Mara move a reserva 3 e lê o relatório 1, e Noa lê o horário de funcionamento. Se um deles parou, a correção fechou demais.

[Voltar para a aula](../reviewing-access-control/README.pt-BR.md)
