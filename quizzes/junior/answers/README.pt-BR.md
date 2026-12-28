# Quiz Junior: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Questão 1

**Resposta:** C. A página do link mostra o resultado sem perguntar quem a abriu

Só esta frase nomeia algo do sistema que pode mudar: a página pode passar a perguntar quem está ali. O vizinho curioso é uma ameaça e existe mesmo quando a página é perfeita. As outras duas falam do tamanho do dano e da chance. Elas ajudam a decidir o que corrigir primeiro, e nenhuma diz o que corrigir.

**Aulas:** [O que é segurança de aplicações](../../../modules/m00/what-is-application-security/README.pt-BR.md)

## Questão 2

**Resposta:** A. Nada sobre a regra, porque nenhuma função responde no endereço que ele pede

A função responde em `/reports/7`, e o teste pede `/report/7`. Nenhuma função tem esse endereço, então a resposta é 404 e o teste fica verde pelo motivo errado. Com o endereço certo, a pessoa desconhecida recebe 200 e o relatório inteiro. Um teste que espera uma resposta exata, como 401, teria falhado e mostrado o engano. O FastAPI não coloca login sozinho, e o relatório 7 existe: essa função responde para qualquer número.

**Aulas:** [Seu primeiro teste de segurança](../../../modules/m00/your-first-security-test/README.pt-BR.md)

## Questão 3

**Resposta:** D. Um aluno que cancela a reserva de outra pessoa recebe 404, e a reserva continua lá

Ela diz quem age, o que faz, o que recebe e o que precisa continuar verdadeiro depois, então um teste pode enviar a requisição e olhar os dois efeitos. A frase com `check_owner` descreve uma solução: a função pode ser chamada e ignorada, ou sumir no ano que vem, e a regra continuaria necessária. As outras duas são desejos. Duas pessoas leriam e imaginariam dois sistemas diferentes.

**Aulas:** [Requisitos de segurança](../../../modules/m01/security-requirements/README.pt-BR.md)

## Questão 4

**Resposta:** `4 0`

Na primeira consulta, a aspa do visitante fecha o texto, e `OR 'a' = 'a'` vira parte do comando. Essa condição é verdadeira para todas as linhas, então a contagem tem os quatro eventos, também os dois que não são públicos. Na segunda, o texto inteiro viaja como um valor. Nenhuma cidade tem esse nome, e a contagem é zero. Nada foi retirado do texto: a única diferença é que o banco sabe onde o valor começa e termina.

**Aulas:** [Injeção de SQL no portal](../../../modules/m02/sql-injection-in-the-portal/README.pt-BR.md), [Dados que viram código](../../../modules/m02/data-that-becomes-code/README.pt-BR.md)

## Questão 5

**Resposta:** B. O programa liga a opção, porque é ele que decide o que cada argumento significa

A lista afasta o shell, mas não diz ao `resize` qual argumento é um nome. Por convenção, o que começa com hífen é uma opção, e o `argparse` segue isso: a lista de fotos fica vazia e a opção é ligada. Um `--` antes do nome, ou recusar nomes que começam com hífen, fecha essa segunda porta. Aspas não mudam nada aqui, porque nenhum shell as lê, e o Python passa o texto como ele é.

**Aulas:** [Executar comandos do sistema](../../../modules/m02/running-system-commands/README.pt-BR.md)

## Questão 6

**Resposta:** `admin`

Base64 só escreve bytes com letras comuns. Mia lê de volta sem nenhuma chave, muda uma palavra e escreve de novo do mesmo jeito, e o servidor não tem nada para comparar. Um HMAC mostraria a mudança, embora o papel continuasse legível. O conserto mais simples é guardar o papel no banco e dar ao navegador só um identificador aleatório de sessão.

**Aulas:** [Hash, assinatura ou cifra](../../../modules/m06/choosing-the-right-tool/README.pt-BR.md), [Seguir uma requisição](../../../modules/m00/following-a-request/README.pt-BR.md)

## Questão 7

**Resposta:** D. A loja e o blog, porque `Domain` também vale para os subdomínios

`Domain` abre o cookie para o host e para todos os seus subdomínios. Quem controla o blog antigo encontra as sessões da loja nas requisições que recebe. Sem `Domain`, só o host que criou o cookie o recebe. `HttpOnly` esconde o cookie dos scripts e não diz nada sobre quais servidores o recebem. `Secure` pede HTTPS, que o blog também tem.

**Aulas:** [Proteger o cookie de sessão](../../../modules/m03/protecting-the-session-cookie/README.pt-BR.md)

## Questão 8

**Resposta:** A. Um leitor envia o número de um empréstimo de outro leitor

A função pergunta pelo papel e se o empréstimo existe, e nunca compara a pessoa do empréstimo com a pessoa da sessão. Um leitor com o empréstimo de outra pessoa passa pelas duas perguntas. O visitante para na sessão. O bibliotecário recebe 403, porque o papel é outro, e o número que não existe recebe 404. Essas três requisições terminam em recusa e fariam você acreditar que a função está protegida.

**Aulas:** [O pedido de outra pessoa](../../../modules/m04/the-order-of-someone-else/README.pt-BR.md)

## Questão 9

**Resposta:** Falso

O endereço já saiu do servidor e chegou a um celular que o passageiro controla. Qualquer programa pode enviar a mesma requisição e ler a resposta inteira. A tela decide o que é confortável ver, e o servidor decide o que é entregue. O conserto é uma lista dos campos que essa resposta pode ter, para uma coluna nova da tabela não sair sozinha.

**Aulas:** [Campos que ninguém deveria enviar](../../../modules/m04/fields-nobody-should-send/README.pt-BR.md)

## Questão 10

**Resposta:** `<h1>Fish &amp;amp; chips</h1>`

O primeiro escape troca `&` por `&amp;`, e o segundo troca de novo o `&` desse resultado. O navegador desfaz só um dos dois, então o cliente lê `Fish &amp; chips` no cardápio. Nada perigoso roda, e o nome honesto fica estragado. Guarde o que a pessoa digitou e escape uma vez, onde o texto entra na página. Um colega que tira o escape da página para consertar o cardápio abre a porta para scripts.

**Aulas:** [Scripts em um comentário](../../../modules/m05/scripts-in-a-comment/README.pt-BR.md)

## Questão 11

**Resposta:** B. `../../config.yaml`

`replace` lê o texto uma vez. Ele tira `../` do meio de `....//`, e o que fica dos dois lados se junta e forma outro `../`. A própria limpeza construiu a saída da pasta. Repetir a troca resolve este texto e não resolve um caminho completo, que não tem pontos. Pergunte onde o caminho final termina, ou procure o nome em uma tabela e nunca o use como caminho.

**Aulas:** [Caminhos que escapam](../../../modules/m07/paths-that-escape/README.pt-BR.md)

## Questão 12

**Resposta:** C. Que ninguém registrou uma falha desta versão na lista que a ferramenta lê

A ferramenta compara um nome e uma versão com uma lista pública. Um pacote da semana passada provavelmente não está nela, seja ele bom, descuidado ou nocivo desde o primeiro dia. A ferramenta não lê o código e não confere quem é o autor. O hash responde outra pergunta: se o arquivo é o mesmo que você escolheu. Antes de incluir o pacote, pergunte se você precisa dele, quem o mantém e o que ele faz ao ser instalado.

**Aulas:** [Pacotes de que você depende](../../../modules/m08/packages-you-depend-on/README.pt-BR.md)

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../quizzes/junior/README.pt-BR.md)
