# M00: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## O que é segurança de aplicações

1. Ameaça. Ela existe mesmo que o sistema não tenha falha. Uma falha seria, por exemplo, uma conta que continua funcionando depois que a pessoa saiu.
2. Falha. O sistema permite algo que deveria limitar.
3. Risco. A frase tem a chance e o dano.
4. É a misturada. A falha é a página que mostra a consulta. A ameaça é o visitante que prepara um ataque com ela.

Os seus três estão bons quando a falha cita algo que você poderia mudar, a ameaça cita alguém e uma ação, e o risco diz a chance e o tamanho do dano. "Hackers poderiam invadir" não tem falha nem dano, então ninguém consegue agir.

[Voltar para a aula](../what-is-application-security/README.pt-BR.md)

## Permissão e limites

1. Ainda não. O seu amigo é dono do conteúdo, e não do serviço que o executa, e uma frase em uma conversa não tem limites. A empresa que aluga a loja também precisa permitir, muitas vezes em uma página pública de regras.
2. Não. `mail.example` não está na lista, então está fora, mesmo com o mesmo dono. Você pode avisar a empresa que o endereço existe ou pedir uma permissão maior.
3. Pare aí. A falha está provada, e o laço só copia dados. Escreva o relatório com um exemplo, esconda o que identifica pessoas e diga que você não foi além. No sábado, até o primeiro teste já está fora.
4. Sim. A máquina e a cópia são suas, a licença do guia permite, e o portal só responde à sua máquina.

Uma boa permissão para o seu amigo cita as pessoas e os sistemas. Por exemplo:

- **Quem:** Bruno, dono da loja, junto com as regras para testes do serviço que ele aluga.
- **O quê:** só a loja de teste, com duas contas criadas para isso.
- **Como:** à mão, sem muitas requisições ao mesmo tempo e sem mensagens para clientes.
- **Quando:** de segunda a sexta da próxima semana.
- **A quem avisar:** Bruno, pelo telefone que ele informou, no mesmo dia.

[Voltar para a aula](../permission-and-limits/README.pt-BR.md)

## O portal Stockgate

1. O M03 ensina cinco. A etapa 0.6 corrige mais, seis, porque junta dois módulos: o M06 com duas e o M07 com quatro.
2. Em `app/orders.py`, função `change_price`. Ela não confere o status do pedido, então um preço já aprovado ainda pode mudar.
3. `script-in-a-comment`, em `app/templates/order.html`. A função que salva o comentário guarda um texto, o que está certo. O erro acontece quando a página mostra esse texto como se fosse parte do HTML.
4. A03, Software Supply Chain Failures: problemas que vêm com os pacotes e as ferramentas de outras pessoas. Para plantar essa falha, seria preciso instalar na sua máquina um pacote com um problema conhecido. O guia nunca faz isso. O M08 ensina o assunto com ferramentas que conferem a lista de pacotes.

[Voltar para a aula](../the-stockgate-portal/README.pt-BR.md)

## Preparar o ambiente

1. O telefone novo continua lá, porque está no arquivo `data/stockgate.db`. Você também continua com o login feito: a sessão é uma linha no mesmo arquivo, e o seu navegador guardou o cookie com o número dela.
2. O portal cria o arquivo de novo com os dados originais. O telefone é o antigo, e você precisa fazer login, porque a linha da sua sessão sumiu. É o jeito mais rápido de desfazer um experimento.
3. Ela confere que o endereço do visitante é da mesma máquina e que o nome na requisição é `127.0.0.1` ou `localhost`. A segunda conferência barra uma página de outro site que dá o nome dela à sua máquina. Nos dois casos a resposta é 403, com este texto:

```text
This practice portal answers only to its own machine
```

[Voltar para a aula](../preparing-the-environment/README.pt-BR.md)

## Seguir uma requisição

1. A página envia `phone` e `greeting`. A função também aceita `company` e `role`, que nenhum formulário do portal mostra.
2. A tabela:

| Dado | No que o código acredita | Onde é conferido |
|---|---|---|
| Cookie de sessão | Ele diz quem é a pessoa | `current_person`, com números fáceis de adivinhar |
| `phone` | É um telefone | Em lugar nenhum, mas a página mostra como texto, então o dano é pequeno |
| `greeting` | É uma frase | Em lugar nenhum. `profile` executa como um template |
| `company` e `role` | Ninguém vai enviar | Em lugar nenhum. Um fornecedor que envia `role=staff` vira funcionário |

3. Não. A linha `for column in ("company", "role", "phone", "greeting"):` tem uma lista fixa, e o visitante só decide quais desses quatro nomes estão no formulário. A f-string não é uma injeção aqui. O erro está na lista, que tem dois nomes a mais. Um alarme sobre a f-string apontaria para a linha certa pelo motivo errado.

[Voltar para a aula](../following-a-request/README.pt-BR.md)

## Seu primeiro teste de segurança

1. O guia usa 409: a requisição está bem formada e a Ana pode mudar preços da empresa dela, mas o pedido entra em conflito com o estado atual. Um 403 também é defensável, se a sua equipe o usa para toda recusa. O que importa é o teste e o portal concordarem em um.
2. Uma solução:

```python
def test_an_approved_price_does_not_change(log_in):
    ana = log_in("ana")
    assert ana.post("/orders/1/price", data={"price": "99000"}).status_code == 409
    assert "12000 cents, approved" in ana.get("/orders/1").text
```

3. O portal aceitou a mudança, e o cliente do teste seguiu até a página do pedido:

```text
E       AssertionError: assert 200 == 409
```

O segundo `assert` importa. Um portal que responde 409 depois de salvar o preço novo passaria em um teste que confere só o status.

[Voltar para a aula](../your-first-security-test/README.pt-BR.md)

## Provar, corrigir e conferir

1. O pedido precisa estar aberto. Todo o resto é recusado:

```python
    order = find_order(db, order_id, person)
    if order["status"] != "open":
        raise HTTPException(409, "The price was already approved")
    db.execute("UPDATE orders SET price = ? WHERE id = ?", (price, order_id))
```

O verificador aceita as duas falhas juntas, e os 38 testes passam:

```bash
python ../application-security-study-guide/practice/check.py staff-page-open-to-suppliers price-changed-after-the-approval
```

```text
2 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

2. Um pedido `sent` ou `delivered`, já enviado ou entregue. Ele também passou pela aprovação, e o preço dele está tão fechado quanto antes. O colega escreveu uma lista do que é proibido, e a lista não estava completa. A regra diz o que é permitido, "só enquanto está aberto", e um status que alguém criar no ano que vem será recusado sem nenhuma mudança.
3. Este teste falha com a correção do colega e passa com a sua:

```python
def test_a_sent_order_does_not_change_its_price(visitor, log_in):
    visitor.post("/webhooks/deliveries", json={"order": 1, "status": "sent"})
    ana = log_in("ana")
    assert ana.post("/orders/1/price", data={"price": "99000"}).status_code == 409
    assert "12000 cents, sent" in ana.get("/orders/1").text
```

Você reparou que `visitor` nunca fez login e mesmo assim mudou o status de um pedido? Essa é outra falha plantada, `notice-without-a-signature`, e o módulo M07 a corrige. O M04 volta às duas falhas desta aula e pergunta como nunca esquecer uma conferência assim.

[Voltar para a aula](../prove-fix-and-check/README.pt-BR.md)
