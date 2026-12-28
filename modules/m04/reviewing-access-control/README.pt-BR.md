# Revisar o controle de acesso

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Revisar as permissões de um serviço e relatar cada achado com a evidência

## Pré-requisitos

[Testar cada papel](../testing-every-role/README.pt-BR.md).

## Conceitos

Até agora você tinha uma lista de falhas e um verificador. Em uma revisão, não tem nenhum dos dois. Outra equipe entrega um serviço e pergunta: "as permissões estão certas?". Ler o código da primeira à última linha não funciona bem, porque o olho acredita no que lê. Comece pelas regras e procure o lugar em que cada uma é aplicada:

1. **Regras.** Escreva quem pode fazer o quê, nas palavras do negócio. Se ninguém souber dizer, esse é o primeiro achado.
2. **Endereços.** Liste todos, pelo código e não pelas telas.
3. **Perguntas.** Para cada endereço: que papel, registro de quem, que campos, em que estado? E de onde vem cada resposta, do login ou do visitante?
4. **Prova.** Envie a requisição. Uma suspeita sem prova entra no relatório como pergunta.

Cada achado tem quatro partes: o lugar, a prova que qualquer pessoa pode repetir, o impacto sobre pessoas reais e a correção. Escreva também o que você conferiu e achou certo. "Não achei nada aqui" é útil quando diz o que você tentou. "O serviço é seguro" não é, porque nenhuma revisão consegue provar isso.

## Exemplos

O serviço desta aula controla as reservas das docas de descarga da Nortefrio. É um arquivo pequeno e não abre a rede. Copie a pasta dele, na pasta que contém `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m04/reviewing-access-control my-review
cd my-review
python service.py rosa GET "/bookings/1"
python service.py rosa GET "/bookings/3"
python service.py noa GET "/bookings"
```

As regras estão nas primeiras linhas de `service.py`. Rosa e Davi dirigem para duas transportadoras, Mara faz o planejamento, e Noa está em treinamento e ainda não pode fazer nada. Cada comando é uma requisição, e os dados recomeçam a cada vez. Olhe a função por trás do terceiro comando:

```python
def list_bookings(person, form):
    found = BOOKINGS.values()
    if person["role"] == "driver":
        found = [booking for booking in found if booking["carrier"] == person["carrier"]]
    return 200, list(found)
```

## Resultados esperados

```text
200 [{"carrier": "Rota Sul", "hour": 9, "cargo": "Frozen fish", "state": "booked"}]
404 "No such booking"
200 [{"carrier": "Rota Sul", "hour": 9, "cargo": "Frozen fish", "state": "booked"}, {"carrier": "Rota Sul", "hour": 7, "cargo": "Ice", "state": "arrived"}, {"carrier": "Via Norte", "hour": 11, "cargo": "Vaccines", "state": "booked"}]
```

As duas primeiras respostas estão certas. A terceira é um achado, e é assim que se relata:

| Parte | Achado 1 |
|---|---|
| Lugar | `list_bookings`, endereço `GET /bookings` |
| Prova | `python service.py noa GET "/bookings"` mostra as três reservas. A regra diz que quem está em treinamento não pode fazer nada |
| Impacto | Qualquer papel que não seja `driver`, até um criado no ano que vem, lê a carga e os horários de todas as transportadoras |
| Correção | Perguntar a `may_reach` por cada reserva, seja qual for o papel. Um papel desconhecido recebe então uma lista vazia |

## Erros comuns

Relatar tudo que parece estranho: `opening_hours` não tem conferência, e a regra diz que ele é público. Escrever "controle de acesso quebrado" como título: a equipe não sabe o que mudar. Parar no primeiro achado de uma função. Confiar em um bom nome, como `may_reach`, sem olhar quem o chama, e com o quê.

## Segurança

Um relatório de falhas abertas também é um segredo até elas serem fechadas. Envie só a quem vai corrigi-las, por um canal privado, e use dados inventados na prova. Não faça uma prova que apaga algo em um sistema em uso: diga como ver aquilo em uma cópia.

## Atividade guiada

1. Revise o resto de `service.py`. Escreva um achado com as quatro partes para cada problema que conseguir provar e ponha-os em ordem: o que a equipe deve corrigir primeiro? Um campo vai no fim do comando, como em `carrier="Rota Sul" hour=15`. Não abra `fixed.py` ainda.
2. Escreva a seção "O que conferi e achei certo", para pelo menos dois endereços, com as requisições que você tentou.
3. Corrija o seu `service.py` e repita cada prova. Depois faça um uso normal de cada papel: todos ainda conseguem trabalhar?

Compare com a [resposta](../answers/README.pt-BR.md#revisar-o-controle-de-acesso).

## Resumo

Revise das regras para o código: liste os endereços, faça as mesmas perguntas a cada um e prove o que achar com a menor requisição. Relate o lugar, a prova, o impacto e a correção, e diga também o que conferiu e achou certo.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Testar cada papel](../testing-every-role/README.pt-BR.md)
