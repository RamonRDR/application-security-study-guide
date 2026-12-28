# Incidente, do alerta ao relatório

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Reconstruir um ataque pelos logs, contê-lo, corrigir a falha e escrever o relatório.

**Nível:** Senior · **Tempo:** 8-10 horas · **Antes:** [Responder a um incidente](../../modules/m08/responding-to-an-incident/README.pt-BR.md)

## Contexto

Um clube de cafés dá pontos aos seus membros, que podem enviá-los uns aos outros. As pessoas de uma casa dividem um login e escolhem um perfil. Os caixas dos cafés usam chaves. Às 7h55 de 15 de setembro de 2026, chega um alerta: um membro que entrou ontem recebeu 1570 pontos de 4 membros.

Você está de plantão e o abre às 8h05. Alguém já copiou as evidências: o log de segurança dos últimos dois dias, o banco como estava naquele momento e o texto do alerta. As pessoas e os endereços são inventados, e as horas estão em UTC.

Um alerta é um começo, e não uma conclusão. Ele pode contar uma pessoa honesta e esquecer uma que foi alcançada. Você vai reconstruir o que aconteceu, parar, fechar a falha que permitiu e explicar às pessoas que confiaram no clube.

## Requisitos

1. Preencha `timeline.json`. `account` é a conta que atacou, e `addresses` são os endereços que ela usou. `first_switch` é a hora da primeira vez que ela entrou em um perfil de outra casa, e `last_action` é a hora do último evento do ataque. Copie as horas como estão no log.
2. No mesmo arquivo, `reached` são os nomes dos membros cujo perfil foi acessado, `points` é quantos pontos cada um perdeu no ataque, sem quem não perdeu nenhum, e `keys` são os números das chaves que o ataque criou.
3. Complete `contain` em `app/contain.py`. Para cada nome, ela encerra as sessões abertas que esse membro abriu, as sessões abertas que estão usando o perfil desse membro e as chaves desse membro. Mais ninguém é incomodado.
4. Ela não apaga nenhuma linha: escreve a hora em `ended` e não toca em uma que já tinha terminado. Escreve um evento `contained` para cada membro, com o nome em `member`. Com um nome desconhecido, lança `LookupError` com um texto que tem o nome, e não muda nada.
5. Feche a falha em `app/main.py`. Uma conta entra só no próprio perfil e nos da sua casa. Para qualquer outro, a resposta é a de um perfil que não existe, 404 e `No such profile`, e o evento `switch_refused` é escrito, com o número em `asked`.
6. Escreva `report.md`, em qualquer idioma, a partir do modelo. Toda hora tem uma fonte, e o que o log não consegue dizer tem a sua própria lista.

## Início

Execute os dois comandos na pasta do guia, com o ambiente do seu Stockgate ativo. O primeiro cria o projeto ao lado do guia. O segundo o verifica quantas vezes você quiser, e nunca o muda:

```bash
python practice/exercise.py start m09/incident-from-alert-to-report ../incident-from-alert-to-report
python practice/exercise.py check m09/incident-from-alert-to-report ../incident-from-alert-to-report
```

A pasta `evidence` tem `alert.txt`, `events.jsonl` e `club.sql`. Só leia. Em cada evento, `account` é quem fez login e `member` é o perfil em uso. Um evento com `key` veio de uma chave e não tem conta. Siga um valor com algumas linhas de Python:

```python
import json
for line in open("evidence/events.jsonl", encoding="utf-8"):
    if "192.0.2.21" in json.loads(line).values():
        print(line, end="")
```

`python -m app` inicia o serviço em `http://127.0.0.1:8010` com uma cópia do banco em `data`, e `python -m app.contain data NAME` trabalha nessa cópia. Execute o serviço uma vez antes da primeira contenção, e apague `data` para voltar às 8h05. O login é de outro serviço. Só nesta cópia, o texto de uma sessão é `practice-s01` a `practice-s09`, na ordem da tabela, e o texto de uma chave é `practice-k1` a `practice-k4`.

## O que o verificador vê

O verificador compara `timeline.json` com os fatos, aplica a contenção a alguns membros em uma cópia dos dados e testa todas as sessões e chaves depois. Também tenta entrar em perfis de outras pessoas e muda de perfil dentro de uma casa.

Ele não sabe quais nomes você conteria na vida real, nem em que ordem. Procura um `TODO` esquecido em `report.md` e não lê mais nada ali. Peça a um colega que leia o relatório sem a sua ajuda, e depois compare com a [solução](solution/README.pt-BR.md).

## Rubrica

| Critério | Precisa melhorar | Bom | Muito bom |
|---|---|---|---|
| Reconstrução | Segue só o alerta ou um endereço | Segue a conta, os endereços e a chave | Explica por que cada evento honesto não faz parte |
| Certeza | Suposições aparecem como fatos | Provado, provável e desconhecido estão separados | Diz que registro novo responderia ao desconhecido |
| Contenção | Algo fica aberto, ou todos saem | Os alcançados e o atacante, com as evidências guardadas | Diz o que custou a pessoas honestas e quem as avisou |
| Causa e ações | Uma pessoa é culpada, ou "tomar cuidado" | Uma causa no sistema, e ações com responsável e data | Cada ação teria evitado ou encurtado este incidente |

## Extensões

1. Escreva a regra de um alerta que teria avisado na primeira visita, e teste-a com os dois dias do log. Quem ela incomoda?
2. Como você devolve os pontos, se `mauro` já gastou uma parte deles?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Revisão de um serviço herdado](../inherited-service-review/README.pt-BR.md)
