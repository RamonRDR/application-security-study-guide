# Quiz Mid-level

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Escreva suas respostas antes de abrir a página de respostas. Compare de forma exata: uma letra, verdadeiro ou falso, ou o texto.

## Questão 1

Qualquer cliente de uma loja conseguia abrir a fatura de outro. Depois do conserto, o teste do ataque passa: a fatura de outra pessoa responde 404. No dia seguinte, ninguém consegue abrir nenhuma fatura. Qual teste faltava?

- **A.** O mesmo ataque de muitos outros clientes, contra muitas outras faturas
- **B.** O dono abre uma fatura, recebe 200 e encontra nela o total certo
- **C.** Um cliente pede uma fatura que não existe e recebe o mesmo 404
- **D.** Um visitante sem sessão pede uma fatura e é enviado para o login

## Questão 2

Um entregador marca um pacote como entregue em um aplicativo. O cliente diz que nada chegou, e o entregador diz que nunca apertou o botão. A tabela guarda só `delivered = 1`. Qual mudança responde a essa ameaça?

- **A.** Criptografar a coluna, para ninguém de fora da empresa conseguir ler
- **B.** Pedir aos entregadores um segundo fator no começo de cada dia de trabalho
- **C.** Esconder o botão quando o pacote não está na rota do entregador
- **D.** Guardar quem marcou, quando e de onde, em um registro que eles não podem editar

## Questão 3

Um formulário aceita o nome de um relatório, e esta expressão confere o nome antes de ele entrar em um cabeçalho e em um log. Quais dos três nomes ela aceita?

```python
import re

RULE = re.compile(r"^[a-z]{3,20}$")
for name in ("sales", "sales\n", "sales today"):
    print(RULE.match(name) is not None)
```

- **A.** O primeiro e o segundo, porque `$` permite uma quebra de linha no fim
- **B.** Só o primeiro, porque uma quebra de linha não é uma das letras da lista
- **C.** O primeiro e o terceiro, porque `match` olha só o começo do texto
- **D.** Os três, porque cada um tem pelo menos três letras em sequência

## Questão 4

Uma liga de futebol salva os nomes dos times a partir de um formulário, e um programa imprime um relatório toda noite. As duas partes estão abaixo. Onde está o problema?

```python
# The form, during the day
db.execute("INSERT INTO teams (name) VALUES (?)", (name,))

# The report, at night
for (name,) in db.execute("SELECT name FROM teams").fetchall():
    goals = db.execute(f"SELECT SUM(goals) FROM matches WHERE team = '{name}'").fetchone()[0]
    print(name, goals)
```

- **A.** Em nenhum lugar: o parâmetro do formulário já deixou o nome seguro
- **B.** No formulário: ele salva um nome sem recusar as aspas antes
- **C.** No relatório: o nome salvo ainda é um texto que um visitante escolheu
- **D.** Em nenhum lugar: o relatório roda à noite, e nenhum visitante o alcança

## Questão 5

Em um site, uma pessoa com a sessão aberta muda o email da conta em um só passo. Os códigos de senha esquecida vão para esse email. Alguém encontra uma sessão aberta em um computador compartilhado. Qual mudança mais limita o dano?

- **A.** Mostrar o email novo no perfil, para o dono perceber a mudança
- **B.** Enviar um código ao email novo, e só salvar depois que o código for digitado
- **C.** Pedir a senha de novo, e enviar um aviso para o email antigo
- **D.** Aceitar só um email com domínio válido que nenhuma outra conta usa

## Questão 6

Várias equipes compartilham uma tabela de notas, e uma busca deve mostrar só as notas da equipe. Alguém incluiu uma condição para as notas arquivadas. Escreva exatamente a linha que este programa imprime.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE notes (team TEXT, title TEXT, archived INTEGER)")
db.executemany("INSERT INTO notes VALUES (?, ?, ?)", [
    ("red", "plan A", 0), ("red", "party", 0), ("blue", "plan B", 0), ("blue", "salaries", 1)])

query = "SELECT title FROM notes WHERE team = ? AND title LIKE ? OR archived = 1 ORDER BY title"
print(", ".join(row[0] for row in db.execute(query, ("red", "%plan%"))))
```

## Questão 7

Uma página está aberta em `https://shop.example/cart`. Quantos destes cinco endereços têm a mesma origem da página? Escreva só o número.

```text
https://shop.example/help?page=2
https://shop.example:443/cart
https://SHOP.example/cart
http://shop.example/cart
https://pay.shop.example/cart
```

## Questão 8

Um serviço envia links de download com um HMAC, e cada link funciona por 7 dias. A equipe quer trocar a chave, como faz todo ano, sem quebrar os links já enviados. Ninguém de fora conhece a chave antiga. Qual plano está certo?

- **A.** A chave antiga assina por mais 7 dias, e no último dia a nova toma o lugar dela
- **B.** A chave nova assina a partir de hoje, e a antiga só confere links por mais 7 dias
- **C.** As duas chaves assinam em turnos por 7 dias, e depois o serviço esquece a antiga
- **D.** A chave nova assina e confere a partir de hoje, e as pessoas pedem os links de novo

## Questão 9

Uma loja guarda o SHA-256 de cada número de cartão de 16 dígitos. Em outras colunas, guarda os seis primeiros e os quatro últimos dígitos, para mostrar aos funcionários. Verdadeiro ou falso: quem copia essa tabela não consegue encontrar os números completos, porque ninguém consegue desfazer um hash.

- Verdadeiro
- Falso

## Questão 10

Um serviço abre só imagens de `photos.example`. Antes de abrir o endereço, ele faz a verificação abaixo. Escreva exatamente a linha que o programa imprime.

```python
from urllib.parse import urlsplit

address = "https://photos.example@127.0.0.1/private.png"
if address.startswith("https://photos.example"):
    print(urlsplit(address).hostname)
```

## Questão 11

Um sistema escolar cria o relatório anual de uma turma em 90 segundos, dentro da requisição. Ele tem 10 processos de trabalho, e cada pessoa pode fazer 60 requisições por minuto. Uma manhã, uma pessoa que dá aula aperta o botão muitas vezes e o site inteiro para. Qual mudança vai à causa?

- **A.** Dobrar o número de processos, para um relatório nunca ocupar o último
- **B.** Baixar o limite para 20 requisições por minuto para cada pessoa da escola
- **C.** Aumentar o tempo que o navegador espera, para ninguém apertar de novo
- **D.** Rodar no máximo dois relatórios juntos, fora da requisição, e um por pessoa

## Questão 12

Uma auditoria encontra uma falha na biblioteca que transforma imagens enviadas em miniaturas: uma imagem preparada executa código. Qualquer pessoa com conta envia imagens. A correção existe só em uma nova versão principal, e a mudança precisa de duas semanas. O que você faz?

- **A.** Desligar as miniaturas hoje, e preparar a atualização com data e responsável
- **B.** Deixar como está por duas semanas, porque um atacante precisaria de uma conta
- **C.** Instalar a nova versão hoje, e consertar o que quebrar quando reclamarem
- **D.** Marcar o achado como aceito, porque não há correção para a versão em uso

---

[Guia](../../docs/localized/README.pt-BR.md) · [Respostas](../../quizzes/mid/answers/README.pt-BR.md)
