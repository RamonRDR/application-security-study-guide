# Provar, corrigir e conferir

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Provar uma falha, corrigir a causa e conferir que o portal continua funcionando

## Pré-requisitos

[Seu primeiro teste de segurança](../your-first-security-test/README.pt-BR.md), com os dois testes falhando em `tests/test_security.py`.

## Conceitos

O guia inteiro usa um ciclo. Você já fez o primeiro passo:

1. **Provar.** Um teste falha porque a falha está aberta.
2. **Corrigir a causa.** Pergunte por que o ataque foi possível e mude isso. Uma correção que reconhece um ataque deixa a porta aberta para o próximo.
3. **Conferir.** O ataque parou, e todos os outros continuam trabalhando. Um portal que recusa tudo resiste a qualquer ataque e não serve para nada.

Para o terceiro passo você tem duas ferramentas. Os seus testes olham de dentro. O verificador do guia olha de fora: ele inicia uma cópia nova do seu portal, ataca e depois usa o portal de 13 jeitos normais. Ele diz o que está errado, não como corrigir.

## Exemplos

Na pasta `my-stockgate`, com o ambiente ativo, pergunte ao verificador sobre a página dos funcionários:

```bash
python ../application-security-study-guide/practice/check.py staff-page-open-to-suppliers
```

Por que o ataque foi possível? O template esconde o link dos fornecedores, e a função nunca pergunta quem é a pessoa. A causa é a pergunta que falta, então a correção fica na função. Em `app/people.py`, importe `HTTPException`:

```python
from fastapi import APIRouter, HTTPException, Request
```

Depois coloque a pergunta no lugar do comentário `PLANTED FLAW: staff-page-open-to-suppliers`:

```python
    if person["role"] != "staff":
        raise HTTPException(403, "Only the staff")
```

Execute de novo o teste da última aula e o verificador:

```bash
python -m pytest -q tests/test_security.py -k staff
python ../application-security-study-guide/practice/check.py staff-page-open-to-suppliers
```

## Resultados esperados

Antes da correção, o verificador mostra:

```text
problem: staff-page-open-to-suppliers: the attack still works
1 flaw(s) attacked, 13 normal use(s): 1 problem(s).
```

Depois dela, o teste passa, e o verificador mostra:

```text
1 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

Veja o que ele diz sobre três correções que parecem razoáveis e estão erradas:

| Correção errada | O verificador |
|---|---|
| Recusar a pessoa do seu teste: `if person["name"] == "ana"` | `the attack still works`, porque o Bruno entra |
| Fechar a página para todos | `this no longer works: the staff reads the phone of each person` |
| Esquecer de importar `HTTPException` | `the attack caused an internal error: GET /staff/people` |

A última merece atenção. Os dados não vazaram, mas só porque o código quebrou. Uma defesa que funciona por acidente some por acidente.

## Erros comuns

Corrigir antes de provar: você não sabe se fechou alguma coisa. Mudar o teste até ele passar: quem decide é a regra, não o código. Ler "0 problem(s)" como "o portal é seguro": significa que estes ataques e estes usos deram o resultado esperado, e nada mais. A atividade mostra uma correção errada que o verificador aceita.

## Segurança

O verificador executa o seu código, em `127.0.0.1` e com dados temporários, então use só com código que você escreveu ou leu. Não mude os arquivos dele para atacar outro endereço.

## Atividade guiada

Agora faça o ciclo por conta própria, com `price-changed-after-the-approval`. O seu teste da última aula já é a prova.

1. Corrija a causa em `change_price`, em `app/orders.py`. A função `find_order` devolve o pedido, com o `status` dele. Execute todos os testes e o verificador.
2. Um colega corrigiu com `if order["status"] == "approved":`. O verificador não acha problema. Que pedido ainda pode mudar de preço? Veja os valores de `status` em `app/partners.py`.
3. Escreva o teste que pega a correção do seu colega. A transportadora muda um status com `visitor.post("/webhooks/deliveries", json={"order": 1, "status": "sent"})`.

Compare com a [resposta](../answers/README.pt-BR.md#provar-corrigir-e-conferir). Guarde a pasta `my-stockgate`: os próximos módulos continuam a partir dela.

## Resumo

Prove com um teste que falha, corrija a causa e confira os dois lados: o ataque parou, e as pessoas continuam trabalhando. Prefira uma regra que diz o que é permitido a uma lista do que é proibido. Um verificador acha o que conhece, então os seus testes continuam importantes.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Seu primeiro teste de segurança](../your-first-security-test/README.pt-BR.md)
