# M01: Respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## O que vale proteger

1. O arquivo tem o título, a versão e a primeira seção. A versão importa: um modelo descreve um sistema em uma data.
2. Uma tabela possível, depois das duas linhas da aula:

| Ativo | Ler | Mudar | Parar |
|---|---|---|---|
| Documentos de um pedido | Um concorrente lê uma nota fiscal ou um contrato | **A Nortefrio segue uma nota falsa** | O fornecedor envia o arquivo de novo |
| Nomes e telefones das pessoas | **Desconhecidos ligam para a Ana ou a enganam, e ela não escolheu ser exposta** | Os funcionários ligam para um número errado | Pequeno |
| Senhas, sessões e códigos de recuperação | **Alguém age como outra pessoa, então todas as outras linhas da tabela também se perdem** | O dono não consegue entrar | Ninguém consegue fazer login |
| O portal disponível | Não se aplica | Não se aplica | **Os fornecedores não conseguem enviar documentos, e as entregas atrasam** |
| Verdade dos avisos de entrega | Pouco | **Um pedido parece entregue e é pago, e nada chegou** | Os funcionários ligam para a transportadora |

Os dois últimos não estão em uma tabela do banco: um é uma função que precisa funcionar, e o outro é uma crença sobre a palavra `delivered`. Nas duas linhas da aula, a pior célula é "ler" para os preços e "mudar" para a aprovação.

3. Uma boa escolha é "senhas, sessões e códigos de recuperação", porque quem os tem recebe tudo o que a pessoa pode fazer. Outra escolha serve quando o motivo está na tabela.

A sua tabela está boa quando:

- cada linha cita algo do negócio, e não uma máquina;
- cada célula diz quem sai prejudicado e como, ou diz que a perda é pequena;
- os dados pessoais e a disponibilidade do portal estão nela;
- nenhum número foi inventado.

[Voltar para a aula](../what-is-worth-protecting/README.pt-BR.md)

## Quem atacaria

1. Uma versão possível:

| Atacante | Quer | Já consegue | Desiste quando |
|---|---|---|---|
| Um ex-funcionário | Vingança, ou algo para oferecer ao novo empregador | Entrar, se ninguém fechou a conta. Usar a chave do feed, que está escrita no código e é conhecida por todos que o leram | A conta e a chave mudam no dia da saída |
| Um funcionário curioso | Saber algo sobre uma pessoa ou empresa, sem um plano | Ver todos os pedidos, documentos e telefones, porque o trabalho precisa | Alguém poderia perguntar "por que você abriu isto?" |
| Um parceiro invadido | O atacante quer o que o parceiro alcança | Contabilidade: ler todos os pedidos com a chave. Transportadora: mudar o status de qualquer pedido | O parceiro alcança só um pouco |

Você procurou uma página que fecha uma conta? O portal não tem nenhuma. Só alguém com acesso ao banco consegue fazer isso, e esse fato pertence ao modelo.

2. A segunda etapa:

- Ajuda contra o desconhecido: uma senha adivinhada não basta mais.
- Não ajuda contra o fornecedor nem contra o funcionário curioso. Eles entram com o próprio celular.
- Não barra o ex-funcionário, que ainda tem o celular e a chave. Só ajuda se essa pessoa souber a senha de um colega.
- Não afeta o parceiro. Um sistema chama o portal sem passar por essa página.

Ela ajuda claramente contra um em cinco. A melhoria ainda pode ser boa, mas agora o colega sabe o que ela não resolve.

3. Por exemplo: "Alguém que consegue entrar na sala do servidor e levar o disco. A empresa que nos aluga a máquina cuida do prédio, e vamos rever isto se trocarmos de empresa."

Uma boa tabela tem pelo menos uma pessoa que já está dentro, um "já consegue" que você possa apontar no portal e nenhuma linha que serviria para qualquer sistema do mundo.

[Voltar para a aula](../who-would-attack/README.pt-BR.md)

## Desenhar o fluxo de dados

1. Um desenho possível. As próximas aulas usam estes números:

```mermaid
flowchart LR
    visitor([Person without a login])
    supplier([Browser of a supplier])
    staff([Browser of the staff])
    accounting([Accounting system])
    carrier([System of the carrier])
    page([Page at the tracking address])
    portal[Portal]
    base[(stockgate.db)]
    files[(documents)]
    visitor -->|F1 name, password, reset code| portal
    supplier -->|F2 cookie, search, comment, price, file| portal
    staff -->|F3 the same, for every company| portal
    accounting -->|F4 key, to read every order| portal
    carrier -->|F5 number and status of an order| portal
    portal -->|F6 request to a typed address| page
    portal <-->|F7 all the tables| base
    portal <-->|F8 files of each order| files
```

O fluxo de cada endereço:

| Fluxo | Endereços |
|---|---|
| F1 | `/login`, `/forgot`, `/reset`, `/health` |
| F2 e F3 | `/logout`, `/mail`, `/profile`, `/staff/people` e tudo de `/orders` |
| F4 | `/feed/orders` |
| F5 | `/webhooks/deliveries` |
| F6 | Começa quando uma pessoa envia o formulário para `/orders/{order_id}/tracking` |

2. O arquivo `stockgate.db`, que quase toda função lê por meio de `database`, e a pasta `documents`, que `order_page` lista e `read_document` abre. É fácil esquecer a segunda, porque ela não é um banco.
3. O F6. A função `tracking` abre um endereço e mostra a resposta, e quem preenche o formulário escolhe o endereço. Guarde esse fluxo para a próxima aula.

O seu desenho está bom quando tem os dois sistemas, os dois armazenamentos e o fluxo que sai, quando cada seta diz o que viaja e quando um colega consegue explicar o portal só de olhar.

[Voltar para a aula](../drawing-the-data-flow/README.pt-BR.md)

## Fronteiras de confiança

1. Uma tabela possível. O F6 está na aula:

| Fluxo | Outro lado, e prova | Entra | Sai |
|---|---|---|---|
| F1 | Qualquer pessoa. Nenhuma ainda: `login` cria a prova aqui | Um nome, uma senha ou um código, quantas vezes quiser | "Wrong name or password", ou uma sessão |
| F2 | Um fornecedor. O cookie, em `current_person` | Endereços, buscas, comentários, preços e arquivos, de qualquer forma | Páginas com dados de uma empresa |
| F3 | Os funcionários. O mesmo cookie, e a coluna `role` | O mesmo que no F2 | Dados de todas as empresas, com textos que os fornecedores escreveram |
| F4 | O sistema de contabilidade. Uma chave, em `feed` | Só a chave | Todos os pedidos, com o preço |
| F5 | Alguém que diz ser a transportadora. Nenhuma | O número de qualquer pedido, e `sent` ou `delivered` | "received", também para um pedido que não existe |
| F7 | Nosso arquivo. Quem consegue ler a pasta | Textos que visitantes escreveram antes | Tudo, inclusive as senhas guardadas |
| F8 | Nossa pasta. Quem consegue ler | Arquivos que fornecedores enviaram, de qualquer tipo | Os mesmos arquivos, abertos por outra pessoa |

2. A função `orders` tem: `company = :company` mantém cada fornecedor na própria lista. A função `find_order` deveria ter. Ela recebe `person` e nunca a compara com o pedido, e outras seis funções dependem dela.
3. A resposta é `200`: um desconhecido recebe uma página que descreve as entradas do portal, inclusive o feed e o aviso da transportadora. Sozinha, ela não abre nada, porque esconder um endereço não protege. Mas foi uma decisão que ninguém tomou. Acrescente ao F1. Em um portal usado só por navegadores e por dois parceiros, a equipe pode desligar a página.

Uma boa tabela diz "nenhuma" onde não há prova, tem algo em "sai" em todas as linhas e não escreve "confiável" ao lado do banco.

[Voltar para a aula](../trust-boundaries/README.pt-BR.md)

## Encontrar ameaças com STRIDE

Uma lista possível para as três perguntas juntas. A sua pode ter outras ameaças e outros números. As próximas aulas usam estes:

| Número | Fluxo | Letra | Ameaça |
|---|---|---|---|
| T1 | F5 | S | Qualquer pessoa se passa pela transportadora e marca um pedido como entregue |
| T2 | F1 | S | Um desconhecido tenta milhares de senhas até uma abrir uma conta |
| T3 | F2 | S | Um fornecedor troca o número da sessão no cookie e age como outra pessoa |
| T4 | F2 | I | Um fornecedor abre o pedido de um concorrente e lê o preço e os documentos |
| T5 | F2 | E | Um fornecedor envia um campo `role` com o perfil e vira funcionário |
| T6 | F2 | E | Um fornecedor escreve um comentário com um script, e ele executa no navegador de um funcionário com as permissões desse funcionário |
| T7 | F2 | R | Um fornecedor muda um preço e nega. O portal não guarda o preço antigo, nem quem mudou, nem quando |
| T8 | F2 | T | Um fornecedor muda o preço de um pedido aberto de um concorrente ou substitui um documento dele |
| T9 | F2 | D | Um fornecedor envia documentos enormes até encher o disco, e o portal deixa de funcionar para todos |
| T10 | F6 | I | Um fornecedor digita um endereço interno, e o portal mostra uma página que só o servidor alcança |
| T11 | F6 | D | Um fornecedor pede muitas páginas lentas ao mesmo tempo, e cada uma deixa uma parte do portal esperando por alguns segundos |
| T12 | F4 | I | Um ex-funcionário que guardou a chave do feed lê todos os pedidos |

No F6, o S também é possível: a página pode se passar pela transportadora, porque nada prova quem respondeu. O exemplo guarda isso como uma nota.

Uma boa lista tem:

- frases em que alguém faz algo com um ativo, e não só nomes de técnicas;
- pelo menos uma ameaça de uma pessoa que já está dentro;
- pelo menos um R e um D, que são fáceis de pular;
- o fluxo de cada ameaça, para qualquer pessoa achar o código.

[Voltar para a aula](../finding-threats-with-stride/README.pt-BR.md)

## Ordenar por risco

1. As outras nove ameaças, em uma ordem possível:

| Ameaça | Impacto | Facilidade | Decisão |
|---|---|---|---|
| T3, sessão de outra pessoa | Alto: age como qualquer pessoa que fez login, inclusive um funcionário | Alta: as sessões são 1, 2, 3 | Reduzir |
| T4, lê o pedido de um concorrente | Alto: o preço deixa de ser segredo, e isso não se desfaz | Alta: um login e um dígito no endereço | Reduzir |
| T8, muda dados de um concorrente | Alto: um pedido se perde ou um documento falso é seguido | Alta: a mesma da T4 | Reduzir, junto com a T4 |
| T1, aviso falso | Alto: alguém paga pelo que não chegou | Alta: sem login, uma requisição | Reduzir |
| T2, muitas senhas | Alto: a conta inteira | Média: depende de uma senha fraca, e nada freia as tentativas | Reduzir |
| T6, script em um comentário | Alto: age com as permissões de um funcionário | Média: o atacante escreve um script, e um funcionário precisa abrir o pedido | Reduzir |
| T12, chave de um ex-funcionário | Alto: os preços de todas as empresas | Média: só para quem já viu o código | Reduzir |
| T10, endereço interno | Alto até alguém conferir: ninguém listou o que o servidor alcança | Média: um login, e achar um endereço que responda | Evitar ou reduzir |
| T7, nega uma mudança | Médio: uma discussão que ninguém consegue resolver | Alta: acontece sem nenhum esforço | Reduzir |

2. Uma ordem: T5, T3, T4. A T5 vem antes da T3, porque dá o papel de funcionário a qualquer momento, e a T3 precisa de alguém com a sessão aberta. A T3 vem antes da T4, porque quem age como outra pessoa também pode mudar coisas em nome dela. Uma ordem diferente serve se as frases convencerem.
3. Reduzir: o portal abre só os endereços das transportadoras que a Nortefrio escolheu. Evitar: a página do pedido mostra um link comum, e o navegador da pessoa o abre, então o servidor nunca sai. Aceitar: "não sabemos o que o servidor alcança e convivemos com isso". A terceira é difícil de defender, porque ninguém sabe o que está aceitando. A segunda precisa de menos código e também acaba com a T11. O guia mantém a função porque o M07 ensina a reduzir esse risco.

Uma boa seção tem um motivo em cada célula, pelo menos uma ameaça que não é "alta", uma decisão para cada linha e, para cada uma aceita, um nome e uma data.

[Voltar para a aula](../ordering-by-risk/README.pt-BR.md)

## Requisitos de segurança

1. Uma versão possível:

- **T1:** quem envia um aviso de entrega sem prova de ser a transportadora recebe 401, e o status do pedido não muda. O aviso da transportadora de verdade continua funcionando.
- **T5:** um fornecedor que envia o perfil com um campo `role` continua sendo fornecedor. O telefone e a saudação continuam mudando.
- **T7:** quando alguém muda um preço, o portal guarda quem, quando, o preço antigo e o novo, e os funcionários conseguem ler isso.
- **T9:** um fornecedor que envia um documento maior que 5 MB recebe 413, e nada é salvo. Os 5 MB são um número deste exemplo: pergunte a quem envia os documentos.

A T9 precisa de mais uma frase, porque muitos arquivos pequenos também enchem um disco: um limite de documentos por pedido.

2. O requisito fala do efeito, então o teste aceita um portal que ignora o campo e também um que recusa o formulário:

```python
@pytest.mark.xfail(strict=True, reason="T5, waits for M04")
def test_a_supplier_does_not_change_its_role(log_in):
    ana = log_in("ana")
    ana.post("/profile", data={"phone": "555-0101", "greeting": "Hello", "role": "staff"})
    assert "ana, Serra Azul, supplier" in ana.get("/profile").text
```

Sem a marca, ele falha porque a página mostra `ana, Serra Azul, staff`. Com as duas marcas, a suíte inteira de `my-stockgate` termina assim:

```text
39 passed, 2 xfailed in 1.40s
```

3. Bons nomes dizem a regra, para que uma linha vermelha já seja um relatório:

```text
test_a_notice_without_proof_does_not_change_an_order
test_a_price_change_keeps_who_when_and_the_old_price
test_a_document_that_is_too_large_is_refused_and_not_saved
```

4. Ele não tem ação nem resposta, então divida em frases que possam ser falsas. Por exemplo: "depois de 5 senhas erradas para o mesmo nome a partir do mesmo endereço, a próxima tentativa recebe 429, mesmo com a senha certa". E, para um banco copiado: "não dá para descobrir rapidamente uma senha comum a partir do que o banco guarda". A segunda ainda precisa de um número: quantas tentativas por segundo a equipe aceita? Sem ele, "rapidamente" volta a ser um desejo.

Os seus requisitos estão bons quando cada um tem o número de uma ameaça, uma resposta ou um efeito que possa ser falso, e o uso que precisa continuar funcionando.

[Voltar para a aula](../security-requirements/README.pt-BR.md)

## Manter o modelo atualizado

1. As três respostas são "sim". Entradas: o formulário que convida e o endereço que recebe o link. Armazenamento: os convites que esperam. Pessoas: um colega que só o fornecedor conhece e um serviço de e-mail que leva o link. A maior mudança é outra: até hoje só a Nortefrio decidia quem tem conta, e agora um fornecedor também decide.

| Número | Letra | Ameaça |
|---|---|---|
| T13 | E | Um fornecedor muda a empresa no convite e cria uma conta dentro de um concorrente |
| T14 | S | Alguém adivinha o link, ou usa um que foi encaminhado ou já foi usado |
| T15 | S | Um colega sai do fornecedor, e a conta continua funcionando. A Nortefrio nunca soube que essa pessoa existia |
| T16 | D | Um fornecedor envia milhares de convites a desconhecidos em nome da Nortefrio |

Requisitos: "a conta de um convite pertence à empresa de quem convidou, não importa o que o formulário envie" (T13) e "um link já usado, ou com mais de dois dias, recebe 400 e não cria conta" (T14). A T15 pede uma página que feche contas, que o portal ainda não tem. Os dois dias são uma escolha deste exemplo.

2. Este é o resultado do modelo de exemplo, T1 a T12, junto com as duas falhas que você corrigiu no M00:

| Resultado | Falhas |
|---|---|
| Sim, 11 | `notice-without-a-signature` (T1), `unlimited-password-guesses` (T2), `predictable-session` (T3), `order-of-another-company` (T4 e T8), `role-changed-by-the-profile` (T5), `script-in-a-comment` (T6), `attack-without-a-trace` (perto da T7: nada é registrado), `address-inside-the-network` (T10), `key-in-the-code` (T12), e as duas do M00, `staff-page-open-to-suppliers` e `price-changed-after-the-approval` |
| Em parte, 6 | `sql-in-the-search` e `file-outside-the-folder` (outros caminhos para a T4), `predictable-reset-code`, `session-survives-the-logout` e `cookie-readable-by-scripts` (outros caminhos para agir como outra pessoa), `page-sent-as-a-document` (outro caminho para a T6) |
| Não, 5 | `greeting-runs-as-a-template`, `error-with-details`, `form-sent-by-another-site`, `page-inside-another-page`, `fast-password-hash` |

Espere vários "em parte". O modelo diz que um concorrente vai querer os preços, e não diz que a busca é um dos caminhos. Para isso, você precisa saber como cada técnica funciona, e é o que os próximos módulos ensinam.

3. As perguntas que faltaram no exemplo:

- **Outro site** (duas falhas): ninguém o desenhou. O navegador da Ana também abre outras páginas, e uma delas pode enviar um formulário ao portal ou mostrar o portal dentro dela. A pergunta é "quem mais fala por meio deste navegador?".
- **A página de erro:** a pergunta I do STRIDE foi feita sobre pedidos, e não sobre o que sai quando algo quebra.
- **O hash das senhas:** o F7 está na tabela das fronteiras, mas ninguém fez as seis perguntas ali. "E se alguém copiar este arquivo?" acha a falha.
- **A saudação:** ela parecia um texto. A pergunta é "que programa lê este texto, e o que o texto consegue pedir a ele?".

O exemplo também tem coisas que não estão na lista: documentos que enchem o disco (T9), páginas lentas (T11), uma conta que ninguém consegue fechar e a página `/docs` aberta a desconhecidos. A lista tem as falhas que nós plantamos, e não todos os riscos do portal.

A sua comparação está boa quando cada "não" virou uma pergunta que você pode fazer da próxima vez. O número de "sim" importa pouco.

[Voltar para a aula](../keeping-the-model-alive/README.pt-BR.md)
