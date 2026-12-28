# M03: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Limitar tentativas de senha

1. O limite desaparece. O código ainda conta, mas o 401 é um erro, então o portal joga fora a contagem junto com o resto da requisição. Cada tentativa encontra a tabela vazia:

```text
E       assert [401, 401, 401, 401, 401, 401] == [401, 401, 401, 401, 401, 429]
```

2. Uma solução. Com o código do colega ela falha com `assert 429 == 200`: o atacante fechou a porta da dona da conta.

```python
def test_an_attacker_does_not_lock_out_the_owner(portal, visitor):
    attacker = TestClient(portal, base_url="http://127.0.0.1", client=("127.0.0.2", 50000))
    for _ in range(6):
        attacker.post("/login", data={"name": "ana", "password": "wrong"})
    assert visitor.post("/login", data={"name": "ana", "password": "ana-practice"}).status_code == 200
```

3. Cinco a cada 15 minutos são cerca de 20 por hora, e 100 endereços fazem cerca de 2000. Uma senha contra 1000 nomes é uma tentativa por nome, então o limite não vê nada estranho. Uma boa resposta diz a medida e o custo. Por exemplo:

- Um segundo limite, mais alto, só por endereço, como 100 tentativas. Um escritório que usa um só endereço pode chegar a ele.
- Recusar senhas ruins conhecidas quando a pessoa escolhe uma, como na próxima aula. A lista precisa de atualização.
- Um alerta quando os logins recusados crescem no portal inteiro. Alguém precisa ler.

[Voltar para a aula](../limiting-password-guesses/README.pt-BR.md)

## Senhas que as pessoas conseguem usar

1. O programa mostra:

```text
Tr0ub4dor&3 | The password needs at least 15 characters. A sentence works well
a rainy day in may | None
Password12345678 | This password is one of the first that an attacker tries
abababababababab | This password is one of the first that an attacker tries
ana-stockgate-2026 | This password has only your name, the name of the portal and numbers
stockgate password | None
```

`None` quer dizer que não há nada errado. A primeira tem todo tipo de símbolo e é recusada, porque é curta. A terceira está na lista, sejam quais forem as maiúsculas. A quarta usa só dois caracteres diferentes.

2. `stockgate password`. Um atacante deste portal a testaria cedo, e a nossa lista minúscula não a tem. Um serviço de verdade usa uma lista grande de senhas vazadas e acrescenta combinações do próprio contexto, como o nome do produto. Nenhuma lista é completa, então o limite da última aula continua necessário.

3. Um exemplo: "Use no mínimo 15 caracteres. Uma frase funciona bem, e espaços são bem-vindos. Recusamos senhas comuns ou que já vazaram. Você pode usar um gerenciador de senhas. Só vamos pedir a troca se descobrirmos que ela foi exposta." Uma boa resposta tem:

- Um mínimo maior e um máximo bem maior. O limite de 16 impede frases e gerenciadores.
- Nenhum símbolo obrigatório, porque ele leva aos mesmos truques.
- Nenhum calendário, e um motivo claro que causa a troca.
- Colar permitido. Proibir castiga quem usa um gerenciador e não impede nenhum atacante.

[Voltar para a aula](../passwords-people-can-use/README.pt-BR.md)

## Identificadores de sessão

1. O primeiro: sim, o nome e o dia são fáceis de saber. O segundo: sim, o hash esconde um valor, mas qualquer um calcula o hash de `carla`. O terceiro: sim, com um laço. Um milhão é pouco para um programa e, com muitas sessões abertas, alguma tentativa acerta bem antes. O quarto: não. Não há jeito melhor do que testar todos os valores, e eles não acabam.

2. Uma solução:

```python
def test_a_new_login_ends_the_old_session(portal, log_in):
    ana = log_in("ana")
    old = ana.cookies["stockgate_session"]
    ana.post("/login", data={"name": "ana", "password": "ana-practice"})
    assert ana.cookies["stockgate_session"] != old
    assert with_cookie(portal, old).get("/profile").status_code == 401
```

3. A última linha falha, com `assert 200 == 401`. O identificador é novo, mas a sessão antiga continua aberta no servidor. Se alguém a tivesse copiado, um novo login da Ana não tiraria essa pessoa de lá.

[Voltar para a aula](../session-identifiers/README.pt-BR.md)

## Proteger o cookie de sessão

1. (a) `HttpOnly`. (b) `Secure`: a primeira requisição pode ir sem criptografia, mas vai sem o cookie. (c) `SameSite=Lax`, porque o formulário é um POST vindo de outro site. O M05 acrescenta uma segunda defesa. (d) Nenhum. Aqui quem ajuda é o hash da última aula. (e) Nenhum. O script está dentro do portal, então o navegador envia o cookie como sempre. A correção fica na página, no M05.

2. A senha está certa, e a página seguinte responde `Log in first`. O navegador recusou o cookie sem nenhuma mensagem na página, porque o nome começa com `__Host-` e falta o `Secure`. Vimos isso no Chromium 159: nenhum cookie, e 401. Com `STOCKGATE_HTTPS=1`, o mesmo navegador o aceita no endereço local.

3. Uma boa linha, com um valor inventado:

```text
Set-Cookie: __Host-session=EXAMPLE; Path=/; Secure; HttpOnly; SameSite=Strict
```

`__Host-` exige `Secure`, `Path=/` e nenhum `Domain`. `HttpOnly` fecha o cookie para scripts. `Strict` não envia o cookie nem quando a pessoa segue um link de outro site: o banco parece deslogado no início, e aqui esse custo é aceitável. Para o Stockgate, `Lax` é melhor, porque as pessoas abrem pedidos por links do e-mail.

[Voltar para a aula](../protecting-the-session-cookie/README.pt-BR.md)

## Encerrar uma sessão

1. São 24 requisições. As primeiras 23 funcionam, porque cada uma renova `seen`, e a última chega exatamente 8 horas depois do login:

```python
def test_a_busy_session_also_ends(log_in, moving):
    ana = log_in("ana")
    answers = []
    for _ in range(24):
        moving.time += 20 * 60
        answers.append(ana.get("/orders").status_code)
    assert answers == [200] * 23 + [401]
```

2. A Ana, nos dois lugares. O Bruno continua trabalhando, e o teste precisa dizer isso: uma função que apaga todas as sessões do portal passaria sem a última linha.

```python
def test_logout_everywhere_ends_only_the_sessions_of_the_person(log_in):
    computer, phone, bruno = log_in("ana"), log_in("ana"), log_in("bruno")
    computer.post("/logout/everywhere")
    assert phone.get("/orders").status_code == 401
    assert bruno.get("/orders").status_code == 200
```

3. Ela recebe 401. Uma requisição que termina em erro não salva nada, então o 404 joga fora o novo valor de `seen`, e na terceira vez já se passaram 30 minutos desde o login. Nós executamos: 404, 404, 401. O erro fica do lado seguro, porque uma sessão termina cedo e nenhuma vive mais. Ainda assim é bom saber, antes que alguém reclame que o portal "me desloga sem motivo".

[Voltar para a aula](../ending-a-session/README.pt-BR.md)

## Recuperação de senha segura

1. Uma solução. O terceiro teste compara as listas inteiras, então o limite também precisa tratar os dois nomes do mesmo jeito:

```python
def test_the_code_works_once(visitor, log_in):
    code = ask_for_a_code(visitor, log_in("ana"))
    assert change(visitor, code) == 200
    assert change(visitor, code) == 400


def test_a_weak_password_does_not_waste_the_code(visitor, log_in):
    code = ask_for_a_code(visitor, log_in("ana"))
    assert change(visitor, code, "short") == 422
    assert change(visitor, code) == 200


def test_every_name_receives_the_same_answers(visitor):
    for name in ("ana", "nobody"):
        assert [visitor.post("/forgot", data={"name": name}).status_code for _ in range(6)] == [200] * 5 + [429]
```

2. Um exemplo de revisão:

- A resposta diferente conta a qualquer um que e-mails têm conta. Essa lista serve para tentativas e para mensagens falsas.
- Seis dígitos são um milhão de valores. Sem limite de tentativas, um programa passa por todos eles nas 24 horas.
- As 24 horas também dão tempo a quem achar a mensagem depois.
- Quem lê o log pode trocar a senha de qualquer pessoa que acabou de pedir um código.
- Entrar direto passa por fora do segundo fator, se o serviço tiver um.
- Manter as sessões deixa o atacante lá dentro depois que a pessoa trocou a senha.

O projeto também não diz que o código vale só uma vez, nem que a pessoa é avisada. Uma boa resposta tem cinco problemas ou mais e, para cada um, uma ação de alguém, não só "é inseguro".

3. O tamanho do código faz o trabalho. Ninguém percorre 256 bits aleatórios em 15 minutos, nem em tempo nenhum, então um limite não acrescentaria nada contra tentativas. Um código de seis dígitos é mais fácil de digitar e paga por isso: precisa de poucas tentativas, vida curta e um código novo depois de alguns erros.

[Voltar para a aula](../safe-password-reset/README.pt-BR.md)

## Um segundo fator

1. (a) Não passa: falta o código. (b) Não passa: o passo já foi usado, e `last_step` o recusa. Se o atacante for mais rápido que a Ana, passa, e é o login dela que falha. (c) Passa. O código é novo e está certo, e o portal não vê quem o digitou primeiro. (d) Passa. O login já aconteceu. Os limites de tempo e "Log out everywhere" reduzem o dano. (e) Não passa do login. A recuperação troca a senha e não desliga o segundo fator, então o código ainda é necessário.

2. Nada: o portal não tem recuperação, e a Ana fica do lado de fora. Na prática, você apaga a pasta `data`. Um serviço de verdade precisa de um caminho antes de oferecer o segundo fator. Dois exemplos:

- Códigos de recuperação, mostrados uma vez quando o fator é ligado, aleatórios, guardados como hash, cada um usado uma vez. O atacante os procuraria em fotos e arquivos, ou os pediria em uma página falsa.
- Ajuda de alguém dos funcionários, que confirma a identidade por um canal conhecido e deixa um registro. O atacante ligaria fingindo ser a Ana com pressa.

Uma boa resposta tem dois caminhos que não dependem do celular perdido e não escolhe "desligar só com a senha", que torna o segundo fator inútil.

3. `test_the_data_of_another_stage_is_refused`. Não é uma falha. A etapa escreve um número no arquivo do banco e se recusa a iniciar com tabelas antigas, para ninguém esquecer de apagar a pasta `data`. Você fez isso à mão. Copie a ideia de `prepare`, em `stockgate/0.3/app/database.py`, ou apague o teste. Se você comparar as pastas, também vai ver duas falhas do M00 abertas na etapa e fechadas no seu portal: as etapas as corrigem no M04.

[Voltar para a aula](../a-second-factor/README.pt-BR.md)

## Erros comuns com JWT

1. Uma solução, que também está em `fixed.py`, com `ISSUER = "stockgate"` e `AUDIENCE = "prices"` acima dela. `python try_tokens.py fixed` a executa:

```python
def read_token(token, key, now):
    """Return the claims of a token that this service may trust."""
    try:
        head, body, signature = token.split(".")
        # The code chooses the algorithm. The token only has to agree.
        if json.loads(decode(head))["alg"] != "HS256":
            raise BadToken("another algorithm")
        if not hmac.compare_digest(sign(f"{head}.{body}", key).encode(), signature.encode()):
            raise BadToken("wrong signature")
        claims = json.loads(decode(body))
        if claims["iss"] != ISSUER or claims["aud"] != AUDIENCE:
            raise BadToken("not from the portal or not for this service")
        if claims["exp"] <= now:
            raise BadToken("expired")
    except (ValueError, KeyError, TypeError) as error:
        raise BadToken("not a complete token") from error
    return claims
```

```text
good                          accepted as ana
claims changed after signing  refused: wrong signature
algorithm none, no signature  refused: another algorithm
expired                       refused: expired
without exp                   refused: not a complete token
for another service           refused: not from the portal or not for this service
from another issuer           refused: not from the portal or not for this service
not a token                   refused: not a complete token
```

Os seus textos podem ser diferentes. Uma boa solução recusa `none` porque não é `HS256`, e não porque reconhece a palavra: `None` ou `HS1` também precisam falhar. Ela também exige `exp`, em vez de conferi-lo só quando ele está lá.

2. O servidor não tem o que apagar, então as quatro se perdem:

- O logout volta à falha do começo: o navegador esquece, e uma cópia funciona por até 8 horas.
- "Log out everywhere" e a troca de senha não alcançam os tokens já entregues.
- Os 30 minutos sem uso precisam que alguém lembre o último uso, ou de um token novo a cada requisição.

Uma lista de tokens cancelados resolveria, com uma consulta a cada requisição. Isso é uma sessão de novo, com mais peças. A consulta que o seu colega quer economizar acha uma linha pela chave.

3. (a) Sessão: um servidor, um banco e pessoas que fazem logout. (b) Um JWT pode ser bom aqui: cada serviço o confere sozinho. Dê a ele uma vida de poucos minutos e um `aud` para cada serviço, e mantenha a sessão entre o navegador e o portal. (c) Nenhum dos dois. É o código da aula de recuperação: aleatório, guardado como hash, com vencimento e uso único. Um JWT sozinho não sabe que já foi usado.

[Voltar para a aula](../mistakes-with-jwt/README.pt-BR.md)
