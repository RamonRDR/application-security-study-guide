# M07: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Receber arquivos

1. Uma solução. Ela precisa de `from app import documents` no início:

```python
def test_the_size_and_the_number_have_limits(log_in, monkeypatch):
    ana = log_in("ana")
    monkeypatch.setattr(documents, "LARGEST", len(PDF))
    monkeypatch.setattr(documents, "MOST", 2)
    assert send(ana, "large.pdf", PDF + b"!") == 413
    assert [send(ana, name) for name in ("a.pdf", "a.pdf", "b.pdf", "c.pdf")] == [200, 409, 200, 409]
```

2. Ele passa. O portal confere como o arquivo começa e não entende o resto. O servidor está a salvo, porque nunca abre o arquivo. Em perigo está quem o abre: a Carla. Algumas propostas: manter os leitores de PDF atualizados; analisar cada documento com um antivírus antes que outra pessoa possa lê-lo, sabendo que ele encontra principalmente o que já é conhecido; ou converter o documento em imagens em um serviço isolado e mostrar só elas. A [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) descreve essas camadas. Uma boa resposta diz que ele passa, aponta quem lê como vítima e dá o limite da própria proposta. O Stockgate não faz nada disso, e a equipe dele deve saber.

3. Um exemplo: não guardar o arquivo. O portal lê o CSV na hora, com um limite de tamanho e de linhas, valida cada linha como faz com um formulário (um pedido desta empresa, ainda aberto, com um preço possível) e salva só os preços. Se uma linha está errada, recusa todas e diz qual é. O texto nunca vira um documento que alguém abre. Uma boa resposta percebe que um CSV são dados para validar, e não algo para guardar e mostrar. Se um dia a equipe também exportar CSV, uma célula que começa com `=` pode ser executada como fórmula na planilha de quem lê.

[Voltar para a aula](../receiving-files/README.pt-BR.md)

## Caminhos que escapam

1. `../10/contract.pdf` termina em `documents/10/contract.pdf`, e esse texto começa com `documents/1`. Quem pode abrir o pedido 1 lê os documentos dos pedidos 10 a 19, e 100 a 199, de qualquer empresa. Com quatro pedidos ninguém percebe, e com o décimo a falha aparece. `is_relative_to` compara partes inteiras do caminho, então 1 e 10 são diferentes.

2. Primeiro a linha, depois o arquivo. Com o disco cheio, escrever o arquivo falha, a requisição termina em erro, e a linha nunca é salva. Talvez sobre uma parte de um arquivo, com um nome que ninguém usa. Na ordem contrária, pode sobrar um arquivo completo sem linha, que também é só espaço perdido. O que não pode existir é uma linha sem o arquivo dela, porque uma pessoa clicaria nela. Por isso o commit vem por último. Uma boa resposta procura o que a pessoa vê depois da falha. Um programa poderia procurar, uma vez por dia, arquivos sem linha.

3. Não. É de novo a pergunta do M04. O identificador é difícil de adivinhar e ainda pode sair em uma mensagem, em um log ou no histórico de um navegador. O nome aleatório protege o disco, e `mine.find` protege o pedido. Mantenha os dois.

[Voltar para a aula](../paths-that-escape/README.pt-BR.md)

## Arquivos compactados

1. Os nomes são `invoice.pdf` e `Invoice.pdf`. Uma pasta do Windows normalmente os trata como o mesmo nome, então o segundo toma o lugar do primeiro, e a pessoa vê outro preço. Quem revisou o primeiro arquivo aprovou algo que não está mais lá. Uma solução, no começo de `check_list`:

```python
    names = [entry.filename.lower() for entry in entries]
    if len(set(names)) != len(names):
        raise Refused("the same name twice")
```

```text
good.zip     2 file(s) read
twice.zip    refused: the same name twice
```

2. `shown_name` e `kind_of`, e depois `keep`, que dá o nome aleatório. Na verdade, chamar `save` para cada arquivo faz tudo isso e aplica o tamanho de um documento. `MOST` também conta: um compactado com 15 arquivos não entra em um pedido que já tem 10. Uma boa resposta usa as mesmas funções do envio comum. Um segundo caminho com regras próprias é um segundo lugar para esquecer uma.

3. Um exemplo. Opção A: o formulário aceita vários arquivos de uma vez, e cada um passa por `save`. O custo é uma mudança pequena na página, e o Bruno precisa extrair o ZIP dele. Opção B: o portal abre o ZIP, com os limites desta aula. O custo é mais código para testar e manter, para cada formato que alguém pedir depois. Recomendamos A, porque dá ao Bruno o que ele precisa, que é enviar muitos arquivos, e não abre uma porta nova. Uma boa resposta encontra a necessidade por trás do pedido e não promete que B é impossível.

[Voltar para a aula](../archives-and-their-contents/README.pt-BR.md)

## Endereços vindos de visitantes

1. Uma solução:

```python
def allowed(address):
    """Look at the number behind the name, and accept only the public internet."""
    parts = urlsplit(address)
    found = socket.getaddrinfo(parts.hostname, parts.port or 80)
    return all(ipaddress.ip_address(entry[4][0]).is_global for entry in found)
```

Agora só `carrier.example` passa. Este filtro olha o destino e não o texto, e isso é uma melhora real.

2. Acrescente `http://carrier.example:OUTSIDE/moved` e `http://changing.example:INSIDE/`:

```text
http://carrier.example:OUTSIDE/moved   INSIDE: only for this machine
http://changing.example:INSIDE/        INSIDE: only for this machine
```

O primeiro mostra uma conferência feita uma vez, para uma viagem que tem duas partes. O segundo mostra a conferência de uma coisa e o uso de outra: o filtro perguntou o número, e o cliente perguntou de novo. Isso tem um nome, DNS rebinding. A [folha da OWASP sobre SSRF](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) descreve os dois. Uma boa resposta não tenta escrever um terceiro filtro de nomes: diz que o cliente também precisa mudar.

3. O portal mostra o texto do arquivo, sem nenhum servidor. O `urllib.request` também abre `file://`, então esse campo lê os arquivos da máquina, inclusive o banco que as últimas aulas protegeram. A função foi escrita para abrir páginas da web, e ninguém disse isso no código. Uma boa resposta percebe que o esquema também é uma escolha do visitante.

[Voltar para a aula](../addresses-from-visitors/README.pt-BR.md)

## Um cliente externo seguro

1. Uma solução. Ela precisa de `import time`:

```python
def test_the_whole_call_has_one_limit_of_time(carrier, log_in, monkeypatch):
    def slow(self):
        self.send_response(200)
        self.end_headers()
        for _ in range(100):
            self.wfile.write(b".")
            time.sleep(0.05)

    monkeypatch.setattr(CarrierPage, "do_GET", slow)
    monkeypatch.setattr(outgoing, "SECONDS", 0.5)
    ana, start = log_in("ana"), time.monotonic()
    assert track(ana, f"http://127.0.0.1:{carrier.server_port}/").status_code == 400
    assert time.monotonic() - start < 3
```

A linha é `limit.start()`. Sem ela, cada byte chega a tempo, a chamada dura cinco segundos, e o teste falha. Um bom teste mede o tempo, e não só o status.

2. Que a transportadora controla todos os nomes abaixo do domínio dela, hoje e amanhã, e confia em todos que podem criar um. Muitas vezes é falso: um nome esquecido pode apontar para um serviço que outra pessoa agora aluga, e algumas empresas dão um nome a cada cliente. O portal também teria que comparar as partes do host, e não o fim do texto, porque `evilcarrier.example` termina em `carrier.example`. Uma boa resposta pergunta com que frequência o endereço muda de verdade. Duas linhas exatas em uma configuração são mais baratas que essa promessa.

3. Quem escreveu um número na configuração escolheu aquela máquina, e um número não muda de significado. Quem escreveu um nome confiou no dono dele, que pode apontá-lo para qualquer lugar depois. Então um nome precisa levar à internet pública todas as vezes. O custo: um serviço interno real precisaria do número dele aqui, ou de uma regra própria.

[Voltar para a aula](../a-safe-outgoing-client/README.pt-BR.md)

## Webhooks assinados

1. `test_a_refused_change_does_not_use_the_notice` falha. A primeira tentativa é recusada com 409, mas o identificador já está salvo. Quando a transportadora envia de novo, depois da aprovação, o portal responde "already received" e não muda nada. Na vida real, o pedido fica como aprovado para sempre, e os dois sistemas dizem que deu tudo certo.

2. Uma solução:

```python
def test_a_notice_of_the_future_is_not_accepted_twice(visitor, log_in, carrier_notice, moving):
    notice = carrier_notice({"order": 1, "status": "sent"}, moment=moving.time + 4 * 60)
    assert visitor.post("/webhooks/deliveries", **notice).json() == {"status": "received"}
    moving.time += 8 * 60
    log_in("bruno")
    assert visitor.post("/webhooks/deliveries", **notice).json() == {"status": "already received"}
```

O aviso foi feito "daqui a quatro minutos", então a hora dele vale até daqui a nove minutos. Com só cinco minutos de memória, o portal esquece o identificador no login do Bruno, e uma cópia passa pelas três perguntas. Aqui a regra dos estados a recusa com 409, e outro tipo de aviso, como "acrescente 10 caixas", seria feito duas vezes.

3. Um exemplo. O atacante consegue marcar como enviado ou entregue qualquer pedido já aprovado, de qualquer empresa. Não consegue aprovar, mudar um preço, ler um pedido nem fazer um voltar. Primeiro, a Nortefrio tira a chave da configuração e reinicia o portal: a partir dali, todo aviso recebe 401. É o caso do M06 em que ninguém espera. Depois combina uma chave nova por um contato conhecido e compara as entregas desde a invasão com os papéis do depósito. Uma boa resposta separa o que a assinatura prova do que é verdade e termina com uma lista de pedidos para conferir.

[Voltar para a aula](../signed-webhooks/README.pt-BR.md)

## Limites para o trabalho caro

1. Um login leva cerca de 0.15 s, então 60 deles precisam de uns 9 segundos em um só lugar. Alguns esperam mais de 5 segundos e recebem 503. A nossa execução:

```text
60 logins together: {401: 51, 503: 9}, in 8.3 s
ana waited 3.3 s for her orders
```

A Ana espera mais, e não menos: as threads ficam na fila do único lugar, e a página de pedidos também precisa de uma thread. Menos lugares protegem o processador, e uma espera mais curta protege as threads. Uma boa resposta prevê alguns 503 a partir dos números e explica a Ana.

2. Até 32, porque cada processo tem os seus próprios 4 lugares. Um exemplo de divisão:

- Lugares: no portal, que sabe que trabalho é caro. Com 8 processos, talvez 1 lugar em cada.
- Tamanho do corpo: nos dois. O proxy recusa antes que o portal gaste algo, e o portal continua protegido se alguém o alcança por outro caminho.
- Tentativas de senha: no portal, porque a contagem está no banco que todos os processos dividem, e só o portal conhece o nome. O proxy pode acrescentar um limite de requisições por endereço.

Uma boa resposta percebe que um limite na memória de um processo é multiplicado pelo número de processos. E nenhum limite daqui para uma inundação vinda de milhares de máquinas: isso precisa da ajuda do provedor da rede.

3. `test_a_slow_carrier_does_not_hold_the_database` falha. No portal real, qualquer visita do Bruno escreve a hora da sessão dele, então até abrir uma página espera a chamada da Ana. O Python espera 5 segundos por um banco travado, e depois o Bruno receberia um erro 500. Uma empresa lenta de fora para todos de dentro.

[Voltar para a aula](../limits-on-expensive-work/README.pt-BR.md)

## Falhar com segurança

1. No começo, tudo é permitido, também no dia ruim. Uma solução, que está em `fixed.py`:

```python
def signature_is_right(body, sent, key):
    if not key:
        return False
    return hmac.compare_digest(hmac.new(key, body, hashlib.sha256).hexdigest(), sent)


def is_blocked(name, read_blocked):
    """An error goes up, and the login ends without a session."""
    return name in read_blocked()


def may_approve(role, price, limits):
    """A role without a limit may approve nothing."""
    return role in limits and price <= limits[role]


def is_recent(sent_at, now):
    try:
        return abs(now - int(sent_at)) <= 300
    except ValueError:
        return False


def needs_second_factor(setting):
    if setting not in ("on", "off"):
        raise ValueError("the second factor must be on or off")
    return setting == "on"


def message_of_the_day(read_message):
    """This one protects nothing, so the page may live without it."""
    try:
        return read_message()
    except OSError:
        return ""
```

```text
                     good day bad day
signature_is_right   allowed  refused
is_blocked           allowed  stopped: the database does not answer
may_approve          allowed  refused
is_recent            allowed  refused
needs_second_factor  allowed  stopped: the second factor must be on or off
message_of_the_day   allowed  allowed
```

`stopped` também é seguro: o erro sobe, e ninguém entra. A que deve ficar é `message_of_the_day`, porque uma página sem saudação não prejudica ninguém. Uma boa resposta diz, para cada função, o que o visitante ganharia no dia ruim. Ela também tem um motivo para a que deixou.

2. A primeira mudança é pega por `test_a_check_that_fails_never_opens_the_door`: sem chave, o aviso recebe 200 e não 401. A segunda não é pega, e as páginas ainda respondem 500. `check_access` deixou a requisição passar, mas não deixou nenhuma pessoa em `request.state`, e cada função pede essa pessoa. Eram duas portas, e só uma estava aberta. É tanto sorte quanto projeto: uma página nova que esquecesse a pessoa se mostraria a qualquer um. Uma boa resposta não para em "os testes passam" e diz qual era a segunda porta.

3. Os testes da etapa passam no seu portal. As diferenças que restam devem ser pequenas: o número da versão, comentários, a ordem de funções e imports, e o que você fez do seu jeito. Olhe cada uma e decida se é uma escolha ou algo que você esqueceu.

[Voltar para a aula](../failing-safely/README.pt-BR.md)
