# Quiz Junior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Escreva suas respostas antes de abrir a página de respostas. Compare de forma exata: uma letra, verdadeiro ou falso, ou o texto.

## Questão 1

Uma clínica envia a cada paciente um link para o resultado de um exame. Qual frase descreve uma falha, algo que a equipe pode remover do sistema?

- **A.** Um vizinho de um paciente quer saber o resultado do exame
- **B.** Um resultado que vaza pode custar a um paciente um emprego ou uma amizade
- **C.** A página do link mostra o resultado sem perguntar quem a abriu
- **D.** Alguém provavelmente vai tentar os links de outros pacientes este ano

## Questão 2

A regra diz que uma pessoa desconhecida não pode ler um relatório. Ninguém escreveu a proteção ainda, e este teste já passa. O que ele prova?

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

app = FastAPI()


@app.get("/reports/{number}")
def read_report(number: int):
    return {"number": number, "total": 900}


def test_a_stranger_does_not_read_a_report():
    answer = TestClient(app).get("/report/7")
    assert answer.status_code != 200
```

- **A.** Nada sobre a regra, porque nenhuma função responde no endereço que ele pede
- **B.** Que o framework recusa visitantes sem login até alguém permitir a entrada
- **C.** Que a regra já vale, porque toda resposta diferente de 200 é uma recusa
- **D.** Que o relatório 7 não existe, então o teste precisa do número de um relatório real

## Questão 3

Uma academia tem um aplicativo para reservar aulas. Qual frase é um requisito de segurança que um teste pode provar que é falso?

- **A.** A função que cancela uma reserva chama `check_owner` antes de mudar os dados
- **B.** As reservas dos alunos são protegidas contra qualquer acesso não autorizado
- **C.** A página das reservas segue as melhores práticas de controle de acesso do mercado
- **D.** Um aluno que cancela a reserva de outra pessoa recebe 404, e a reserva continua lá

## Questão 4

Uma prefeitura mostra os eventos públicos. O visitante escreve o nome da cidade, e aqui alguém escreveu um nome estranho. Escreva exatamente a linha que este programa imprime.

```python
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE events (name TEXT, city TEXT, public INTEGER)")
db.executemany("INSERT INTO events VALUES (?, ?, ?)", [
    ("Book fair", "Lima", 1), ("Concert", "Lima", 1),
    ("Budget meeting", "Lima", 0), ("Audit", "Quito", 0)])

city = "Nowhere' OR 'a' = 'a"
count = "SELECT COUNT(*) FROM events WHERE public = 1 AND city = "
joined = db.execute(count + f"'{city}'").fetchone()[0]
apart = db.execute(count + "?", (city,)).fetchone()[0]
print(joined, apart)
```

## Questão 5

Um serviço de fotos executa outro programa com `subprocess.run(["resize", name])`, sem shell. O visitante escolhe `name`, e `resize` lê os argumentos com o código abaixo. O que acontece quando `name` é `--delete-originals`?

```python
parser = argparse.ArgumentParser(prog="resize")
parser.add_argument("photos", nargs="*")
parser.add_argument("--delete-originals", action="store_true")
options = parser.parse_args()
```

- **A.** O programa procura uma foto com esse nome, porque uma lista o mantém como dado
- **B.** O programa liga a opção, porque é ele que decide o que cada argumento significa
- **C.** O Python recusa a chamada, porque um texto que começa com hífen precisa de aspas
- **D.** O sistema inicia um segundo comando, porque os hífens terminam o nome do primeiro

## Questão 6

Um site escreve o papel da pessoa em um cookie, em base64, "para ninguém conseguir ler nem mudar". Escreva exatamente a linha que este programa imprime.

```python
import base64

cookie = base64.b64encode(b"user=mia&role=guest")

# Mia changes the cookie in the browser and sends it back.
changed = base64.b64encode(base64.b64decode(cookie).replace(b"guest", b"admin"))

# The server reads the cookie that arrived.
print(base64.b64decode(changed).decode().split("role=")[1])
```

## Questão 7

A loja em `https://shop.example` responde a um login com este cabeçalho. A empresa também tem `https://blog.shop.example`, um sistema antigo mantido por outra equipe. Quem recebe o cookie?

```http
Set-Cookie: session=EXAMPLE; Domain=shop.example; Path=/; Secure; HttpOnly
```

- **A.** Só a loja, porque `Domain` limita o cookie a exatamente este host
- **B.** Só a loja, porque `HttpOnly` mantém o cookie longe de outros sistemas
- **C.** A loja, e o blog só quando um link da loja leva até ele
- **D.** A loja e o blog, porque `Domain` também vale para os subdomínios

## Questão 8

Em uma biblioteca, cada leitor encerra só os próprios empréstimos. A função abaixo encerra um empréstimo, e `person` vem da sessão. Qual requisição mostra a verificação que falta?

```python
@app.post("/loans/{number}/end")
def end_loan(number: int, person: LoggedIn):
    if person.role != "member":
        raise HTTPException(403)
    loan = find_loan(number)
    if loan is None:
        raise HTTPException(404)
    loan.ended = True
```

- **A.** Um leitor envia o número de um empréstimo de outro leitor
- **B.** Um visitante sem sessão envia o número de qualquer empréstimo
- **C.** Um bibliotecário envia o número de um empréstimo de um leitor
- **D.** Um leitor envia o número de um empréstimo que não existe

## Questão 9

A API de um aplicativo de transporte responde com o registro inteiro do motorista, e o aplicativo no celular mostra só o nome e o carro. Verdadeiro ou falso: um passageiro não consegue ler o endereço da casa do motorista, porque nenhuma tela o mostra.

- Verdadeiro
- Falso

## Questão 10

Um restaurante escapa o nome de um prato quando o formulário chega, e a página escapa de novo. Escreva exatamente a linha que este programa imprime.

```python
from html import escape

saved = escape("Fish & chips")       # when the form arrives
print(f"<h1>{escape(saved)}</h1>")   # when the page is written
```

## Questão 11

Um serviço entrega arquivos de uma pasta pública. Para manter os visitantes dentro dela, um colega remove `../` do nome. O que este programa imprime?

```python
name = "....//....//config.yaml"
print(name.replace("../", ""))
```

- **A.** `config.yaml`
- **B.** `../../config.yaml`
- **C.** `....//....//config.yaml`
- **D.** `..//..//config.yaml`

## Questão 12

Um colega quer incluir um pacote pequeno que uma pessoa desconhecida publicou na semana passada. A ferramenta de auditoria responde "no known vulnerabilities found". O que essa resposta diz?

- **A.** Que a ferramenta leu o código do pacote e não achou nenhuma linha perigosa
- **B.** Que o arquivo é o mesmo que o autor publicou, sem nenhuma mudança
- **C.** Que ninguém registrou uma falha desta versão na lista que a ferramenta lê
- **D.** Que o índice público conferiu o autor antes de aceitar o pacote

---

[Guia](../../docs/localized/README.pt-BR.md) · [Respostas](../../quizzes/junior/answers/README.pt-BR.md)
