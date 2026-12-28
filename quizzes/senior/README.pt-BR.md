# Quiz Senior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Escreva suas respostas antes de abrir a página de respostas. Compare de forma exata: uma letra, verdadeiro ou falso, ou o texto.

## Questão 1

Você tem uma permissão por escrito para testar a loja de um cliente. Em um script da loja, você encontra uma chave do painel de controle de uma transportadora, que a permissão não cita. O que você faz?

- **A.** Entrar uma vez para confirmar que a chave funciona, e sair sem mexer em nada
- **B.** Escrever no relatório final, em duas semanas, junto com os outros achados
- **C.** Enviar você mesmo a chave à transportadora, porque o painel é dela
- **D.** Não usar a chave, anotar onde ela está e chamar o contato da permissão

## Questão 2

Um banco quer uma função para a equipe de suporte: "ver o aplicativo como o cliente vê", com um clique e sem a senha do cliente. Qual ameaça é nova e existe só por causa dessa função?

- **A.** Uma pessoa desconhecida adivinha a senha de um cliente e lê o saldo
- **B.** Um funcionário pede uma transferência, e o registro diz que foi o cliente
- **C.** Uma mensagem falsa em nome do banco pede a senha a um cliente
- **D.** Uma cópia antiga do banco de dados fica em um lugar que mais gente pode ler

## Questão 3

Uma diretora assinou a aceitação de um risco até dezembro: uma ferramenta interna de busca é lenta e fácil de derrubar, e só dez funcionários chegam até ela. Em março, a mesma ferramenta é aberta para todos os clientes. Verdadeiro ou falso: a aceitação continua valendo até dezembro.

- Verdadeiro
- Falso

## Questão 4

Um fórum reserva o nome `admin`. Na segunda chamada, a primeira letra é um "a" largo, outro caractere do Unicode que parece quase igual. Escreva exatamente a linha que este programa imprime.

```python
import unicodedata

RESERVED = {"admin"}


def register(name):
    if name.casefold() in RESERVED:
        return "refused"
    return unicodedata.normalize("NFKC", name).casefold()   # the name that is saved


print(register("Admin"), register("\uff41dmin"))
```

## Questão 5

Doze serviços conferem sozinhos um token assinado, válido por 8 horas. Uma pessoa foi desligada às 9:00 e ainda abriu documentos às 15:00. Os serviços não devem perguntar ao servidor de login em cada requisição. Qual mudança ajuda mais?

- **A.** Uma chave de assinatura maior, para a pessoa desligada não criar outro token
- **B.** Um campo com o último dia de trabalho, para cada serviço comparar a data
- **C.** Tokens de poucos minutos, e uma consulta à conta antes de cada novo
- **D.** Uma ordem ao navegador, no desligamento, para apagar o token que ele guarda

## Questão 6

Em um sistema de projetos, só os editores de um projeto mudam as tarefas dele. A função abaixo move uma tarefa para outro projeto. Qual verificação falta?

```python
def move_task(person, task, body):
    if person not in task.project.editors:
        raise Refused("You may not change this task")
    task.project = find_project(body["project"])
    task.title = body.get("title", task.title)
```

- **A.** Que a pessoa também é editora do projeto que recebe a tarefa
- **B.** Que a pessoa é autora da tarefa, e não só editora
- **C.** Que o projeto do corpo tem um número que ninguém consegue adivinhar
- **D.** Que o título da tarefa chega sem nenhum caractere de HTML

## Questão 7

Um serviço tem uma tabela com as suas regras. O framework aceita um endereço com ou sem a barra final. Um visitante com o papel `guest` tenta três endereços. Escreva exatamente a linha que este programa imprime.

```python
RULES = {"/reports": {"manager"}, "/help": {"guest", "manager"}}


def allowed(role, path):
    rule = RULES.get(path)
    return not rule or role in rule


print(*[path for path in ("/reports", "/reports/", "/salaries") if allowed("guest", path)])
```

## Questão 8

Um site de notícias permite o próprio script com um nonce na política. Para responder mais rápido, a equipe agora guarda o cabeçalho e o topo da página em um cache por uma hora. Os comentários abaixo continuam sendo escritos a cada visita, e um dia um escape é esquecido ali. O que mudou com o cache?

- **A.** Nada, porque o nonce continua aleatório e tão longo quanto antes
- **B.** Um comentário agora pode trazer o nonce certo, e o script dele roda para os outros
- **C.** O script do site para, porque um navegador aceita cada nonce só uma vez
- **D.** Nada, porque um script dentro de um comentário é recusado com ou sem nonce

## Questão 9

Uma empresa ligou a criptografia do disco do servidor de banco de dados. A máquina abre o disco sozinha quando inicia. Qual destes casos essa proteção impede?

- **A.** Um visitante muda uma consulta do site e lê a tabela de clientes
- **B.** Um funcionário com login no banco copia a tabela de clientes
- **C.** Alguém encontra a cópia diária que a aplicação envia para uma pasta aberta
- **D.** Alguém leva para casa um disco antigo do servidor que foi para o lixo

## Questão 10

Um serviço paga valores pequenos sozinho, e uma pessoa aprova os grandes. O Python também lê `NaN`, "não é um número", em um texto JSON. Escreva exatamente a linha que este programa imprime.

```python
import json


def decide(body):
    amount = json.loads(body)["amount"]
    if amount > 500:
        return "wait"
    return "pay"


print(decide('{"amount": 900}'), decide('{"amount": NaN}'))
```

## Questão 11

Um serviço aceita imagens de até 5 MB e cria uma versão menor. Chega um PNG de 200 KB, com 30000 por 30000 pixels de uma só cor. O processo usa toda a memória e cai. Qual conserto vai à causa?

- **A.** Baixar o limite do arquivo de 5 MB para 1 MB, e recusar com 413
- **B.** Conferir os primeiros bytes do arquivo, e aceitar só uma imagem de verdade
- **C.** Ler a largura e a altura, e recusar antes de abrir os pixels
- **D.** Reiniciar o processo assim que ele cair, para os outros esperarem pouco

## Questão 12

Hoje você fechou uma porta que ficou aberta por 75 dias. O serviço guarda os logs por 30 dias, e eles não mostram nenhum acesso estranho. Um cliente pergunta: "meus dados foram lidos?" Qual resposta é honesta e útil?

- **A.** Nos últimos 30 dias não vimos nenhum acesso. Dos 45 dias anteriores não temos log e não podemos dizer
- **B.** Não. Lemos cada linha dos nossos logs, e eles mostram que ninguém abriu os dados de nenhum cliente
- **C.** Sim. A porta ficou aberta por 75 dias, então consideramos que todos os dados de todos foram lidos
- **D.** Ainda estamos analisando o caso, e vamos escrever só quando tivermos uma resposta final

---

[Guia](../../docs/localized/README.pt-BR.md) · [Respostas](../../quizzes/senior/answers/README.pt-BR.md)
