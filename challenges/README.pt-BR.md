# Desafios

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Cada desafio começa em uma pasta nova, com um serviço que tem o problema. Execute os comandos na pasta do guia, com o ambiente do seu Stockgate ativo. Leia e experimente o serviço, mude os arquivos, execute o verificador e só então abra a solução. O verificador ataca a sua versão e também a usa normalmente. Os seus nomes e o seu texto podem ser diferentes. Passar no verificador não prova que o serviço é seguro.

## 1. O preço na requisição

**Junior** · **Dificuldade:** fundamental · 15 minutos

Uma loja pequena calcula orçamentos para os clientes. A página dela envia o código, a quantidade e o preço de cada produto, e alguém recebeu uma furadeira por um centavo. Inicie o serviço com `python -m app`, na pasta nova, e envie uma requisição para `http://127.0.0.1:8010/quotes`.

No fim:

- O total de `POST /quotes` usa o preço do catálogo, não importa o que a requisição diz. A página da loja ainda envia `price`, então uma requisição com esse campo precisa ser aceita.
- Cada linha tem de 1 a 100 unidades. Qualquer outra quantidade recebe 422.
- Um produto desconhecido ainda recebe 422, e uma requisição honesta ainda recebe o mesmo total.

```bash
python practice/exercise.py start m11/the-price-in-the-request ../the-price-in-the-request
```

**Arquivos que mudam:** `app/main.py`

```bash
python practice/exercise.py check m11/the-price-in-the-request ../the-price-in-the-request
```

**Aulas:** [Abusar de uma regra de negócio](../modules/m04/abusing-a-business-rule/README.pt-BR.md), [Validar na fronteira](../modules/m02/validating-at-the-border/README.pt-BR.md)

## 2. O login que sai do site

**Junior** · **Dificuldade:** fundamental · 20 minutos

A biblioteca Rowan envia um visitante sem sessão para `/login?next=/books/12`, e depois do login o leitor volta para aquele livro. Alguém mandou um email com um link para o login verdadeiro da biblioteca. O leitor digitou o cartão, e a página seguinte era uma cópia da biblioteca em outro site, que pedia o cartão de novo. Inicie o serviço com `python -m app`, na pasta nova, e abra `http://127.0.0.1:8010/loans`. O cartão do exercício é `4417`.

No fim:

- `next` nunca leva o navegador para outro site, em nenhuma forma que um navegador entenda. Ele chega em dois lugares: o formulário que envia `POST /login`, e `GET /login` quando o leitor já tem uma sessão.
- Um endereço de outro site é ignorado. O login funciona como sempre, e a resposta manda o leitor para exatamente `/loans`.
- Todo caminho da biblioteca ainda funciona e não muda, com a query e o fragmento. Um deles tem um endereço completo dentro da query: `/books/12?from=https://example.org/list`.
- As respostas mantêm o status 303, e um cartão desconhecido ainda recebe 401.

```bash
python practice/exercise.py start m11/the-login-that-leaves ../the-login-that-leaves
```

**Arquivos que mudam:** `app/main.py`

```bash
python practice/exercise.py check m11/the-login-that-leaves ../the-login-that-leaves
```

**Aulas:** [Validar na fronteira](../modules/m02/validating-at-the-border/README.pt-BR.md), [No que o navegador confia](../modules/m05/what-the-browser-trusts/README.pt-BR.md)

## 3. O diário que sabe as senhas

**Junior** · **Dificuldade:** fundamental · 25 minutos

Uma academia escreve uma linha para cada requisição em `data/requests.jsonl`, para entender os problemas do seu aplicativo. O arquivo vai para a empresa de suporte toda noite. Inicie o serviço com `python -m app`, na pasta nova, faça login como `nadia` com a senha `a towel and two weights` em `POST /login`, e leia o arquivo.

No fim:

- Nenhuma senha, token ou código de convite entra no arquivo, em nenhuma requisição: aceita, recusada ou com um formulário errado. Nenhum valor da query, dos cabeçalhos ou do corpo entra também.
- Cada requisição ainda tem exatamente uma linha de JSON, com estes campos: `method`; `route`, o endereço como o código o declara, como `/invitations/{code}`, ou nulo quando nenhum endereço combina; `status`; `person`, o nome do dono do token, ou nulo; `size`, os bytes do corpo.
- Um formulário com um campo errado recebe 422, e `problems` tem o lugar de cada um, como `body.password`. Nas outras linhas, `problems` é uma lista vazia.
- As respostas do serviço não mudam, e as recusas ainda são escritas.

```bash
python practice/exercise.py start m11/the-diary-that-knows-passwords ../the-diary-that-knows-passwords
```

**Arquivos que mudam:** `app/diary.py`

```bash
python practice/exercise.py check m11/the-diary-that-knows-passwords ../the-diary-that-knows-passwords
```

**Aulas:** [Eventos que merecem alerta](../modules/m08/events-worth-an-alert/README.pt-BR.md), [Guardar menos dados pessoais](../modules/m06/keeping-less-personal-data/README.pt-BR.md)

## 4. A planilha que calcula sozinha

**Junior** · **Dificuldade:** fundamental · 25 minutos

Uma associação tem um formulário público para voluntários, e o escritório abre a lista em uma planilha, a partir de `GET /volunteers.csv`. Uma manhã, uma célula com o nome de um voluntário mostrou o número 2. Inicie o serviço com `python -m app`, na pasta nova, envie `=1+1` como `name` em `POST /volunteers`, e leia o arquivo.

No fim:

- No arquivo, um texto que começa com `=`, `+`, `-`, `@`, uma tabulação, um retorno de carro ou uma quebra de linha tem um apóstrofo antes dele, e nada mais muda: `=1+1` vira `'=1+1`. Isso vale para `name`, `phone` e `note`.
- Um texto nunca começa outra célula ou outra linha, mesmo quando tem vírgulas, aspas ou quebras de linha. Quem lê o arquivo como CSV encontra o mesmo texto de novo.
- `hours` é um número, e uma correção como `-2` continua sendo um número.
- O formulário aceita todo texto que aceita hoje, como um telefone que começa com `+44`. `GET /volunteers` mostra o que a pessoa digitou, sem o apóstrofo.
- Os títulos das colunas e os cabeçalhos da resposta continuam iguais.

```bash
python practice/exercise.py start m11/the-sheet-that-calculates ../the-sheet-that-calculates
```

**Arquivos que mudam:** `app/sheet.py`

```bash
python practice/exercise.py check m11/the-sheet-that-calculates ../the-sheet-that-calculates
```

**Aulas:** [Dados que viram código](../modules/m02/data-that-becomes-code/README.pt-BR.md), [Scripts em um comentário](../modules/m05/scripts-in-a-comment/README.pt-BR.md)

## 5. Um cupom, dois pedidos

**Mid-level** · **Dificuldade:** intermediária · 30 minutos

Uma loja de chás deu o cupom `WELCOME` a um cliente, e dois pedidos o têm. Todos os testes da loja passam. O preço da entrega vem de outra empresa e leva dois segundos. Inicie o serviço com `python -m app`, na pasta nova, e envie dois `POST /orders` com esse cupom de dois terminais, com menos de dois segundos entre eles. O corpo tem `person`, `city` e `coupon`. Depois leia `GET /orders`.

No fim:

- Um cupom é usado por um só pedido, mesmo quando vários chegam no mesmo momento. Os outros recebem 409 e não são salvos.
- Quando a entrega não tem preço, o pedido recebe 503 e o cupom continua válido. A cidade `Nowhere` causa isso.
- Nenhum pedido espera enquanto outro pergunta o preço da entrega dele.
- Um cupom desconhecido ou usado ainda recebe 409, e os totais não mudam.
- `create_app` ainda recebe a pasta dos dados e a função que pergunta o preço, em `app/main.py`.

```bash
python practice/exercise.py start m11/one-coupon-two-orders ../one-coupon-two-orders
```

**Arquivos que mudam:** `app/main.py`

```bash
python practice/exercise.py check m11/one-coupon-two-orders ../one-coupon-two-orders
```

**Aulas:** [Abusar de uma regra de negócio](../modules/m04/abusing-a-business-rule/README.pt-BR.md), [Limitar tentativas de senha](../modules/m03/limiting-password-guesses/README.pt-BR.md)

## 6. Meio login

**Mid-level** · **Dificuldade:** intermediária · 35 minutos

Um banco de poupança tem um login em duas etapas. `POST /login` recebe `person` e `password` e responde com um `token` e com `next`, que é `code` ou `done`. `POST /login/code` recebe esse token no cabeçalho `Authorization: Bearer`, e o código do telefone. Uma cliente diz que o dinheiro foi visto por alguém que só sabia a senha. Inicie o serviço com `python -m app`, na pasta nova. Os códigos aparecem no terminal. As contas são `ines` com a senha `four boats at noon`, `rui` com `a kite over the hill`, e `otto` com `seven slow trains`, que não tem segunda etapa.

No fim:

- Depois só da senha, `/account`, `/movements` e `POST /email` respondem 401, e nada muda.
- A segunda etapa aceita só o código que foi enviado para este login. A página ainda envia `person` com o código.
- A segunda etapa responde com um token novo. O da primeira etapa nunca abre nada.
- Um código funciona uma vez, e depois de três códigos errados o login precisa começar de novo: cada tentativa seguinte recebe 401.
- Quem não tem segunda etapa ainda entra com a senha, e duas pessoas podem fazer login ao mesmo tempo.
- `create_app` ainda recebe a função que envia o código.

```bash
python practice/exercise.py start m11/half-a-login ../half-a-login
```

**Arquivos que mudam:** `app/main.py`

```bash
python practice/exercise.py check m11/half-a-login ../half-a-login
```

**Aulas:** [Um segundo fator](../modules/m03/a-second-factor/README.pt-BR.md), [Um só lugar para decidir](../modules/m04/one-place-to-decide/README.pt-BR.md)

## 7. Um endereço que qualquer um escreve

**Mid-level** · **Dificuldade:** intermediária · 30 minutos

Um abaixo-assinado aceita cinco assinaturas por hora de cada endereço. Em uma noite, recebeu quatro mil da mesma máquina. Em produção, o serviço fica atrás de duas máquinas da prefeitura, que acrescentam o endereço que viram no fim do cabeçalho `X-Forwarded-For`. Inicie o serviço com `python -m app`, na pasta nova, e peça `GET /address` com um cabeçalho seu.

A função `visitor`, em `app/address.py`, mantém o nome e os três parâmetros. No fim:

- Quando a conexão não vem de um dos `proxies`, o endereço dela é o do visitante, e o cabeçalho é ignorado.
- Quando vem de um deles, o visitante é o último endereço do cabeçalho que não está em `proxies`. O que vem antes dele é ignorado.
- O cabeçalho pode chegar em mais de uma linha. Todas elas são uma só lista, em ordem.
- Quando nesse lugar há um texto que não é um endereço, ou quando o cabeçalho falta ou só tem `proxies`, a resposta é o endereço da conexão.
- Endereços IPv6 funcionam, cada visitante atrás do mesmo proxy tem um limite separado, e `POST /signatures` ainda responde 201, ou 429 acima do limite, até passar uma hora.

```bash
python practice/exercise.py start m11/an-address-anyone-can-write ../an-address-anyone-can-write
```

**Arquivos que mudam:** `app/address.py`

```bash
python practice/exercise.py check m11/an-address-anyone-can-write ../an-address-anyone-can-write
```

**Aulas:** [Limitar tentativas de senha](../modules/m03/limiting-password-guesses/README.pt-BR.md), [Fronteiras de confiança](../modules/m01/trust-boundaries/README.pt-BR.md)

## 8. O boletim de outra pessoa

**Mid-level** · **Dificuldade:** intermediária · 35 minutos

O sistema antigo de uma escola de música leva dois segundos por página, então alguém acrescentou um cache em uma tarde. No dia seguinte, Pavel abriu o boletim do período e leu as notas de Lucia. Inicie o serviço com `python -m app`, na pasta nova. O terminal mostra um token para `lucia`, `pavel` e `teacher`, para enviar no cabeçalho `Authorization: Bearer`.

No fim:

- `GET /reports/1` sempre mostra o boletim do dono do token. Sem token responde 401, e o professor, que não tem boletim, recebe 404, não importa quem pediu antes.
- A resposta de um boletim tem `Cache-Control: no-store`.
- Um boletim é calculado uma vez para cada aluno e período, e de novo só depois que `POST /marks` escreve uma nota daquele aluno naquele período. A nota nova aparece na hora.
- `GET /calendar?month=2` mostra aquele mês. Cada mês é calculado uma vez para todos, e mantém o cabeçalho `public, max-age=60`.
- Só o professor escreve notas. `create_app` ainda recebe a função `calculating`, chamada uma vez para cada cálculo com `report` ou `calendar`, e a função que mostra os tokens.

```bash
python practice/exercise.py start m11/the-report-of-someone-else ../the-report-of-someone-else
```

**Arquivos que mudam:** `app/main.py`

```bash
python practice/exercise.py check m11/the-report-of-someone-else ../the-report-of-someone-else
```

**Aulas:** [O pedido de outra pessoa](../modules/m04/the-order-of-someone-else/README.pt-BR.md), [CORS sem brechas](../modules/m05/cors-without-holes/README.pt-BR.md)

## 9. Uma assinatura, dois sentidos

**Senior** · **Dificuldade:** avançada · 35 minutos

Um teatro envia presentes e convites como links assinados. A chave é secreta, o algoritmo é HMAC com SHA-256, e a comparação está correta. Mesmo assim, um presente de 50 foi aberto como um presente de 950, e ninguém sabia a chave. Inicie o serviço com `python -m app`, na pasta nova, e crie um presente para `Ada` com a mensagem `For seat 9` e o valor 50 em `POST /gifts`. Olhe para o link e pense no que exatamente foi assinado.

No fim:

- Uma assinatura vale só para os mesmos valores, cada um no seu campo. Uma letra que passa de um campo para o seguinte torna o link inválido, para qualquer caractere que os campos aceitam.
- A assinatura de um presente não abre um convite, nem o contrário. O endereço que os abre é `/gifts/open` ou `/invitations/open`, e um link alterado recebe 403.
- Todo texto que é aceito hoje ainda é aceito e aparece como foi digitado, inclusive aspas, quebras de linha, acentos e uma mensagem vazia.
- Os nomes das rotas, os campos e o parâmetro `signature` continuam iguais, e `create_app` ainda recebe a chave. Links enviados antes podem parar de funcionar.

```bash
python practice/exercise.py start m11/one-signature-two-meanings ../one-signature-two-meanings
```

**Arquivos que mudam:** `app/signing.py`

```bash
python practice/exercise.py check m11/one-signature-two-meanings ../one-signature-two-meanings
```

**Aulas:** [Hash, assinatura ou cifra](../modules/m06/choosing-the-right-tool/README.pt-BR.md), [Webhooks assinados](../modules/m07/signed-webhooks/README.pt-BR.md)

## 10. A exportação de ontem

**Senior** · **Dificuldade:** avançada · 40 minutos

Uma construtora exporta as tarefas de um projeto para um arquivo. A pessoa pede com `POST /projects/bridge/exports`, recebe um `id`, e o serviço prepara o arquivo alguns segundos depois. Então `GET /exports/{number}` mostra `status`, e `GET /exports/{number}/file` entrega o arquivo. Igor saiu do projeto na segunda-feira e baixou os custos na terça. Inicie o serviço com `python -m app`, na pasta nova. O terminal mostra os tokens de `helena`, `igor` e `sofia`. Helena muda a equipe com `PUT` e `DELETE` em `/projects/bridge/members/igor`.

Só um gerente vê os custos. No fim:

- Só a pessoa que pediu uma exportação vê o status e o arquivo dela. Para qualquer outra, a resposta é 404.
- Quem não está no projeto agora recebe 404 nos dois endereços. O arquivo com custos também responde 404, quando a pessoa não é gerente agora. Quem sobe de leitor para gerente ainda recebe o arquivo.
- O arquivo tem as colunas do papel no momento da preparação. Se a pessoa não está no projeto nesse momento, o status vira `refused`, não há arquivo, e as outras exportações continuam. Se essa pessoa volta depois, o status ainda é `refused`, e o arquivo responde 409.
- Antes da preparação, o status é `waiting` e o arquivo responde 409. Depois dela, o status é `ready`.
- `app.state.prepare` ainda prepara todas as exportações que esperam, e `create_app` ainda recebe a função que mostra os tokens.

```bash
python practice/exercise.py start m11/the-export-of-yesterday ../the-export-of-yesterday
```

**Arquivos que mudam:** `app/main.py`

```bash
python practice/exercise.py check m11/the-export-of-yesterday ../the-export-of-yesterday
```

**Aulas:** [Separar as empresas](../modules/m04/separating-companies/README.pt-BR.md), [Um só lugar para decidir](../modules/m04/one-place-to-decide/README.pt-BR.md)

## 11. Testes que não notam nada

**Senior** · **Dificuldade:** avançada · 40 minutos

Uma clínica de animais tem um serviço cujas regras estão certas hoje, e cinco testes sobre elas que passam. A equipe vai mudar o serviço na semana que vem e confia nesses testes. Aqui você conserta os testes, e não o serviço: mude só `tests/test_access.py`, e deixe a pasta `app` como está. Execute-os com `python -m pytest -q`, na pasta nova. A pessoa `vera` é veterinária, `remo` trabalha na recepção, `inga` é estagiária, e `carl` e `dora` são clientes com um animal cada.

As regras da clínica:

- Sem um login válido, todo endereço responde 401.
- Um cliente vê só os próprios animais, em `GET /animals` e em `GET /animals/{number}`. O animal de outra pessoa responde 404. Quem trabalha na clínica vê todos.
- Só um veterinário escreve em `POST /animals/{number}/treatments`, com o campo `text`. Outra pessoa que pode ver o animal recebe 403, e nada é salvo.

No fim, os seus testes passam com o serviço de hoje. O verificador então coloca seis erros no serviço, um de cada vez, e pelo menos um dos seus testes precisa falhar com cada um deles. São erros que as pessoas cometem de verdade nessas regras, e um deles fecha a porta para alguém que deveria entrar.

```bash
python practice/exercise.py start m11/tests-that-notice-nothing ../tests-that-notice-nothing
```

**Arquivos que mudam:** `tests/test_access.py`

```bash
python practice/exercise.py check m11/tests-that-notice-nothing ../tests-that-notice-nothing
```

**Aulas:** [Testar cada papel](../modules/m04/testing-every-role/README.pt-BR.md), [Seu primeiro teste de segurança](../modules/m00/your-first-security-test/README.pt-BR.md)

## 12. Muitas portas, uma chave

**Senior** · **Dificuldade:** avançada · 45 minutos

Alguém tenta uma senha comum contra muitos nomes, a partir de um endereço. Cada nome recebe só uma tentativa, então nenhum limite por nome vê isso. A equipe escreveu uma regra, e toda segunda-feira ela acusa o escritório, onde vinte e quatro pessoas dividem um endereço e algumas digitam mal. Agora ninguém lê os alertas. Na pasta nova, execute `python rule.py office.jsonl attack.jsonl`: o primeiro arquivo tem uma manhã honesta, e o segundo também tem um ataque.

Conserte `find(events)`, em `rule.py`. Cada evento tem `at`, `event` (`refused` ou `accepted`), `who` (nulo quando o nome não existe) e `from`. No fim:

- Uma recusa não conta quando o mesmo nome entra pelo mesmo endereço nos 10 minutos seguintes, com o décimo incluído.
- Um endereço tem um alerta quando pelo menos 6 nomes diferentes têm recusas que contam, dentro de qualquer período de 30 minutos, com os dois extremos incluídos. Todos os nomes que não existem contam juntos como um.
- Há um alerta para cada endereço, na ordem dos endereços, com `address`, `names` e `entered`. `names` tem os nomes que contam no período com mais nomes, em ordem, sem o nulo.
- `entered` tem, em ordem, quem entrou por esse endereço desde o começo daquele período e nunca tinha entrado por ele antes no log.
- As linhas podem estar fora de ordem. A manhã honesta não tem alerta, e o ataque tem um.

```bash
python practice/exercise.py start m11/many-doors-one-key ../many-doors-one-key
```

**Arquivos que mudam:** `rule.py`

```bash
python practice/exercise.py check m11/many-doors-one-key ../many-doors-one-key
```

**Aulas:** [Eventos que merecem alerta](../modules/m08/events-worth-an-alert/README.pt-BR.md), [Limitar tentativas de senha](../modules/m03/limiting-password-guesses/README.pt-BR.md)

---

[Guia](../docs/localized/README.pt-BR.md) · [Respostas](../challenges/answers/README.pt-BR.md)
