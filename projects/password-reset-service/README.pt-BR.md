# Serviço de recuperação de senha

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Construir uma recuperação de senha que resiste a adivinhação, reuso e descoberta de nomes.

**Nível:** Mid-level · **Tempo:** 6-8 horas · **Antes:** [Recuperação de senha segura](../../modules/m03/safe-password-reset/README.pt-BR.md), [Números que ninguém adivinha](../../modules/m06/numbers-nobody-can-guess/README.pt-BR.md)

## Contexto

Uma escola de música tem um login e nenhuma forma de recuperar uma senha. Hoje os alunos ligam para a secretaria, e a secretaria troca a senha por telefone, para qualquer um que saiba um nome. Você vai escrever a recuperação, do pedido até a senha nova.

O login, o hash das senhas e a caixa de saída estão prontos. As tabelas e o `app/reset.py` são seus. A página que lê o link é de outra equipe, então você escreve só a API.

Há uma diferença para o portal. A secretaria conta que alguns alunos pedem links em nome de outros, de brincadeira. O seu limite precisa proteger a caixa de entrada, e não pode deixar o dono sem um jeito de entrar.

## Requisitos

1. `POST /reset/request` com `{"name"}` responde sempre 202 com o mesmo corpo, para um nome que existe ou não, também acima do limite.
2. A rota chama `ask(db, name)`, que faz os mesmos comandos no banco para qualquer nome e não envia nada. Depois da resposta, `deliver(db, outbox, now)` faz o resto e usa `outbox.send_link(name, token)`.
3. Um token tem pelo menos o tamanho de `secrets.token_urlsafe(32)`. Nada na pasta dos dados tem o token, exceto a caixa de saída de prática.
4. Um link funciona por 30 minutos, e aos 30 minutos ele para. Ele muda a senha uma vez.
5. Uma pessoa tem no máximo 3 links que funcionam. Acima disso, nada é enviado. Um pedido novo nunca cancela um link que foi enviado, então, sempre que o limite barra uma mensagem, há na caixa de entrada um link que funciona. A senha antiga também continua funcionando até a troca.
6. `POST /reset/confirm` com `{"token"}` responde 200 e `{"seconds"}`, o tempo que resta, e não gasta o link.
7. `POST /reset/password` com `{"token", "password"}` responde 204. Ele encerra todas as sessões da pessoa, cancela os outros links da pessoa e chama `outbox.send_warning(name)`. Mais ninguém percebe. Uma senha com menos de 12 caracteres recebe 422 e não gasta o link.
8. Um token errado, velho ou usado recebe 400 nas duas rotas. Depois de 10 deles em 15 minutos, contados juntos, esse endereço recebe 429 com `Retry-After`, mesmo com um token bom. Recusas com 429 não contam. Outros endereços não percebem nada.
9. A hora vem de `request.app.state.clock()`, e o custo do hash de `request.app.state.cost`, porque o verificador muda os dois.

## Início

Execute os dois comandos na pasta do guia, com o ambiente do seu Stockgate ativo. O primeiro cria o projeto ao lado do guia. O segundo o verifica quantas vezes você quiser, e nunca o muda:

```bash
python practice/exercise.py start m09/password-reset-service ../password-reset-service
python practice/exercise.py check m09/password-reset-service ../password-reset-service
```

Na pasta nova, `python -m app` inicia o serviço em `http://127.0.0.1:8010`, e Ctrl+C o para. O que ele salva fica na pasta `data`. Pare o serviço e apague essa pasta para começar de novo.

As mensagens ficam em `data/outbox.jsonl`. As pessoas são `ines`, `tomas` e `rita`, e as senhas de prática delas estão em `app/database.py`. Se mudar as tabelas, apague `data`. Comece com um desenho da vida de um link: que eventos o criam, o encerram ou o deixam como está. Depois escreva as tabelas.

## O que o verificador vê

O verificador percorre o caminho todo, move o relógio, pede em nome de outros a cada cinco minutos por uma hora e compara os comandos de `ask` para dois nomes. Ele procura o token dentro dos arquivos.

Ele não mede o tempo real e não envia duas requisições no mesmo momento com um link. Explique para você, com o seu código aberto, por que a segunda falha. A [solução](solution/README.pt-BR.md) tem a nossa explicação.

## Rubrica

| Critério | Precisa melhorar | Bom | Muito bom |
|---|---|---|---|
| Descoberta de nomes | O corpo ou o status é diferente | Mesma resposta, e a busca pelo nome vem depois dela | Diz que diferenças de tempo ainda poderiam existir |
| Vida do link | Algum evento deixa um link antigo aberto | Tempo, uso e troca de senha o encerram | Um comando decide entre dois usos simultâneos |
| Limites | Um estranho consegue fechar a porta do dono | O dono sempre tem um link | Os números têm um motivo, e você sabe dizer qual |
| Segredos | O token está no banco ou em um log | Só o hash é salvo | Você sabe dizer por que um hash rápido basta aqui |

## Extensões

1. Alguém envia um milhão de pedidos com nomes inventados. O que enche, e o que você acrescenta?
2. A escola vai acrescentar um segundo fator. O que a recuperação faz com ele?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Comentários sem scripts](../comments-without-scripts/README.pt-BR.md) · [Próximo: Envio de documentos](../document-upload/README.pt-BR.md)
