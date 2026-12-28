# Seu primeiro teste de segurança

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Escrever um teste que falha com a falha aberta e passa quando ela é corrigida

## Pré-requisitos

[Seguir uma requisição](../following-a-request/README.pt-BR.md). Os testes usam o pytest e as fixtures dele; para revisar, veja [fixtures](https://github.com/RamonRDR/software-testing-study-guide/blob/v1.0.0/modules/m03/first-fixture/README.pt-BR.md).

## Conceitos

Um teste de segurança envia uma requisição que não deveria funcionar e confere que ela não funcionou. Ele é escrito a partir da regra, não do ataque: "um fornecedor não pode abrir a página dos funcionários". Com a falha aberta, o teste falha. Com a falha corrigida, ele passa e continua no projeto para avisar se a falha voltar.

A primeira falha do teste é a prova, então leia por que ele falhou. Um teste pode ficar verde, ou vermelho, por um motivo que não tem relação com a falha. Três hábitos evitam isso:

- Use a pessoa certa: alguém com login e sem a permissão.
- Espere uma resposta exata, como 403, e não "qualquer coisa menos 200".
- Confira também o efeito: o segredo não está na resposta, ou o dado não mudou.

## Exemplos

A fixture `log_in`, em `tests/conftest.py`, cria um portal com dados novos e devolve um cliente que já fez login. Crie o arquivo `tests/test_security.py`:

```python
def test_the_staff_page_is_closed_to_suppliers(log_in):
    answer = log_in("ana").get("/staff/people")
    assert answer.status_code == 403
    assert "555-0100" not in answer.text
```

```bash
python -m pytest -q tests/test_security.py
```

O número `555-0100` é o telefone da Carla. Agora compare com este outro teste, que parece igual:

```python
def test_the_staff_page_is_closed(visitor):
    assert visitor.get("/staff/people").status_code != 200
```

## Resultados esperados

O primeiro teste falha, e o motivo é a falha: o portal entregou a página para a Ana.

```text
>       assert answer.status_code == 403
E       assert 200 == 403
E        +  where 200 = <Response [200 OK]>.status_code
```

O segundo teste passa, com a falha totalmente aberta. `visitor` não fez login, então o portal responde 401, que é diferente de 200. O teste prova que um desconhecido não entra, e o nome dele promete muito mais.

## Erros comuns

Escrever um teste que espera a falha, como `assert answer.status_code == 200`: ele fica vermelho no dia em que você corrige o portal. Testar só com um desconhecido: a maioria das falhas de permissão precisa de alguém que está dentro. Ver vermelho e seguir sem ler: um endereço errado dá 404, que também é diferente de 403.

## Segurança

Estes testes criam um portal na memória do teste, com uma pasta temporária. Eles não tocam na sua pasta `data` nem abrem uma porta. Nunca escreva em um teste o endereço de um sistema que não é seu: testes são executados muitas vezes, e também nas máquinas de outras pessoas.

## Atividade guiada

A regra: "o preço de um pedido só pode mudar enquanto o pedido está aberto". O pedido 1 é da Serra Azul, custa 12000 centavos e já foi aprovado. O formulário envia o campo `price` para `/orders/1/price`.

1. Antes de escrever, escolha o status que o portal deveria responder e diga por quê.
2. Acrescente a `tests/test_security.py` um teste que confere o status e o efeito. Para enviar um formulário, use `ana.post(address, data={"price": "99000"})`.
3. Execute e copie a linha que prova a falha.

Deixe os dois testes falhando. A próxima aula corrige o portal. Compare com a [resposta](../answers/README.pt-BR.md#seu-primeiro-teste-de-segurança).

## Resumo

Escreva a regra como um teste, com uma pessoa que está dentro e não tem permissão, um status exato e um efeito. Veja falhar e leia o motivo. Só então você tem uma prova.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Seguir uma requisição](../following-a-request/README.pt-BR.md) · [Próxima: Provar, corrigir e conferir](../prove-fix-and-check/README.pt-BR.md)
