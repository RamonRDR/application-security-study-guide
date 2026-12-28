# Requisitos de segurança

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Transformar uma ameaça em um requisito que um teste consiga conferir

## Pré-requisitos

[Ordenar por risco](../ordering-by-risk/README.pt-BR.md) e o jeito de escrever um teste de [Seu primeiro teste de segurança](../../m00/your-first-security-test/README.pt-BR.md).

## Conceitos

Uma ameaça diz o que alguém poderia fazer. A equipe também precisa saber quando o trabalho está pronto. Um requisito é a frase que diz isso, e tem quatro partes:

1. **Quem:** um fornecedor
2. **Ação:** que abre o pedido de outra empresa
3. **Resposta:** recebe 404,
4. **Efeito:** e a página não mostra o item nem o preço.

Compare com "o acesso aos pedidos deve ser seguro". Duas pessoas leem e imaginam dois sistemas, e nenhum teste consegue dizer que é falso. Se você não consegue imaginar o teste, a frase é um desejo.

Diga o que precisa ser verdade, e não como fazer. "`find_order` deve comparar a empresa" prende a equipe a uma função. A regra sobre o fornecedor continua valendo quando essa função não existir mais. E escreva também o outro lado: "os funcionários abrem o pedido de qualquer empresa". Sem isso, um portal que recusa todo mundo cumpre o requisito.

Alguns requisitos não cabem em um teste. "A chave do feed muda quando alguém sai da equipe" é conferido por uma pessoa, com uma data em uma lista. Ainda é um bom requisito, porque alguém consegue dizer sim ou não.

## Exemplos

Esta é a T4 como teste, em um arquivo novo, `tests/test_requirements.py`:

```python
def test_a_supplier_does_not_open_the_order_of_a_competitor(log_in):
    answer = log_in("ana").get("/orders/3")
    assert answer.status_code == 404
    assert "Wooden pallets" not in answer.text
```

Por que 404, e não 403? Um 403 contaria à Ana que o pedido 3 existe. Aqui a resposta é a mesma de um pedido que não existe. A equipe escolhe, e o requisito registra a escolha.

Execute e veja falhar. Você não vai corrigir essa falha agora, porque ela é o assunto do M04, e um teste que fica vermelho esconde o próximo problema. Então mude o arquivo e marque o teste como uma falha esperada, com o número da ameaça:

```python
import pytest


@pytest.mark.xfail(strict=True, reason="T4, waits for M04")
def test_a_supplier_does_not_open_the_order_of_a_competitor(log_in):
    answer = log_in("ana").get("/orders/3")
    assert answer.status_code == 404
    assert "Wooden pallets" not in answer.text
```

```bash
python -m pytest -q -rx tests/test_requirements.py
```

## Resultados esperados

Sem a marca, o teste prova a ameaça (a saída está resumida):

```text
>       assert answer.status_code == 404
E       assert 200 == 404
E        +  where 200 = <Response [200 OK]>.status_code
1 failed in 0.08s
```

Com a marca, o requisito fica em uma lista de trabalho aberto, e a suíte continua verde (também resumida):

```text
XFAIL tests/test_requirements.py::test_a_supplier_does_not_open_the_order_of_a_competitor - T4, waits for M04
1 xfailed in 0.09s
```

A palavra `strict` importa. Quando alguém corrigir o portal, o teste passa, e o [pytest mostra isso como uma falha](https://docs.pytest.org/en/stable/how-to/skipping.html), porque a marca deixou de ser verdadeira:

```text
[XPASS(strict)] T4, waits for M04
```

Então você apaga a marca, e o teste vira um teste comum, que protege a correção.

## Erros comuns

Marcar um teste antes de vê-lo falhar: o `xfail` também esconde um endereço errado ou um erro de digitação no teste. "Deve seguir as melhores práticas": quais, e quem confere? Colocar três regras em uma frase: quando o teste falha, ninguém sabe qual. Inventar um limite, como 5 MB, e apresentá-lo como lei: escreva que a equipe o escolheu e por quê.

## Segurança

Uma lista de requisitos que esperam é uma lista de portas abertas. Em um projeto real, guarde em um lugar privado, com uma data para cada linha. Em um repositório público, um teste com o motivo "qualquer um vira funcionário" conta para todo mundo antes de você corrigir.

## Atividade guiada

1. Acrescente a seção `## Requirements`. Escreva um para cada uma das ameaças T1, T5, T7 e T9, com as quatro partes e o número da ameaça.
2. Transforme a T5 em um teste em `tests/test_requirements.py`. Veja falhar, leia o motivo e só então marque. A página "Profile" mostra o nome, a empresa e o papel.
3. Para os outros três, escreva só o nome do teste, como uma frase completa.
4. Conserte este requisito: "O sistema deve proteger as senhas contra hackers com segurança forte".

Compare com a [resposta](../answers/README.pt-BR.md#requisitos-de-segurança).

## Resumo

Um requisito diz quem, faz o quê, recebe que resposta e com que efeito, e não diz como construir. Se ninguém consegue dizer "isto é falso", reescreva. Uma falha esperada e estrita mantém visíveis os que estão abertos e avisa quando um deles é cumprido.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Ordenar por risco](../ordering-by-risk/README.pt-BR.md) · [Próxima: Manter o modelo atualizado](../keeping-the-model-alive/README.pt-BR.md)
