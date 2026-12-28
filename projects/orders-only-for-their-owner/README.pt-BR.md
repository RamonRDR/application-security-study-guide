# Pedidos só para o dono

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Fazer cada rota de um serviço de pedidos conferir quem é o dono do pedido.

**Nível:** Junior · **Tempo:** 4-5 horas · **Antes:** [O pedido de outra pessoa](../../modules/m04/the-order-of-someone-else/README.pt-BR.md)

## Contexto

Uma oficina de bicicletas tem uma API para os seus pedidos de conserto. Os clientes a usam no celular, para acompanhar um conserto, deixar uma nota, cancelar, marcar a retirada e baixar um arquivo com as suas linhas. Rita, a atendente, usa a mesma API e trabalha com os consertos de todos.

Cada rota foi escrita em um dia diferente, e cada uma lembra do dono do seu jeito, ou não lembra. Ines escreveu para a oficina: recebeu a mensagem "o seu conserto foi cancelado", e não cancelou nada.

O seu trabalho é responder a uma pergunta em um só lugar: quais consertos esta pessoa pode alcançar?

## Requisitos

1. Um cliente alcança só os próprios consertos, em todas as rotas. A atendente, com o papel `shop`, alcança todos.
2. Um conserto de outra pessoa responde exatamente como um que não existe: 404 e `{"detail": "No such repair"}`. Isso vale também quando o status dele não permitiria a ação.
3. Uma requisição recusada não muda nada.
4. Em `GET /repairs`, os filtros `status` e `customer` só tiram linhas. Para um cliente, `customer` com o nome de outra pessoa dá uma lista vazia.
5. `GET /repairs.csv` tem as linhas que a pessoa alcança, com as mesmas colunas de hoje.
6. `POST /repairs/{id}/cancel` continua aceitando o corpo `{"customer": "ines"}`, porque a página antiga o envia. O nome dentro dele não decide nada.
7. `POST /pickups` marca todos os consertos da lista ou nenhum.
8. As outras regras ficam: 401 sem um token conhecido, 409 quando o status não permite a ação, e 403 para um cliente em `POST /repairs/{id}/status`.

## Início

Execute os dois comandos na pasta do guia, com o ambiente do seu Stockgate ativo. O primeiro cria o projeto ao lado do guia. O segundo o verifica quantas vezes você quiser, e nunca o muda:

```bash
python practice/exercise.py start m09/orders-only-for-their-owner ../orders-only-for-their-owner
python practice/exercise.py check m09/orders-only-for-their-owner ../orders-only-for-their-owner
```

Na pasta nova, `python -m app` inicia o serviço em `http://127.0.0.1:8010`, e Ctrl+C o para. O que ele salva fica na pasta `data`. Pare o serviço e apague essa pasta para começar de novo.

O exercício começa depois do login, então os tokens são fixos e só para a prática: `practice-ines`, `practice-tomas` e `practice-rita`. O arquivo `app/people.py` está certo. Com o serviço rodando, abra o Python em outro terminal, com o mesmo ambiente, e peça como Ines um conserto de Tomas:

```python
import httpx2
ines = httpx2.Client(base_url="http://127.0.0.1:8010", headers={"Authorization": "Bearer practice-ines"})
print(ines.get("/repairs/2").text)
```

Antes de mudar qualquer coisa, escreva uma tabela com as sete rotas e, para cada uma, onde o dono é conferido: antes da mudança, depois dela, contra o quê, ou nunca.

## O que o verificador vê

O verificador pede, como Ines, o que é de Tomas, em todas as rotas, e olha os dados depois, porque uma recusa pode chegar tarde demais. Ele compara as recusas com as de um conserto que não existe. Depois Ines, Tomas e Rita fazem o trabalho normal.

Ele não vê se a regra está em um só lugar ou copiada sete vezes: as duas passam. A rubrica pergunta isso. Compare com a [solução](solution/README.pt-BR.md) no fim.

## Rubrica

| Critério | Precisa melhorar | Bom | Muito bom |
|---|---|---|---|
| Lugar da regra | Uma comparação em cada rota | Uma função que toda rota chama | Uma rota não consegue alcançar um conserto sem a regra |
| Momento | Alguma conferência vem depois da mudança | Toda conferência vem antes | A conferência e a mudança são um comando ou uma transação |
| Origem da identidade | Um nome da requisição decide algo | Só o token decide | Os campos que não decidem nada saíram ou estão explicados |
| Recusas | Contam que o conserto existe | São iguais às de um ausente | Também com o status errado e com a lista misturada |

## Extensões

1. A oficina abre uma segunda loja, e cada atendente só pode ver os consertos da própria loja. Onde o seu código muda?
2. Um colega vai escrever uma rota nova no mês que vem. Proponha um teste que falhe se essa rota esquecer o dono, sem conhecer a rota hoje.

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Busca sem injeção](../search-without-injection/README.pt-BR.md) · [Próximo: Comentários sem scripts](../comments-without-scripts/README.pt-BR.md)
