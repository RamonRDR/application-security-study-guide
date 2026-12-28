# Revisão de um serviço herdado

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Revisar um serviço que você não escreveu, relatar as falhas por risco e corrigir as piores.

**Nível:** Senior · **Tempo:** 8-10 horas · **Antes:** [Ordenar por risco](../../modules/m01/ordering-by-risk/README.pt-BR.md), [Ferramentas que leem código](../../modules/m08/tools-that-read-code/README.pt-BR.md)

## Contexto

Três empresas pequenas dividem salas de reunião, e um serviço cuida das reservas, dos códigos das portas e das faturas. Quem o escreveu saiu na semana passada. Você recebe o código, uma página de notas chamada `HANDOVER.md` e uma pergunta da casa: "dá para continuar com ele, e o que corrigimos primeiro?"

O serviço tem onze arquivos e funciona. Tem mais de oito falhas, de riscos muito diferentes, e também algum código que parece errado e está certo. As notas são honestas, e nem todas são verdadeiras.

Você tem dois dias. Não basta para tudo, e a casa sabe disso. O resultado é uma revisão que uma pessoa sem código consegue ler, e a correção das piores falhas.

## Requisitos

1. Escreva `review.md`, em qualquer idioma, a partir do modelo. Cada achado tem uma prova, quem pode usá-lo e o que alcança, o risco com um motivo e uma decisão. O mais urgente vem primeiro.
2. Uma prova é uma requisição e a resposta dela, ou uma linha do código quando uma requisição não consegue mostrar. "O scanner diz" não é uma prova.
3. Diga o que parece errado e está certo, e por quê, para a próxima pessoa não "corrigir".
4. Diga o que fica aberto, com um motivo, uma pessoa que aceita e uma data, e o que você não olhou.
5. Corrija toda falha que deixa alguém agir como outra pessoa ou com mais poder, ou ler ou mudar o que é de outra pessoa ou empresa. A recusa de algo que existe e é de outra pessoa é um 404.
6. A tabela de rotas do `HANDOVER.md` está certa e continua valendo para todos depois da sua correção. Campos que a página não usa podem sair.
7. `create_app(folder)` continua iniciando sem nenhuma configuração no ambiente.

## Início

Execute os dois comandos na pasta do guia, com o ambiente do seu Stockgate ativo. O primeiro cria o projeto ao lado do guia. O segundo o verifica quantas vezes você quiser, e nunca o muda:

```bash
python practice/exercise.py start m09/inherited-service-review ../inherited-service-review
python practice/exercise.py check m09/inherited-service-review ../inherited-service-review
```

Na pasta nova, `python -m app` inicia o serviço em `http://127.0.0.1:8010`, e Ctrl+C o para. O que ele salva fica na pasta `data`. Pare o serviço e apague essa pasta para começar de novo.

As pessoas são `ines` (empresa Serra), `tomas` (empresa Vale) e `rita`, a gerente. As senhas de prática delas estão em `app/database.py`. Em outro terminal, com o mesmo ambiente, abra o Python e entre como Ines:

```python
import httpx2
web = httpx2.Client(base_url="http://127.0.0.1:8010")
token = web.post("/login", json={"name": "ines", "password": "lamp near window"}).json()["token"]
web.headers["Authorization"] = "Bearer " + token
print(web.get("/members/me").text)
```

Não corrija nada no primeiro dia. Leia as notas, desenhe quem pode fazer o quê e siga cada rota da requisição até o banco. Anote cada dúvida e teste-a. O Bandit, de [Ferramentas que leem código](../../modules/m08/tools-that-read-code/README.pt-BR.md), é bem-vindo: decida sobre cada aviso dele.

## O que o verificador vê

O verificador ataca só as falhas do requisito 5, e depois usa o serviço como as três pessoas. Os testes dele começam com `test_act`, `test_read` e `test_change`. Ele contaria o que você não achou, então termine a tabela da sua revisão antes de executá-lo e anote o que ele acrescenta.

Ele não lê `review.md`: só procura um `TODO` esquecido. As falhas menores, a ordem e os motivos são julgados com a rubrica, melhor por um colega do que por você. A [solução](solution/README.pt-BR.md) tem um exemplo completo.

## Rubrica

| Critério | Precisa melhorar | Bom | Muito bom |
|---|---|---|---|
| Achados | Menos de seis, ou sem prova | Oito ou mais, cada um com uma prova que outra pessoa consegue repetir | Também o que as notas dizem de errado e o que precisa ser perguntado fora do código |
| Ordem | Por tipo, ou tudo é alto | Por impacto e facilidade, com um motivo em cada linha | Os motivos convencem uma pessoa que discorda |
| Moderação | Relata ou reescreve código que está certo | Aponta o que parece errado e está certo | Deixa um motivo curto para o próximo leitor |
| Correção | Uma falha do requisito 5 fica, ou uma rota parou | Todas fechadas, e as rotas funcionam | Mudanças pequenas, uma causa em cada |
| Pendências | Esquecidas ou "depois" | Cada uma tem motivo, pessoa e data | Diz o que mudaria a decisão antes da data |

## Extensões

1. A casa pergunta: "alguma dessas falhas foi usada contra nós?" O que você consegue responder, e onde procura?
2. Você pode acrescentar uma só verificação automática a este serviço, para rodar a cada mudança. Qual?

---

[Guia](../../docs/localized/README.pt-BR.md) · [Solução](solution/README.pt-BR.md) · [Anterior: Receptor de webhook assinado](../signed-webhook-receiver/README.pt-BR.md) · [Próximo: Incidente, do alerta ao relatório](../incident-from-alert-to-report/README.pt-BR.md)
