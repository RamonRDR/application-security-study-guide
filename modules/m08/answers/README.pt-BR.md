# M08: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Ferramentas que leem código

1. Os quatro são alarmes falsos, e cada um tem o seu motivo:

| Função | Texto juntado | Quem escreve |
|---|---|---|
| `find` | `self.rule` | Uma de duas frases fixas, escolhida pelo papel |
| `search` | `self.rule` e `SORTS[sort]` | O visitante escolhe uma chave, e o SQL da chave está no código |
| `_change` | `new`, `self.rule`, `condition` | As duas funções que a chamam, com textos fixos |
| `record_delivery` | `marks` | Só pontos de interrogação, tantos quantos os estados |

Os valores do visitante vão sempre como parâmetros. A etapa 1.0 tem os mesmos quatro comentários e este motivo na docstring. Depois deles, o Bandit não acha nada em `app`.

2. Só a segunda linha. A regra B105 procura nomes como `password`, `secret` e `token`, e `FEED_KEY` não é um deles:

```text
>> Issue: [B105:hardcoded_password_string] Possible hardcoded password: 'practice-feed-key'
   Severity: Low   Confidence: Medium
   Location: ./try_names.py:2:13
```

O valor é o mesmo, e o perigo também. A ferramenta leu o nome.

3. O Bandit não acusa nada, e a injeção de SQL do M02 está de volta. O comentário dizia "uma pessoa conferiu esta linha", mas a linha mudou depois disso. Trate uma mudança em uma linha com `nosec` como uma linha nova e revise desde o começo. O que protege você de verdade é o teste do M02, que ataca a busca e falha com essa mudança. Uma boa resposta vê a injeção, diz que a decisão antiga não cobre o código novo e cita uma proteção que executa o código. Apague a cópia.

[Voltar para a aula](../tools-that-read-code/README.pt-BR.md)

## Pacotes de que você depende

1. Um exemplo:

| Falha | Do que precisa | Alcance no portal |
|---|---|---|
| CVE-2026-53539, um formulário cheio de `;` leva segundos | Qualquer formulário enviado por um visitante | Sim, e sem login: `/login` é um formulário. O nosso limite de 5 MB não ajuda, porque 1 MB basta |
| CVE-2026-53538, `;` separa campos | Outro sistema na frente que confere o formulário de um jeito diferente | Hoje não: não há nada na frente do portal |
| CVE-2026-53540, um tamanho negativo | Código que chama `parse_form` diretamente | Não: o portal não chama, e a descrição diz que o Starlette e o FastAPI também não |
| [CVE-2025-27516](https://github.com/advisories/GHSA-cpwx-vrp4-4pq7), um template sai da sandbox | Um visitante que escreve o template | Não: desde o M02 a saudação é um texto, e os templates são arquivos nossos. No protótipo, a resposta seria sim |

O resultado mais perigoso, executar código, é o da última linha, e mesmo assim ela não é a primeira a corrigir. O alcance decidiu.

2. Primeiro o `python-multipart`, hoje: uma atualização para 0.0.31 ou mais nova fecha as três, e uma delas derruba o portal sem login. Depois o `jinja2` para 3.1.6, nesta semana: agora ele não tem alcance, mas a atualização é pequena, e alguém pode voltar a usar uma sandbox. Antes de cada uma, leia a lista de mudanças. Mude um pacote, calcule os hashes de novo, execute os testes e o verificador e audite outra vez. Uma boa resposta usa primeiro o alcance, separa as duas atualizações e tem um teste depois de cada uma.

3. O pip recusa (encurtado):

```text
ERROR: THESE PACKAGES DO NOT MATCH THE HASHES FROM THE REQUIREMENTS FILE.
        Expected sha256 63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c87
             Got        63cf8bbe7522de3bf65932fda1d9c2772064ffb3dae62d55932da54b31cb6c86
```

Ele responde só à primeira pergunta: este não é o arquivo que testamos. Aqui você mudou a lista, e em um caso real alguém poderia ter mudado o arquivo. Ele não diz nada sobre falhas. Apague `changed.txt` e guarde `old-versions.txt` para a próxima aula.

[Voltar para a aula](../packages-you-depend-on/README.pt-BR.md)

## Uma lista de componentes

1. As respostas do programa, com as versões deste guia:

```text
sbom-1.0.json: starlette 1.11.2, OLDER than 1.11.10
sbom-1.0.json: typing_extensions 4.16.0, not older than 4.9
sbom-1.0.json: h11 0.16.0, not older than 0.16.0
```

Como textos, as duas primeiras dariam errado: "1.11.2" vem depois de "1.11.10", porque 2 vem depois de 1, e "4.16.0" vem antes de "4.9". O primeiro erro é o perigoso, porque diz que você está seguro. Na terceira, "antes da 0.16.0" não inclui a 0.16.0.

2. Ele responde `sqlite is not in the list`. Isso quer dizer "não sei", e não "você não tem": o SQLite veio com o Python, e não do `runtime.txt`. Pergunte ao Python na máquina em que o portal roda. Na nossa era a 3.45.1:

```bash
python -c "import sqlite3; print(sqlite3.sqlite_version)"
```

3. Um exemplo: "O portal em uso hoje não tem essa falha. Uma versão antiga tem o pacote com a falha, e estamos conferindo se alguém ainda a usa. A falha só importa onde visitantes podem escrever templates de página, e o portal não permite isso desde a etapa 0.2. Confirmo na segunda-feira, às 10h." Uma boa resposta começa pela conclusão, separa as versões, diz o que ainda não se sabe e tem um horário para a próxima notícia.

[Voltar para a aula](../a-list-of-components/README.pt-BR.md)

## Verificações de segurança no pipeline

1. Um exemplo:

- (a) Barra. Depende da mudança, e uma página sem regra é sempre um problema real.
- (b) Barra. Quem fez a mudança consegue tirar a chave antes que outros a copiem, e também precisa trocar a chave. Se der muitos alarmes falsos, ajuste a regra antes.
- (c) Fica fora. Um número não diz o que fazer, e as pessoas aprendem a melhorar o número.
- (d) Barra. Um arquivo diferente nunca é um detalhe.
- (e) Informa, uma vez por noite, só contra a sua própria cópia de teste. É lento demais para cada mudança. Quem está de plantão na semana lê de manhã.
- (f) Informa, ou é desligada com um motivo escrito. Se ela barra, as pessoas escrevem `nosec` sem ler, também no décimo aviso, que estava certo.

2. Hoje, leia os achados e decida cada um, como em [Pacotes de que você depende](../packages-you-depend-on/README.pt-BR.md): atualize o que tem alcance e, para o que espera, use `--ignore-vuln` com o ID e escreva ao lado o motivo, o responsável e uma data para olhar de novo. Agora o job está verde, e o próximo vermelho significa algo novo. Depois de hoje, uma pessoa por semana recebe o resultado, com um prazo de, por exemplo, dois dias úteis.

Torná-lo obrigatório barraria mudanças que não têm nada a ver com o pacote, e alguém o desligaria no primeiro dia urgente. Apagá-lo esconde o problema. Uma boa resposta primeiro esvazia a lista, entrega o resultado a uma pessoa e mantém a exceção com uma data.

[Voltar para a aula](../security-checks-in-the-pipeline/README.pt-BR.md)

## Eventos que merecem alerta

1. Um exemplo:

| Caso | Decisão | Primeira ação |
|---|---|---|
| (a) | Evento | |
| (b) | Evento, e uma carta para a Ana seria bom | |
| (c) | Nenhum registro: acontece o dia todo em toda máquina | |
| (d) | Evento e alerta | Perguntar à transportadora se a chave dela mudou |
| (e) | Evento, para responder "quem aprovou isto?" | |
| (f) | Evento e alerta | Ligar para o Bruno e encerrar as sessões |

2. Cinco eventos `login_refused`, um `login_blocked` e `0 alert(s)`. Ninguém entrou, e o limite do M03 fez o trabalho dele, então ninguém precisa acordar. Duas opiniões são defensáveis: isto está certo, ou um login bloqueado deveria avisar o Bruno por uma carta. O que não é uma boa resposta é um alerta para cada login bloqueado: as pessoas esquecem a senha toda segunda-feira.

3. Por exemplo: "um endereço foi recusado para 5 ou mais pessoas diferentes em um dia". O atacante dos 11 minutos aparece depois de cerca de uma hora. Ela também acusa um escritório em que muitos funcionários dividem um endereço, no dia depois de um feriado. Um total por dia para um nome também funciona, e acusa a pessoa que esqueceu a senha. Uma boa resposta muda a janela ou a chave da contagem, cita um alarme falso e diz o que o leitor confere para separar um do outro, por exemplo se um login daquele endereço já foi aceito antes.

[Voltar para a aula](../events-worth-an-alert/README.pt-BR.md)

## Receber o aviso de uma falha

1. Na etapa 0.3, a Ana vê "Vale Verde: Wooden pallets, 48000 cents, approved". O aviso está certo. É a falha `order-of-another-company`, corrigida na 0.4. Em `my-stockgate`, a resposta é 404, e o log tem um evento `request_refused` com o pedido 3.

2. Um exemplo da primeira resposta: "Olá, Elisa. Agradecemos por escrever e por parar no primeiro pedido. O seu aviso tem o número 12. Uma pessoa está conferindo agora, e você terá notícias nossas até terça-feira. Por favor, não tente outros pedidos e não guarde o preço que viu. Este é o melhor endereço para falar com você?"

E da terceira: "Repetimos o que você descreveu. Consideramos grave, porque qualquer fornecedor poderia ler os preços de outro só com um login. A correção está pronta na versão 0.4, e vamos instalá-la amanhã à noite. Também estamos conferindo se alguém usou isso antes. Quando ela estiver em uso, escrevemos de novo. Você quer o seu nome nos nossos agradecimentos?"

Um bom par de respostas agradece, tem um número e uma data, dá o motivo da gravidade e não culpa Elisa por ter visto o pedido. Também não promete o que os logs vão mostrar: a versão 0.3 não tem nenhum evento disso, então a Nortefrio talvez nunca saiba quem mais olhou.

3. Não é uma falha. O cabeçalho está obsoleto e podia criar falhas em navegadores antigos, e o aviso não mostra nada que um atacante conseguiria fazer. Um exemplo: "Agradecemos o aviso. Não enviamos o `X-XSS-Protection` de propósito, porque ele está obsoleto, e sem ele ninguém ganha nada. Estamos encerrando este caso. Se você tem passos que mostram um script rodando no portal, envie, e nós o reabrimos na hora. Não pagamos por avisos. A nossa página diz o que oferecemos."

Não acrescente "as nossas páginas são seguras contra scripts". Na versão 0.3 isso é falso: os comentários executam scripts até a 0.5. Uma boa resposta explica por que este cabeçalho não muda nada, deixa a porta aberta para passos reais, responde sobre o dinheiro sem raiva e não promete nada que você não conferiu.

[Voltar para a aula](../receiving-a-report/README.pt-BR.md)

## Responder a um incidente

1. A lista de horários:

| Hora (UTC) | O que aconteceu | Fonte |
|---|---|---|
| 02:11:04 a 02:16:39 | 203.0.113.50 recebe 12 recusas, para seis pessoas e para nomes que não existem | Log |
| 02:17:12 | Entra como Bruno | Log |
| 02:18:30 a 02:19:31 | Pede seis pedidos que não são da Vale Verde e é recusado | Log |
| 02:20:15 | A página dos funcionários é recusada | Log |
| 02:24:40 | Liga um segundo fator na conta | Log |
| 08:29:14 a 08:32:10 | O Bruno, do endereço de sempre, é recusado cinco vezes e depois bloqueado | Log |
| 08:40 | O Bruno liga para a Carla | Carla |
| 09:14:26 | A Carla aprova o pedido 23 por 5100 | Log |
| 09:20 | Alguém abre o log pela primeira vez | Você |

Três alertas são um só incidente: o endereço, o login do Bruno e os pedidos. Elena é um alarme falso: as quatro recusas e o login vieram de 192.0.2.77, o mesmo endereço do login do dia anterior, e o endereço estranho só tem uma recusa com esse nome. É uma evidência forte, e não uma prova, então pergunte a Elena mesmo assim. Leva uma ligação.

2. Primeiro copie `data/events` e o banco, como o plano mostra. Depois feche a conta em uma transação: as sessões, os códigos de recuperação, a senha e o segundo fator.

```sql
BEGIN IMMEDIATE;
DELETE FROM sessions WHERE person = (SELECT id FROM people WHERE name = 'bruno');
DELETE FROM reset_codes WHERE person = (SELECT id FROM people WHERE name = 'bruno');
UPDATE people SET password = 'scrypt$14$8$5$00$00', second_factor = NULL, new_second_factor = NULL
    WHERE name = 'bruno';
COMMIT;
```

O valor novo tem a forma de um hash, e nenhuma senha o produz. Se você só encerrar as sessões, o atacante entra de novo com a mesma senha. E o segundo fator é dele: é isso que mantém o Bruno verdadeiro do lado de fora, mesmo com uma senha nova. Testamos esses comandos em uma cópia dos dados: a sessão antiga e a senha certa foram recusadas. Depois retenha o pagamento do pedido 23 e ligue para o Bruno em um número do contrato. O resto do portal pode continuar aberto, porque as recusas mostram que os limites entre empresas funcionaram.

3. Um exemplo:

- **Provado:** aquele endereço entrou como Bruno, foi recusado em seis pedidos e na página dos funcionários e ligou um segundo fator. O preço do pedido 23 mudou entre o backup e a aprovação.
- **Provável:** o atacante adivinhou a senha, porque ela funcionou na quinta tentativa para esse nome. O atacante mudou o preço. O atacante leu os pedidos 34 e 37, porque os números pulam de 33 para 35 e de 36 para 38, e um pedido permitido não deixa evento.
- **O que o log não consegue dizer:** quem é a pessoa, quais pedidos, documentos e comentários da Vale Verde foram lidos, quem mudou o preço e se o telefone do perfil foi mudado. `approve` chama `record`, e `change_price` e `change_profile` não chamam, nem na etapa 1.0.

4. Um exemplo do relatório. Os responsáveis são papéis, e as datas são do caso inventado.

**Resumo.** Em 11 de junho, das 02:17 até a contenção às 09:25, alguém usou a conta de um fornecedor, a Vale Verde. Os dados dessa empresa podiam ser lidos. O preço de um pedido foi mudado, e a aprovação aconteceu antes de percebermos. O pagamento foi retido. Não achamos acesso aos pedidos de outras empresas, e as tentativas que o log mostra foram recusadas.

**Horários.** A tabela do item 1.

**Causa.** O portal aceitou uma senha que podia ser achada em cinco tentativas, e só a senha bastava para entrar. O limite de tentativas é por nome e endereço, então um endereço podia tentar muitas pessoas.

**O que ajudou.** As recusas tinham nome, endereço e pedido. As regras entre empresas resistiram. O Bruno ligou logo.

**O que atrasou.** O alerta podia ser lido às 02:17, e ninguém o executou até as 09:20. Depois da ligação passaram 40 minutos, porque não havia uma regra de abrir o log quando um fornecedor não consegue entrar. A mudança de um preço não deixa evento.

| Ação | Responsável | Data |
|---|---|---|
| Executar os alertas a cada 10 minutos e ligar para quem está de plantão | Operações | 15 de junho |
| Registrar a mudança de um preço e de um perfil, com um teste | Desenvolvimento | 17 de junho |
| Limitar as recusas de um endereço para todos os nomes juntos | Desenvolvimento | 24 de junho |
| Pedir a todos os fornecedores que liguem o segundo fator | Contato | 30 de junho |

Um bom relatório pode ser conferido, hora por hora. Ele diz o que não se sabe, tem uma causa no sistema e não em uma pessoa, e cada ação teria evitado ou encurtado este incidente. "Ter mais cuidado" não é uma ação.

5. O verificador ataca as 22 falhas e usa o portal:

```text
22 flaw(s) attacked, 13 normal use(s): 0 problem(s).
```

As diferenças em relação à etapa 1.0 devem ser pequenas: o número da versão, comentários e o que você fez do seu jeito. Olhe a lista de novo. As 22 falhas tinham só cinco causas:

| Causa | Falhas | Onde |
|---|---|---|
| Dados viraram código | 3 | SQL, template, script em um comentário |
| Ninguém perguntou "esta pessoa pode fazer isto agora?" | 6 | Pedidos, página dos funcionários, papel, preço, formulários e quadros de outro site |
| O que abre uma porta podia ser adivinhado, copiado ou guardado | 7 | Senhas, sessões, cookie, código de recuperação, hash, chave |
| Algo de fora foi usado sem conferência | 4 | Nome e conteúdo de um arquivo, endereço, aviso |
| As pessoas erradas souberam, ou ninguém soube | 2 | Erro com detalhes, ataque sem rastro |

Estas são as falhas que o guia plantou. O verificador conhece essas e nenhuma outra, então o zero dele não diz que o seu portal é seguro. No próximo sistema, comece pelas cinco causas, e não pela lista.

[Voltar para a aula](../responding-to-an-incident/README.pt-BR.md)
