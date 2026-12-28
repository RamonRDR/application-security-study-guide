# Responder a um incidente

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Conter um incidente, guardar as evidências e escrever um relatório sem culpados

## Pré-requisitos

[Receber o aviso de uma falha](../receiving-a-report/README.pt-BR.md), e o `app/alerts.py` de [Eventos que merecem alerta](../events-worth-an-alert/README.pt-BR.md).

## Conceitos

Um alerta diz que alguém entrou como Bruno. O seu primeiro impulso é consertar: trocar a senha, reiniciar o portal, apagar os arquivos estranhos. Cada uma dessas ações também destrói o que contaria como a pessoa entrou. Em um incidente, a ordem das ações importa mais do que a velocidade de cada uma:

1. **Defina quem coordena.** Uma pessoa decide e anota os horários, e não conserta.
2. **Guarde as evidências.** Copie o log e o banco antes de mudá-los e guarde o hash de cada cópia. Leva um minuto.
3. **Contenha.** Escolha a menor ação que para o dano agora. Se o dano continua enquanto você copia, contenha primeiro e anote que fez isso.
4. **Descubra o que foi alcançado.** Separe o que está provado, o que é provável e o que o log não consegue dizer.
5. **Avise quem precisa saber.** Com dados pessoais pode haver um prazo legal. No [GDPR](https://gdpr-info.eu/art-33-gdpr/), são 72 horas depois de você tomar conhecimento. O jurídico decide, desde o primeiro dia.
6. **Volte e aprenda.** Feche a causa e escreva um relatório sem culpados.

Sem culpados não é só gentileza. Se o relatório diz "o Bruno escolheu uma senha fraca", a próxima pessoa esconde um erro. Se diz "o portal aceitou uma senha que dava para adivinhar, e ninguém leu o alerta até as 9h20", há duas coisas para corrigir.

## Exemplos

Copie o plano da etapa para o seu projeto e leia agora, em um dia calmo. Copie também a pasta de um incidente inventado:

```bash
cp -r ../application-security-study-guide/stockgate/1.0/docs docs
cp -r ../application-security-study-guide/practice/m08/responding-to-an-incident incident
```

A história: em 11 de junho de 2026, às 8h40, o Bruno liga para a Carla, porque o portal recusa a senha. Às 9h20 você abre os logs dos dois últimos dias, no formato de `app/events.py`. As horas estão em UTC, e as pessoas e os endereços são inventados. Primeiro os hashes, depois os alertas e depois um endereço ao longo do dia:

```bash
python -c "import hashlib, sys; [print(hashlib.sha256(open(n, 'rb').read()).hexdigest(), n) for n in sys.argv[1:]]" incident/events/2026-06-10.jsonl incident/events/2026-06-11.jsonl
python -m app.alerts incident/events/2026-06-10.jsonl
python -m app.alerts incident/events/2026-06-11.jsonl
python incident/follow.py from 203.0.113.50 incident/events/2026-06-11.jsonl
```

## Resultados esperados

O dia 10 não tem alerta. O dia 11 tem quatro:

```text
ALERT: 203.0.113.50 tries the logins of 7 people. Check if any login of this address was accepted
ALERT: bruno entered after 4 refused logins. Ask bruno by another channel, and end the sessions
ALERT: elena entered after 4 refused logins. Ask elena by another channel, and end the sessions
ALERT: bruno asks for orders that are not theirs. Look at what this session did today
4 alert(s)
```

O endereço tem 21 eventos. Estes são alguns deles:

```text
2026-06-11T02:11:04  login_refused     ana  203.0.113.50  address=POST /login  status=401
2026-06-11T02:16:39  login_refused     bruno  203.0.113.50  address=POST /login  status=401
2026-06-11T02:17:12  login_accepted    bruno  203.0.113.50
2026-06-11T02:18:30  request_refused   bruno  203.0.113.50  address=GET /orders/{order_id}  status=404  order=31
2026-06-11T02:19:31  request_refused   bruno  203.0.113.50  address=GET /orders/{order_id}  status=404  order=38
2026-06-11T02:20:15  request_refused   bruno  203.0.113.50  address=GET /staff/people  status=403
2026-06-11T02:24:40  second_factor_on  bruno  203.0.113.50
```

Você já tem o primeiro horário, o último e uma direção para olhar. O `follow.py` aceita qualquer campo: use `who bruno` ou `who elena` do mesmo jeito.

## Erros comuns

Encerrar as sessões e acreditar que acabou, quando o atacante sabe a senha. Escrever "nada mais foi acessado", quando a verdade é "o log não mostra". Seguir só os alertas, e não as horas em volta deles. Ligar para o número do perfil de uma conta que o atacante controla: use um número que você já tinha antes. Misturar horas de dois fusos em uma lista. Discutir de quem é a culpa enquanto a sessão ainda está aberta.

## Segurança

Não ataque de volta e não faça varredura no endereço do atacante: ele pode ser de outra vítima, e você não tem permissão. Trabalhe em cópias. Elas têm dados pessoais, então entregue a poucas pessoas e apague quando o caso terminar. Em um incidente real, peça ajuda cedo.

## Atividade guiada

1. Escreva a lista de horários, do primeiro evento estranho até as 9h20. Depois decida quais dos quatro alertas pertencem ao incidente e qual é um alarme falso. Qual é a sua evidência?
2. São 9h25. Escolha a contenção e a ordem dela. O que continua aberto se você só encerrar as sessões do Bruno? Olhe o último evento do endereço.
3. Dois fatos novos. O pedido 23 é da Vale Verde, e a Carla o aprovou às 9h14 por 5100. O backup das 23h do dia anterior diz 4100, e o Bruno não mudou o preço. Leia quais funções do seu `app/orders.py` e do seu `app/people.py` chamam `record`. Depois escreva três listas: provado, provável e o que o log não consegue dizer.
4. Escreva o relatório em uma página: resumo, horários, causa, o que ajudou, o que atrasou e ações com responsável e data. Leia como se você fosse o Bruno.
5. Confira o seu portal uma última vez, com todas as falhas do guia, e compare com a etapa 1.0:

```bash
python ../application-security-study-guide/practice/check.py M02 M03 M04 M05 M06 M07 M08
```

Compare com a [resposta](../answers/README.pt-BR.md#responder-a-um-incidente).

## Resumo

Coordenar, guardar, conter, descobrir, avisar, voltar. Anote cada horário e separe o que você sabe do que supõe. O relatório cita sistemas e decisões, nunca um culpado. Com isso o módulo termina, e o portal não tem nenhuma falha plantada aberta. Isso não é o mesmo que um portal seguro: é um portal em que muitos ataques deixam rastro, e em que alguém sabe o que fazer.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Receber o aviso de uma falha](../receiving-a-report/README.pt-BR.md)
