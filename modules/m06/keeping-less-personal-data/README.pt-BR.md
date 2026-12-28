# Guardar menos dados pessoais

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Decidir que dados pessoais guardar, por quanto tempo e quem pode vê-los

## Pré-requisitos

[Um segredo no histórico](../a-secret-in-the-history/README.pt-BR.md). Volte para `my-stockgate`. **Não** apague a pasta `data`.

## Conceitos

A proteção mais forte para um dado é não tê-lo. Ninguém copia uma carta que foi apagada no mês passado. Toda defesa deste guia pode falhar um dia, e o que estava no banco naquele dia decide o tamanho do dano.

Dado pessoal é qualquer informação sobre uma pessoa que pode ser identificada. Para cada um, faça quatro perguntas: para que serve, quem precisa ver, até quando, e o que acontece depois. Parte das respostas para o portal:

| Dado | Para quê | Quem vê | Até quando |
|---|---|---|---|
| Nomes e endereços em `tries` | Frear tentativas | Ninguém, nas páginas | 15 minutos |
| Horários de uso em `sessions` | Saber quem está dentro | Ninguém, nas páginas | No máximo 8 horas |
| Cartas em `mail` | Avisar uma pessoa | Só essa pessoa | 30 dias, escolha nossa |

Hoje a última coluna é só um desejo. Uma sessão vencida não abre o portal, mas a linha dela fica e conta quando a Ana trabalhou. As cartas ficam para sempre e nem têm data. Um prazo que nenhum código aplica não existe.

As leis também pedem isso. A [LGPD](https://planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/L13709compilado.htm) do Brasil (artigos 6, 15 e 16) e o [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj) da União Europeia (artigo 5) pedem uma finalidade clara, só os dados de que ela precisa e um fim. Elas também têm casos em que o dado precisa ser mantido. Esta aula é sobre código e não é orientação jurídica: os prazos de um serviço real são decididos com quem responde por isso na empresa.

## Exemplos

A prova, em `tests/test_security.py`. O relógio `moving` é do M03, e `count_rows` conta as linhas de quatro tabelas:

```python
def count_rows(portal):
    with closing(connect(portal.state.folder)) as db:
        return [db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                for table in ("sessions", "tries", "reset_codes", "mail")]


def test_old_data_is_deleted_at_the_next_login(portal, visitor, log_in, moving):
    log_in("ana")
    visitor.post("/forgot", data={"name": "ana"})
    moving.time += 31 * 24 * 60 * 60
    log_in("bruno")
    assert count_rows(portal) == [1, 0, 0, 0]
```

Em `app/database.py`, uma carta agora tem data. Mude a tabela em `TABLES`, e `FORMAT` para 5:

```sql
CREATE TABLE mail (id INTEGER PRIMARY KEY, person INTEGER NOT NULL REFERENCES people, text TEXT NOT NULL,
                   at INTEGER NOT NULL);
```

Os seus dados já têm cartas, então `upgrade` aprende mais uma etapa. Acrescente `from app import clock` no início, e esta parte logo antes de `if version != FORMAT`:

```python
        if version == 4:
            # Nobody knows the date of the old letters, so their 30 days start now.
            connection.execute(f"ALTER TABLE mail ADD COLUMN at INTEGER NOT NULL DEFAULT {clock.now()}")
            version = 5
```

Crie `app/retention.py`:

```python
"""Data that has no use any more is deleted. What the portal does not keep, nobody can copy."""
import sqlite3

from app import clock, limits, sessions

LETTERS_LAST = 30 * 24 * 60 * 60


def delete_old(db: sqlite3.Connection) -> None:
    """Run at each login. A real service with many people would do it at a fixed hour."""
    now = clock.now()
    db.execute("DELETE FROM sessions WHERE seen <= ? OR started <= ?", (now - sessions.IDLE, now - sessions.LONGEST))
    db.execute("DELETE FROM tries WHERE at <= ?", (now - limits.WINDOW,))
    db.execute("DELETE FROM reset_codes WHERE expires <= ?", (now,))
    db.execute("DELETE FROM mail WHERE at <= ?", (now - LETTERS_LAST,))
```

Em `app/access.py`, acrescente `from app.retention import delete_old` e chame em `login`, logo antes de `response = go_to("/orders")`:

```python
    delete_old(db)
```

Os dois lugares que escrevem uma carta agora escrevem a data. O primeiro está em `forgot`, e o segundo em `reset`:

```python
        db.execute("INSERT INTO mail (person, text, at) VALUES (?, ?, ?)",
                   (person["id"], f"Your reset code is {code}", clock.now()))
```

```python
    db.execute("INSERT INTO mail (person, text, at) VALUES (?, ?, ?)",
               (person["id"], "Your password was changed", clock.now()))
```

O seu teste `test_an_old_password_is_protected_before_the_login` monta dados de uma etapa anterior, e ali as cartas não tinham data. Acrescente esta linha a ele, acima da de `PRAGMA user_version = 3`:

```python
        db.execute("ALTER TABLE mail DROP COLUMN at")
```

Execute os testes, inicie o portal com os seus dados antigos e verifique o módulo:

```bash
python -m pytest -q
python ../application-security-study-guide/practice/check.py M06
```

## Resultados esperados

Antes da correção, a sessão antiga, o código antigo e a carta ainda estão lá:

```text
E       assert [2, 0, 1, 1] == [1, 0, 0, 0]
```

Depois dela, só fica a sessão nova do Bruno, e o verificador aceita o módulo:

```text
2 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

A etapa 0.6, que vem depois do M07, tem a solução completa dos dois módulos.

## Erros comuns

"duplicate column name: at": a atualização rodou em dados que já têm a data, provavelmente no teste que você precisava mudar. "NOT NULL constraint failed: mail.at": um dos dois lugares não escreve a data. Mudar a primeira etapa de `upgrade` em vez de acrescentar outra: os seus dados já passaram por ela. Guardar tudo "porque pode ser útil um dia": isso não é uma finalidade, e um dia alguém copia.

## Segurança

Apagar é difícil de desfazer. Em um serviço real, conte primeiro o que o comando apagaria e olhe algumas linhas. E uma linha apagada ainda pode existir no espaço livre do arquivo, nos backups e nos logs, então cada um deles precisa do próprio prazo.

## Atividade guiada

1. Continue a tabela com mais quatro linhas: o telefone, os comentários, os documentos de um pedido e o segredo do segundo fator. Leia os templates para saber quem vê cada um. Marque pelo menos uma coisa que você mudaria.
2. O teste da aula também passaria com uma função que apaga todas as cartas. Escreva o teste que pega isso: depois de 29 dias, a carta ainda está lá.
3. A Ana sai da Serra Azul. Diga o que você apaga nesse dia, o que mantém e por quê, e o que quebra se você simplesmente apagar a linha da Ana em `people`.

Compare com a [resposta](../answers/README.pt-BR.md#guardar-menos-dados-pessoais).

## Resumo

Para cada dado pessoal, escreva para que serve, quem vê e até quando. Depois escreva o código que o apaga no prazo e um teste que move o relógio. Lembre-se das cópias. O dado que você não tem não vaza.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Um segredo no histórico](../a-secret-in-the-history/README.pt-BR.md)
