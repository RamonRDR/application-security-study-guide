# Quiz Mid-level: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Questão 1

**Resposta:** B. O dono abre uma fatura, recebe 200 e encontra nela o total certo

Uma função que recusa todo mundo passa em qualquer teste de ataque, então mais ataques também ficariam verdes: outros clientes, outros números e visitantes sem sessão esperam todos uma recusa. Só um teste do uso normal falha quando o conserto fecha demais. Por isso um conserto precisa dos dois lados, e o teste honesto também deve olhar o conteúdo, e não só o 200.

**Aulas:** [Provar, corrigir e conferir](../../../modules/m00/prove-fix-and-check/README.pt-BR.md)

## Questão 2

**Resposta:** D. Guardar quem marcou, quando e de onde, em um registro que eles não podem editar

O problema é o R de STRIDE: alguém faz algo, ou não faz, e depois ninguém consegue mostrar o que aconteceu. Só um registro da ação responde a isso, e ele vale pouco se a pessoa puder editá-lo. Criptografia trata de quem lê a tabela. Um segundo fator dificulta entrar como o entregador, e ainda não deixa rastro do botão. Esconder o botão muda a página, e qualquer programa pode enviar a requisição.

**Aulas:** [Encontrar ameaças com STRIDE](../../../modules/m01/finding-threats-with-stride/README.pt-BR.md)

## Questão 3

**Resposta:** A. O primeiro e o segundo, porque `$` permite uma quebra de linha no fim

Em Python, `$` vale no fim do texto e também logo antes de uma quebra de linha que o termina. Então o segundo nome passa com a quebra de linha e pode começar uma linha nova no log. `fullmatch` pede o texto inteiro e o recusa. O terceiro nome para no espaço: `match` começa no início do texto, e aqui a expressão também pede o fim.

**Aulas:** [Validar na fronteira](../../../modules/m02/validating-at-the-border/README.pt-BR.md)

## Questão 4

**Resposta:** C. No relatório: o nome salvo ainda é um texto que um visitante escolheu

Um parâmetro não limpa um texto. Ele leva o texto até a tabela exatamente como foi digitado, e isso está certo. À noite, o mesmo texto é juntado a um comando, e uma aspa dentro do nome vira SQL. O banco é só um lugar onde o texto do visitante esperou. Um nome com aspa é honesto, então o formulário não deve recusá-lo. O relatório também precisa de um parâmetro, e não importa que ninguém esteja conectado nessa hora.

**Aulas:** [Injeção de SQL no portal](../../../modules/m02/sql-injection-in-the-portal/README.pt-BR.md), [Seguir uma requisição](../../../modules/m00/following-a-request/README.pt-BR.md)

## Questão 5

**Resposta:** C. Pedir a senha de novo, e enviar um aviso para o email antigo

Com o email novo, quem visitou uma sessão pede um código e vira dono da conta. A senha pedida de novo prova mais do que uma sessão aberta, e a mensagem ao endereço antigo chega ao dono verdadeiro a tempo de reagir. Um código enviado ao endereço novo só prova que a caixa nova existe, e ela é do atacante. A página do perfil avisa alguém que talvez não a abra por meses, e um domínio válido não diz nada sobre o dono.

**Aulas:** [Recuperação de senha segura](../../../modules/m03/safe-password-reset/README.pt-BR.md), [Encerrar uma sessão](../../../modules/m03/ending-a-session/README.pt-BR.md)

## Questão 6

**Resposta:** `plan A, salaries`

Em SQL, `AND` junta antes de `OR`. O banco lê "notas da equipe vermelha com este texto" ou "qualquer nota arquivada", então os salários da equipe azul também saem. Os parâmetros estão certos, e não há injeção: a regra da equipe está ali e não cobre a condição inteira. Parênteses em volta do `OR` consertam esta consulta. Escrever a regra da equipe em um só lugar, fora do texto que cada pessoa edita, conserta a próxima.

**Aulas:** [Separar as empresas](../../../modules/m04/separating-companies/README.pt-BR.md)

## Questão 7

**Resposta:** `3`

A origem é o esquema, o host e a porta. O primeiro endereço muda só o caminho. O segundo escreve a porta que o `https` já usa, então nada muda. O terceiro escreve o host em maiúsculas, e nomes de host não fazem essa diferença. O quarto tem outro esquema e, com ele, outra porta. O quinto é outro host, embora seja do mesmo site. Uma comparação de textos acharia só o primeiro, então compare as três partes depois de ler o endereço.

**Aulas:** [No que o navegador confia](../../../modules/m05/what-the-browser-trusts/README.pt-BR.md)

## Questão 8

**Resposta:** B. A chave nova assina a partir de hoje, e a antiga só confere links por mais 7 dias

Aqui o serviço assina e confere, então as duas tarefas podem mudar em dias diferentes. Desde o primeiro dia, nenhum link novo depende da chave antiga, e depois de 7 dias o último link que precisa dela já expirou. Se a chave antiga continua assinando, sempre existe um link que precisa dela, então os planos que seguem assinando com ela levam a mesma quebra para um dia mais tarde. Pedir um link novo a todos é certo quando a chave vazou, e aqui ninguém a tem.

**Aulas:** [Trocar uma chave em uso](../../../modules/m06/changing-a-key-in-use/README.pt-BR.md)

## Questão 9

**Resposta:** Falso

Ninguém desfaz o hash, e ninguém precisa. Dez dos dezesseis dígitos estão na tabela, então faltam só seis: um milhão de possibilidades. Um programa calcula o SHA-256 de cada uma e compara, em segundos, em um computador comum. Um hash só esconde um valor quando há valores demais para tentar. A melhor resposta é não guardar o número: uma empresa de pagamento o guarda e dá à loja uma referência aleatória.

**Aulas:** [Hash, assinatura ou cifra](../../../modules/m06/choosing-the-right-tool/README.pt-BR.md), [Guardar menos dados pessoais](../../../modules/m06/keeping-less-personal-data/README.pt-BR.md)

## Questão 10

**Resposta:** `127.0.0.1`

Em um endereço, o que vem antes de `@` é o nome de uma pessoa, e o host vem depois. Então o texto começa como o endereço bom, e a requisição vai para a própria máquina do serviço. A verificação olhou as letras, e o cliente olha as partes. Leia o endereço primeiro, compare o esquema, o host e a porta com uma lista curta e recuse um endereço que tenha nome de pessoa.

**Aulas:** [Endereços vindos de visitantes](../../../modules/m07/addresses-from-visitors/README.pt-BR.md), [Um cliente externo seguro](../../../modules/m07/a-safe-outgoing-client/README.pt-BR.md)

## Questão 11

**Resposta:** D. Rodar no máximo dois relatórios juntos, fora da requisição, e um por pessoa

Dez cliques ficam bem abaixo do limite de 60 e ocupam os dez processos por um minuto e meio. O que importa aqui é quanto trabalho roda ao mesmo tempo, e não quantas requisições chegam. Com poucos lugares para esse trabalho, o resto do site mantém seus processos, e o segundo clique pode receber "já está sendo criado". Mais processos levam o número de dez para vinte. Um limite menor de requisições prejudica quem só lê páginas, e uma espera maior no navegador deixa os processos tão ocupados quanto antes.

**Aulas:** [Limites para o trabalho caro](../../../modules/m07/limits-on-expensive-work/README.pt-BR.md)

## Questão 12

**Resposta:** A. Desligar as miniaturas hoje, e preparar a atualização com data e responsável

A falha tem alcance, porque a biblioteca lê o que um visitante envia, e o resultado é o pior possível. Então o caminho até ela precisa fechar hoje, mesmo que uma função descanse por duas semanas, e a atualização fica com data. Esperar com a porta aberta é contar com a sorte. Uma conta é fácil de criar, então não é uma proteção. Instalar uma versão principal sem ler nem testar pode quebrar os envios, e aí alguém volta para a antiga na pressa.

**Aulas:** [Pacotes de que você depende](../../../modules/m08/packages-you-depend-on/README.pt-BR.md)

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../quizzes/mid/README.pt-BR.md)
