# O portal Stockgate

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar-se nas etapas do Stockgate e na lista de falhas plantadas

## Pré-requisitos

[Permissão e limites](../permission-and-limits/README.pt-BR.md) e os arquivos deste guia na sua máquina: `git clone https://github.com/RamonRDR/application-security-study-guide.git`. Nesta aula você só vai ler.

## Conceitos

A Nortefrio é uma empresa fictícia que compra de muitos fornecedores. O portal dela, o Stockgate, deixa cada fornecedor ver os pedidos dele, comentar, mudar um preço e enviar documentos. Os funcionários veem tudo. Você recebeu esse portal de uma equipe que não existe mais, e ele funciona. Ele também tem 22 falhas, plantadas de propósito.

| Pessoa | Empresa | Papel |
|---|---|---|
| `carla` | Nortefrio | `staff` |
| `ana` | Serra Azul | `supplier` |
| `bruno` | Vale Verde | `supplier` |

Ana e Bruno são concorrentes. A maioria dos ataques deste guia é um deles tentando ver ou mudar o que é do outro. Cada senha é o nome seguido de `-practice`.

A pasta `stockgate` tem quatro coisas para conhecer:

- **Etapas:** a `0.1` tem todas as falhas abertas. Os próximos módulos acrescentam etapas, até a 1.0, e cada uma é uma cópia completa com mais falhas corrigidas. Uma etapa é a solução do módulo dela e o começo do próximo.
- **Lista:** o [`flaws.json`](../../../stockgate/flaws.json) dá a cada falha um ID, o módulo que a ensina, a etapa que a corrige e a categoria dela no [OWASP Top 10 de 2025](https://owasp.org/Top10/2025/), uma lista pública de riscos comuns de aplicações web.
- **Marcas:** no código, um comentário `PLANTED FLAW:` com o ID mostra onde está cada falha.
- **Ataques:** o `attacks.py` tem um ataque pequeno para cada falha. Leia um só depois de tentar o seu.

## Exemplos

Esta é uma linha do `flaws.json`:

```json
{"id": "order-of-another-company", "module": "M04", "fixedIn": "0.4", "owasp": "A01:2025"}
```

E esta é a marca em `stockgate/0.1/app/orders.py`:

```python
def find_order(db: sqlite3.Connection, order_id: int, person: sqlite3.Row) -> sqlite3.Row:
    order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order is None:
        raise HTTPException(404, "No such order")
    # PLANTED FLAW: order-of-another-company (it never compares the order with the person)
    return order
```

## Resultados esperados

Juntas, elas dizem: qualquer pessoa com login consegue abrir qualquer pedido, porque a função nunca usa `person`. O módulo M04 ensina a falha, e a etapa 0.4 a corrige. A categoria A01 é Broken Access Control, controle de acesso quebrado. Na 0.4 a marca não existirá mais, e o mesmo ataque precisa falhar.

## Erros comuns

Ler as 22 marcas em um dia e corrigir todas: cada módulo explica uma causa, e a correção sem a causa não ajuda você em outro sistema. Acreditar que a lista está completa: ela tem as falhas que nós plantamos. Se você achar outra, o [SECURITY.md](../../../docs/localized/SECURITY.pt-BR.md) diz como nos avisar.

## Segurança

Nunca coloque o Stockgate em um servidor, nem "por cinco minutos". Todas as etapas recusam requisições que não vêm da sua própria máquina, e as falhas que poderiam alcançar o resto da máquina são limitadas: os templates rodam em um ambiente fechado, e um envio nunca sai da pasta dele. São proteções da prática, não um motivo para publicar.

## Atividade guiada

Use só o `stockgate/flaws.json` e a pasta `stockgate/0.1`.

1. Que módulo ensina mais falhas, e que etapa corrige mais?
2. Em que arquivo e função está `price-changed-after-the-approval`? Diga em uma frase o que a função não confere.
3. Uma marca não está em um arquivo `.py`. Qual é, e por que está ali?
4. Uma categoria de A01 a A10 não tem falha plantada. Qual? Procure o nome dela na lista do OWASP e pense em um motivo.

Compare com a [resposta](../answers/README.pt-BR.md#o-portal-stockgate).

## Resumo

O Stockgate funciona e tem 22 falhas conhecidas. A lista diz quais são, as marcas dizem onde estão, os ataques provam cada uma, e cada etapa tem menos. Três pessoas bastam para testar: uma funcionária e dois fornecedores concorrentes.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Permissão e limites](../permission-and-limits/README.pt-BR.md) · [Próxima: Preparar o ambiente](../preparing-the-environment/README.pt-BR.md)
