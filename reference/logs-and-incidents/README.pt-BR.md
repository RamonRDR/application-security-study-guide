# Logs e incidentes

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

O que anotar, quem avisar e o que fazer, em ordem, quando algo deu errado.

## Security Event Log

Registra o que aconteceu, quando, de onde e com quem, em uma linha de JSON para cada evento.

**Forma**

```json
{"at": "time in UTC", "event": "name of the event", "who": "person", "from": "address"}
```

**Exemplo**

```json
{"at": "2026-12-28T19:44:12+00:00", "event": "login_accepted", "who": "ana", "from": "127.0.0.1"}
```

**Cuidado:** Nunca escreva uma senha, um código, um token ou o texto de um formulário. As pessoas digitam a senha no campo do nome, então escreva um nome só quando ele existe.

**Aprenda:** [Eventos que merecem alerta](../../modules/m08/events-worth-an-alert/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

## Error Reference

Dá ao visitante uma frase curta e uma referência aleatória, enquanto os detalhes ficam no log com a mesma referência.

**Forma**

```text
visitor: Something went wrong. Reference: 8 random characters
log:     the same reference, the address and the whole error
```

**Exemplo**

```python
reference = secrets.token_hex(4)
record(request, "internal_error", reference=reference)
log.exception("error %s in %s %r", reference, request.method, request.url.path)
```

**Cuidado:** Trate em um só lugar todo erro inesperado. Escreva um texto do visitante com `%r`, ou em JSON, para uma quebra de linha não criar uma linha falsa no log.

**Aprenda:** [Erros que falam demais](../../modules/m02/errors-that-say-too-much/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html)

## Alert Rule

Transforma eventos em uma frase com que uma pessoa consegue agir: uma história de ataque, um número, um tempo e uma primeira ação.

**Forma**

```text
when N events of this kind happen in M minutes: who or where, and what to do first
```

**Exemplo**

```python
tries = sum(event in refused for event in group)
if group[-1]["event"] == "login_accepted" and tries >= 4:
    found.append(f"{name} entered after {tries} refused logins. Ask {name} by another channel, and end the sessions")
```

**Cuidado:** Um número baixo avisa sobre erros honestos todo dia, e as pessoas param de ler. Teste a regra com um ataque na sua própria máquina e com um dia normal.

**Aprenda:** [Eventos que merecem alerta](../../modules/m08/events-worth-an-alert/README.pt-BR.md) · [Documentação](https://top10.owasp.org/2025/A09_2025-Security_Logging_and_Alerting_Failures/)

## Data Retention

Apaga dados que não têm mais uso. O que o sistema não guarda, ninguém consegue copiar.

**Forma**

```sql
DELETE FROM table WHERE at <= :now - :time_to_keep
```

**Exemplo**

```python
LETTERS_LAST = 30 * 24 * 60 * 60
db.execute("DELETE FROM mail WHERE at <= ?", (now - LETTERS_LAST,))
```

**Cuidado:** Um prazo que nenhum código aplica não existe. Os logs e os backups também precisam de um, e uma lei pode pedir que você guarde alguns dados: decida com quem responde por isso.

**Aprenda:** [Guardar menos dados pessoais](../../modules/m06/keeping-less-personal-data/README.pt-BR.md) · [Documentação](https://csrc.nist.gov/pubs/sp/800/122/final)

## security.txt

Um arquivo em um endereço conhecido que diz a uma pessoa que achou uma falha onde avisar.

**Forma**

```text
https://portal.example/.well-known/security.txt

Contact: required, one or more
Expires: required, only one
Policy:  optional, the page with the rules
```

**Exemplo**

```text
Contact: mailto:security@nortefrio.example
Expires: 2027-06-30T00:00:00Z
Policy: https://nortefrio.example/security
```

**Cuidado:** O exemplo é inventado. Depois da data de `Expires`, as pessoas não devem confiar no arquivo, então ponha a renovação em um calendário. Um endereço que ninguém lê é pior que nenhum.

**Aprenda:** [Receber o aviso de uma falha](../../modules/m08/receiving-a-report/README.pt-BR.md) · [Documentação](https://datatracker.ietf.org/doc/html/rfc9116)

## Evidence Copy

Copia os logs e o banco antes de qualquer mudança, e anota o hash de cada cópia, para você mostrar depois que ela é a mesma.

**Forma**

```text
copy, calculate the hash, write the time and who copied, keep it where the system cannot write
```

**Exemplo**

```bash
python -c "import sqlite3; sqlite3.connect('data/stockgate.db').execute('VACUUM INTO ?', ('copy.db',))"
python -c "import hashlib, sys; [print(hashlib.sha256(open(n, 'rb').read()).hexdigest(), n) for n in sys.argv[1:]]" copy.db
```

**Cuidado:** `VACUUM INTO` faz uma cópia consistente, e as linhas apagadas não vão junto. Se elas importam, pare o portal e copie o próprio arquivo. A cópia tem dados pessoais: limite quem a lê.

**Aprenda:** [Responder a um incidente](../../modules/m08/responding-to-an-incident/README.pt-BR.md) · [Documentação](https://www.sqlite.org/lang_vacuum.html)

## Incident Containment

Escolhe a menor ação que para o dano agora, antes de terminar a busca pela causa.

**Forma**

```text
what happened | first action | what it costs
```

**Exemplo**

```text
the account of a person is in use | end the sessions, ask for a new password | the person enters again
the key of the feed is known      | take it out of STOCKGATE_FEED_KEYS, restart | the accounting system waits
nobody knows how they entered     | stop the portal | the suppliers do not see their orders
```

**Cuidado:** Copie as evidências antes, quando isso leva minutos. Anote a hora de cada ação, porque o relatório precisa dela e a memória falha.

**Aprenda:** [Responder a um incidente](../../modules/m08/responding-to-an-incident/README.pt-BR.md) · [Documentação](https://csrc.nist.gov/pubs/sp/800/61/r3/final)

## Blameless Incident Report

Conta o que aconteceu, por que o sistema permitiu e o que vai mudar, sem apontar uma pessoa culpada.

**Forma**

```text
summary, times, what was reached, cause, what helped, what delayed
actions: what, owner, date
```

**Exemplo**

```text
proven:   the login of Ana was accepted after 6 refusals
probable: someone guessed the password
unknown:  which orders were read, because the log does not record allowed reads
action:   ask for a second factor | owner: the team of the portal | 2027-01-15
```

**Cuidado:** O exemplo é inventado. Separe o que está provado do que é provável. "Alguém se descuidou" não é uma causa: pergunte o que deixou um erro chegar aos dados.

**Aprenda:** [Responder a um incidente](../../modules/m08/responding-to-an-incident/README.pt-BR.md) · [Documentação](https://sre.google/sre-book/postmortem-culture/)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Dependências e ferramentas](../dependencies-and-tools/README.pt-BR.md) · [Próxima: Listas de conferência para revisão](../review-checklists/README.pt-BR.md)
