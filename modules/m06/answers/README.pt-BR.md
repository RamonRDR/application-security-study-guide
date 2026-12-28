# M06: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Hash, assinatura ou cifra

1. Um exemplo:

- (a) Hash. Mudou por acidente? Se um atacante consegue mudar o backup e o hash juntos, não basta, e um HMAC é melhor.
- (b) HMAC. Veio de alguém que tem a nossa chave? Só há dois lados, e cada um confia a chave ao outro. Uma assinatura também serve.
- (c) Cifra. Quem pode ler? Os funcionários precisam do número de volta, então um hash não serve.
- (d) Assinatura. Quem fez? Com um HMAC, milhares de pessoas precisariam da chave, e qualquer uma poderia selar um programa falso.
- (e) Um hash rápido. O portal só compara, e ninguém consegue tentar 256 bits aleatórios.
- (f) Um hash lento com sal. O portal também só compara, mas uma pessoa escolheu o texto, então dá para adivinhar. A próxima aula faz isso.

2. Para calcular os seis dígitos, o portal precisa do próprio segredo, e um hash não o devolve. Com a chave no mesmo banco, nada muda: quem copia o arquivo copia os dois. A chave precisa morar fora, por exemplo em uma configuração da máquina ou em um serviço que guarda chaves. Assim, uma cópia do banco, ou do backup dele, não entrega os segredos.

3. Por exemplo: quem executa comandos na máquina do portal lê a chave e o banco, e uma falha que faça o portal mostrar o valor depois de aberto não precisa de chave. Uma boa resposta cita dois ataques que alcançam o programa em execução, e não só o arquivo. Também é certo dizer o custo: se a chave se perde, ninguém abre os segredos de novo. O Stockgate não cifra esta coluna, porque usa só a biblioteca padrão. Em um serviço real, vale a pena.

[Voltar para a aula](../choosing-the-right-tool/README.pt-BR.md)

## Atualizar senhas guardadas

1. Com os nossos números, o SHA-256 precisa de uns 3,4 segundos para a lista, e essa única passada serve para as 1000 pessoas, porque senhas iguais têm hashes iguais. Com scrypt e sal, são 10 milhões vezes 1000 vezes 0,159 segundo, uns 50 anos. Um atacante real tem muitas máquinas, então leia como comparação, não como promessa. As 1000 senhas comuns contra a Ana levam menos de 3 minutos. O hash lento protege uma senha razoável e não salva uma muito comum. A regra de [Senhas que as pessoas conseguem usar](../../m03/passwords-people-can-use/README.pt-BR.md) continua necessária.

2. Algumas pessoas já têm a forma nova, e o número do arquivo ainda é o antigo. No próximo início, `upgrade` começa de novo e envolve todos, então os primeiros recebem um scrypt de um scrypt. A senha certa deles é recusada, sem nenhum erro no log. Os outros funcionam. Em uma transação, a troca das senhas e o número são salvos juntos, ou nada é salvo.

3. Uma solução. Ela funciona porque cada hash guarda os próprios números, então os antigos continuam legíveis:

```python
def test_more_work_reaches_who_logs_in(portal, log_in, monkeypatch):
    monkeypatch.setattr(passwords, "COST", 5)
    log_in("ana")
    assert stored(portal, "ana").startswith("scrypt$5$")
    assert stored(portal, "bruno").startswith("scrypt$4$")
```

O arquivo de testes precisa de `from app import passwords` no início.

[Voltar para a aula](../upgrading-stored-passwords/README.pt-BR.md)

## Números que ninguém adivinha

1. (a) `secrets`: o código abre uma porta. (b) `random`, se o quiz não tem prêmio. Com um prêmio, alguém ganha ao saber a ordem. (c) `random`, e com uma semente fixa o teste se repete. (d) `secrets`: o nome do link é a única proteção. (e) `random`: ninguém ganha acesso ao adivinhar a espera. A pergunta é sempre o que alguém ganha ao saber o valor antes.

2. Uma hora tem 3,6 milhões de milissegundos, cerca de 22 bits. A nossa máquina tentou 3600 valores em cerca de 0.04 s, então esperávamos uns 40 s para todos. Executamos com um código do milissegundo mais antigo, e levou 37 s. Com o minuto conhecido, são 60 mil valores, cerca de 16 bits, e menos de um segundo. Um relógio mais fino só aumenta a lista, e uma lista continua sendo uma lista.

3. Uma solução:

```python
import secrets

LETTERS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"


def invitation_code() -> str:
    return "".join(secrets.choice(LETTERS) for _ in range(8))
```

São 31 caracteres, quase 5 bits cada, então oito têm cerca de 40 bits. É bom para uma pessoa que digita e pouco para um formulário que aceita qualquer número de tentativas. O formulário precisa de um limite, uma vida curta e um só uso, como na recuperação do M03. O banco pode guardar um hash lento dele, porque dá para tentar 40 bits em uma cópia roubada.

[Voltar para a aula](../numbers-nobody-can-guess/README.pt-BR.md)

## Conferir o outro lado

1. Uma solução. Com `cafile`, a função não carrega as autoridades da máquina:

```python
def only_ours(authority):
    return ssl.create_default_context(cafile=authority)


CLIENTS = (default, no_checks, no_name, one_more_authority, only_ours)
```

```text
partner   only_ours           has the key
impostor  only_ours           refused: unable to get local issuer certificate
neighbor  only_ours           refused: IP address mismatch, certificate is not valid for '127.0.0.1'.
```

Os três resultados são iguais aos do `one_more_authority`. A diferença não aparece nesta tabela: uma autoridade pública que comete um engano não consegue enganar este cliente. Ele é melhor para um programa que só fala com um servidor interno. É pior para um que também chama sites públicos, porque recusa todos.

2. Um exemplo de resposta:

- (a) Fale com o parceiro por um contato conhecido e peça a renovação. Se o relatório não pode esperar, envie por outro meio combinado. Não desligue a conferência: hoje também é um bom dia para um atacante.
- (b) Receba o arquivo da autoridade da equipe que cuida dela e carregue no contexto deste cliente.
- (c) Chame pelo nome que está no certificado, ou peça um certificado que tenha este endereço.
- (d) Ligue as conferências em um ambiente de teste, veja que erro aparece e corrija a causa. Ninguém teria notado um problema, porque o programa recebeu a ordem de não olhar. Trate as chaves que ele enviou como possivelmente conhecidas e troque-as.

Uma boa resposta nunca deixa uma conferência desligada "por enquanto" e diz quem precisa agir.

3. Para Python: `verify=False`, `CERT_NONE`, `check_hostname`, `_create_unverified_context`. Fora do código: `curl -k`, `curl --insecure`, `http.sslVerify` no Git e a variável `NODE_TLS_REJECT_UNAUTHORIZED` do Node.js. Uma boa lista também cobre os scripts e as configurações, e não só os arquivos `.py`.

[Voltar para a aula](../checking-the-other-side/README.pt-BR.md)

## Trocar uma chave em uso

1. Da segunda até a troca de terça, toda requisição do sistema de contabilidade é recusada. E apagar a chave das anotações não muda nada no portal. Um plano melhor: na segunda, o portal aceita a antiga e a nova. Na terça, ou em qualquer dia depois, o sistema de contabilidade troca, e a equipe confirma que ele lê os pedidos. Na sexta, se ninguém usou a chave antiga, o portal aceita só a nova, e a equipe testa se a antiga recebe 401.

2. O teste:

```python
def test_the_use_of_the_old_key_is_written_without_the_key(visitor, monkeypatch, caplog):
    old, new = "o" * 32, "n" * 32
    monkeypatch.setenv("STOCKGATE_FEED_KEYS", f"{old},{new}")
    visitor.get("/feed/orders", headers={"X-Feed-Key": new})
    assert "old key" not in caplog.text
    visitor.get("/feed/orders", headers={"X-Feed-Key": old})
    assert "old key" in caplog.text and old not in caplog.text
```

E uma solução, em `app/partners.py`:

```python
import logging

log = logging.getLogger("stockgate")


@router.get("/feed/orders")
def feed(db: Database, x_feed_key: Annotated[str, Header()] = "") -> list[dict[str, str | int]]:
    """The accounting system of the company reads every order here."""
    accepted = keys(FEED_KEYS)
    if not is_one_of(x_feed_key, accepted):
        raise HTTPException(401, "Wrong key")
    if len(accepted) > 1 and is_one_of(x_feed_key, accepted[:1]):
        log.warning("the feed was read with the old key")
    return [dict(row) for row in every_order(db)]
```

3. Nem sempre. Um relatório que roda uma vez por mês não rodou naquela semana. Pergunte ao parceiro que programas usam a chave e com que frequência, e espere o maior intervalo. Uma boa resposta junta o log com o conhecimento de quem usa a chave.

[Voltar para a aula](../changing-a-key-in-use/README.pt-BR.md)

## Um segredo no histórico

1. São dois:

- `practice-only-blue-otter`, a chave dos relatórios. Em `send.py`, de `9297f80` até `9b34a39` a remover. Em `notes.txt`, de `823dfe2` até hoje.
- `practice-only-green-heron`, a senha de um servidor. Em `try_server.py`, só na branch `try-new-server`, de `1ee8368` até hoje.

2. Ela mostra três commits:

```text
9b34a39 Remove the key from the code
1ee8368 Try the new server
9297f80 Send the report of the month
```

Ela também encontra linhas boas, como `os.environ["REPORT_KEY"]`, então uma pessoa precisa ler cada resultado. Ela perde o `notes.txt`, onde a palavra é `Key` e não `KEY`, e qualquer segredo com outro nome. Ferramentas feitas para isso conhecem a forma das chaves de muitos serviços. O módulo M08 usa ferramentas que leem código.

3. A primeira busca, no original, não mostra nada. Os outros dois ainda encontram o commit:

```text
1ee8368 Try the new server
1ee8368 Try the new server
 try_server.py | 1 +
 1 file changed, 1 insertion(+)
```

A cópia foi feita antes, e ninguém consegue apagá-la daqui. E o próprio original ainda abre o commit pelo número, até o Git limpar o que nenhuma branch usa. Apagar não é chamar de volta.

4. Um exemplo:

- Avisar o responsável pelo serviço, pelo canal da equipe para incidentes, sem o valor da chave.
- Criar uma chave nova e recusar a antiga agora. Alguns relatórios podem falhar até o parceiro trocar, e o parceiro precisa saber.
- Guardar os logs e procurar usos da chave antiga desde `9297f80` a partir de endereços que ninguém conhece.
- Procurar outros segredos em todas as branches e trocá-los também. A senha do servidor é um.
- Tirar a chave de `notes.txt` e deixar a decisão sobre o histórico para segunda-feira, com a equipe.

Uma boa resposta troca a chave antes de qualquer trabalho com o Git, preserva a evidência, procura mais de um segredo e não espera a segunda-feira para fazer as duas primeiras coisas.

[Voltar para a aula](../a-secret-in-the-history/README.pt-BR.md)

## Guardar menos dados pessoais

1. Um exemplo. Os prazos são propostas para discutir com o negócio:

| Dado | Para quê | Quem vê | Até quando |
|---|---|---|---|
| Telefone | Ligar sobre um pedido | A pessoa e todos os funcionários | Enquanto a pessoa representa a empresa |
| Comentários | Combinar um pedido | A empresa do pedido e os funcionários | Enquanto o pedido é mantido |
| Documentos | Provar a entrega e o pagamento | A empresa do pedido e os funcionários | O prazo que a lei ou o contrato pede |
| Segredo do segundo fator | Calcular os códigos | A pessoa, uma vez | Até ser desligado |

Mudanças possíveis: mostrar o telefone só aos funcionários que cuidam daquele fornecedor, avisar as pessoas para não escrever dados pessoais em um comentário, ou apagar um segredo que foi iniciado e nunca confirmado, em `new_second_factor`. Uma boa resposta tem uma finalidade para cada linha, um prazo que algum evento ou data encerra, e uma mudança com o motivo.

2. Uma solução. O código venceu, e a carta que o levou ainda está lá:

```python
def test_a_letter_stays_for_its_time(portal, visitor, log_in, moving):
    visitor.post("/forgot", data={"name": "ana"})
    moving.time += 29 * 24 * 60 * 60
    log_in("bruno")
    assert count_rows(portal) == [1, 0, 0, 1]
```

3. Um exemplo. Nesse dia, apague as sessões, a senha, o segredo do segundo fator, os códigos, as cartas e o telefone, para ninguém entrar como Ana e ninguém ligar para quem saiu. Mantenha os pedidos e os documentos deles, que são das empresas, e os comentários, que explicam o que foi combinado. Se o nome nos comentários não é necessário, ponha "ex-fornecedor" no lugar.

Se você apaga só a linha em `people`, as tabelas `sessions`, `reset_codes` e `mail` mantêm linhas que não apontam para ninguém. O SQLite não impede, porque o portal não liga a conferência de referências dele. Se quem saiu tinha o maior número, a próxima pessoa recebe o mesmo número e lê as cartas antigas. Uma boa resposta cita dados para apagar, dados para manter com um motivo, uma coisa que quebra e as cópias fora do banco.

[Voltar para a aula](../keeping-less-personal-data/README.pt-BR.md)
