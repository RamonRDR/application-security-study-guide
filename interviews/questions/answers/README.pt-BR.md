# Perguntas de entrevista técnica: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Questão 1

**Qual é a diferença entre validar um texto e escapá-lo? Quando você precisa de cada um?**

Validar pergunta se eu aceito o valor. Escapar pergunta como eu o escrevo em um certo lugar. Acontecem em dois momentos diferentes: eu valido quando o dado entra, e escapo quando ele sai para outra linguagem, como o HTML.

Pense em um site de receitas. O número de porções precisa ser de 1 a 50, então eu recuso qualquer outra coisa na entrada. O título é texto livre. `Fish & chips <30 min` é um bom título, e se eu recusar os sinais, só incomodo um cozinheiro honesto. Mas se eu o colocar na página como está, o navegador pode ler uma parte dele como uma tag. Então eu aceito, guardo como foi digitado, e escapo na página.

Eu não escapo ao salvar, porque o mesmo título também vai para um email e para um aplicativo, e cada um tem outras regras. Se eu só pudesse manter um contra scripts em uma página, seria o escape.

**Rubrica**

- Diz que a validação decide o que entra e o escape decide como se escreve.
- Coloca cada um no seu momento: entrada e saída.
- Dá um texto válido que ainda é perigoso em um lugar.
- Explica por que escapar ao salvar é um erro.

**Aulas:** [Validar na fronteira](../../../modules/m02/validating-at-the-border/README.pt-BR.md), [Scripts em um comentário](../../../modules/m05/scripts-in-a-comment/README.pt-BR.md)

## Questão 2

**Um colega remove as aspas de todo texto antes de usá-lo no SQL. Por que você prefere parâmetros?**

Porque limpar tenta adivinhar todo texto perigoso, e um parâmetro não precisa adivinhar. Com um parâmetro, a consulta vai para o banco com uma marca no lugar do valor, e o valor vai ao lado. O banco já sabe o que é comando, então nenhum valor consegue mudá-lo.

A limpeza falha dos dois lados. Imagine uma clínica que busca por idade, com `WHERE age > ` e o texto juntado depois. Não há aspas nessa consulta, então removê-las não impede nada: alguém envia `0 OR 1=1` e recebe todas as linhas. E o lado honesto também perde, porque o paciente Sean O'Hara vira outra pessoa.

Também diria onde os parâmetros terminam: eles substituem um valor, e nunca o nome de uma coluna ou a direção de uma ordem. Para esses, eu escolho de uma lista fixa no código. Validar a idade como número continua sendo bom, mas como uma regra do dado, e não como a defesa.

**Rubrica**

- Explica que um parâmetro envia o valor separado do comando.
- Mostra um ataque que passa pela limpeza.
- Mostra um valor honesto que a limpeza estraga.
- Diz o que um parâmetro não pode substituir e o que fazer ali.

**Aulas:** [Injeção de SQL no portal](../../../modules/m02/sql-injection-in-the-portal/README.pt-BR.md), [Dados que viram código](../../../modules/m02/data-that-becomes-code/README.pt-BR.md)

## Questão 3

**Explique hash, criptografia e assinatura para alguém que mistura os três. Dê um uso de cada um.**

Eu começo pela pergunta que cada um responde. A criptografia responde "quem pode ler isto?". Quem tem a chave recebe o texto de volta. A assinatura responde "quem escreveu isto, e mudou?". Ela não esconde nada. O hash responde "é o mesmo conteúdo?". Ele não tem chave nem volta.

Em um aplicativo de farmácia, eu criptografaria o backup que vai para outra empresa, porque um dia precisamos lê-lo de novo. Eu assinaria a receita que a médica envia, para a farmácia conferir quem a escreveu e que ninguém mudou a dose. E eu publicaria o hash do instalador, para uma pessoa ver se o download chegou inteiro.

Senhas são o caso especial. O aplicativo nunca precisa ler uma, então criptografar é errado: uma chave roubada abre todas. Um hash comum também é errado, porque é rápido e um atacante pode tentar milhões. Eu uso uma função lenta feita para senhas, com um salt diferente para cada pessoa.

**Rubrica**

- Dá a pergunta ou o propósito de cada ferramenta, não só o nome.
- Diz quais precisam de uma chave e qual pode ser desfeito.
- Escolhe um uso adequado para cada um.
- Explica por que senhas precisam de um hash lento com salt.

**Aulas:** [Hash, assinatura ou cifra](../../../modules/m06/choosing-the-right-tool/README.pt-BR.md), [Atualizar senhas guardadas](../../../modules/m06/upgrading-stored-passwords/README.pt-BR.md)

## Questão 4

**Quando você responde 403, e quando responde 404, a alguém que não pode ver algo?**

Eu pergunto o que a própria recusa conta. Um 403 diz "isto existe, e não é para você". Se a existência não é segredo, isso é honesto e ajuda a pessoa. Se a existência já é uma informação, eu respondo 404, exatamente como para algo que não existe.

Em um sistema de hospital, todos sabem que há uma página da farmácia. Uma pessoa da enfermagem que a abre sem permissão recebe 403, e sabe a quem pedir. Mas uma requisição para o prontuário de um paciente de outra unidade recebe 404. Com um 403, alguém poderia tentar os nomes dos vizinhos e descobrir quem já foi tratado ali.

O 404 precisa ser igual em tudo: o mesmo texto, os mesmos cabeçalhos, e nenhum erro que só aparece para um registro real. No log, eu escrevo o motivo verdadeiro, para a equipe distinguir uma recusa de um endereço errado. E antes dos dois vem o 401: esse é para quando eu não sei quem está pedindo.

**Rubrica**

- Decide pelo que a existência da coisa revela.
- Dá um exemplo de cada resposta.
- Diz que o 404 precisa ser igual ao de algo que não existe.
- Separa os dois do 401.

**Aulas:** [Funções que só o menu esconde](../../../modules/m04/functions-hidden-by-the-menu/README.pt-BR.md), [O pedido de outra pessoa](../../../modules/m04/the-order-of-someone-else/README.pt-BR.md)

## Questão 5

**Toda rota de uma API confere o papel da pessoa. Isso basta? Explique com um exemplo.**

É necessário, e é só metade. O papel diz que tipo de coisa uma pessoa pode fazer. A posse diz em qual registro. Uma conferência do papel não consegue responder à segunda pergunta, porque todos com o mesmo papel recebem o mesmo sim.

Em uma escola, o papel "professor" pode escrever notas. Se a rota só confere isso, quem ensina música pode mudar uma nota da turma de matemática, enviando outro número de turma. O que faltou foi a comparação entre este professor e esta turma.

Eu coloco as duas em lugares diferentes. O papel é conferido na entrada da rota, onde uma tabela mostra todas as regras. A posse vai na consulta, como "esta turma, onde este professor trabalha", então o registro de outra pessoa nem é encontrado. Para testar, eu uso duas pessoas com o mesmo papel. Com um professor e um aluno, os testes ficam verdes e a falha continua. E a identidade sempre vem da sessão, nunca de um campo da requisição.

**Rubrica**

- Diz que o papel responde "o quê" e a posse responde "em qual registro".
- Dá um exemplo com duas pessoas do mesmo papel.
- Coloca a posse perto da consulta, e tira a identidade da sessão.
- Diz como testar.

**Aulas:** [O pedido de outra pessoa](../../../modules/m04/the-order-of-someone-else/README.pt-BR.md), [Separar as empresas](../../../modules/m04/separating-companies/README.pt-BR.md)

## Questão 6

**O cookie de sessão tem `SameSite=Lax`. Os formulários ainda precisam de um token contra CSRF?**

Na maioria das aplicações eu mantenho os dois, porque eles respondem em lugares diferentes. `SameSite=Lax` é uma instrução para o navegador: não envie este cookie com um formulário que vem de outro site. O token é uma prova que o meu servidor confere: este formulário veio de uma das minhas páginas.

O Lax deixa algumas portas. Um site é mais largo do que uma origem. Se a empresa tem um fórum em `forum.shop.example` e alguém coloca um script ali, um formulário dele para `account.shop.example` é do mesmo site, e o cookie vai. O Lax também deixa o cookie ir quando uma pessoa segue um link, então um GET que muda algo fica aberto. E ele depende do navegador.

O token cobre o fórum, porque aquela página não consegue ler a minha. Ele não cobre um script dentro da minha própria página, que consegue ler o token: essa é outra falha. Quando eu o deixaria de fora? Em uma API que recebe um token em um cabeçalho, e nenhum cookie, o navegador não acrescenta nada sozinho, então não há CSRF para impedir.

**Rubrica**

- Diz que um é aplicado pelo navegador e o outro pelo servidor.
- Dá um caso que `SameSite=Lax` deixa passar.
- Diz que o token não impede um script na própria página.
- Cita um caso em que CSRF não se aplica.

**Aulas:** [Formulários de outro site](../../../modules/m05/forms-from-another-site/README.pt-BR.md), [Proteger o cookie de sessão](../../../modules/m03/protecting-the-session-cookie/README.pt-BR.md)

## Questão 7

**Um erro inesperado acontece no seu serviço. O que o visitante recebe, e o que você guarda?**

Eles precisam de coisas diferentes, então recebem textos diferentes. O visitante precisa saber que falhou, se faz sentido tentar de novo, e como pedir ajuda. A equipe precisa da causa.

Suponha que uma empresa de ônibus vende passagens, e o pagamento quebra. O visitante recebe o status 500, uma frase curta e uma referência aleatória, como "não conseguimos terminar, seu cartão não foi cobrado, referência 7Q2F". A frase sobre o cartão precisa ser verdade, então eu só a escrevo se o código sabe disso. No log, com a mesma referência, eu guardo a exceção, o lugar no código, a rota e o número do pedido.

Eu nunca envio o texto da exceção, porque ele pode mostrar uma consulta, um caminho do servidor ou um valor de outra pessoa. Também não respondo 200 com um pedido de desculpas, porque outros programas acreditariam. E no log eu também tomo cuidado: o número do cartão não vai para lá.

**Rubrica**

- Separa o que o visitante precisa do que a equipe precisa.
- Liga os dois com uma referência que não se adivinha.
- Diz o que um texto de erro pode revelar.
- Usa o status certo, e deixa os segredos fora do log também.

**Aulas:** [Erros que falam demais](../../../modules/m02/errors-that-say-too-much/README.pt-BR.md), [Eventos que merecem alerta](../../../modules/m08/events-worth-an-alert/README.pt-BR.md)

## Questão 8

**"O site inteiro usa HTTPS, então os dados estão seguros." O que é verdade nessa frase, e o que falta?**

O que é verdade é sobre a estrada. O HTTPS esconde o conteúdo entre o navegador e o servidor, percebe se alguém o muda no caminho, e mostra que o servidor realmente responde por aquele nome. Na rede de um hotel, isso importa muito.

O que falta é sobre as duas pontas. O HTTPS não sabe quem é a pessoa nem o que ela pode ver. Pense em um site de condomínio, em que cada vizinho vê as contas. Se eu mudo o número do apartamento no endereço e vejo a conta de outro, essa requisição foi perfeitamente criptografada. O mesmo acontece com uma senha fácil de adivinhar, um script em um comentário, e um backup que alguém deixou aberto.

Há também o lado de dentro. Muitas vezes o HTTPS termina em um proxy, e dali a requisição segue sem ele, então eu pergunto onde ele termina. Então a minha frase seria: "ninguém no caminho lê ou muda os dados", e depois eu perguntaria sobre o resto.

**Rubrica**

- Diz o que o HTTPS dá: sigilo, integridade e a identidade do servidor.
- Dá uma falha que passa dentro de uma requisição criptografada.
- Pergunta onde a criptografia termina.
- Corrige a frase sem chamar o HTTPS de inútil.

**Aulas:** [Conferir o outro lado](../../../modules/m06/checking-the-other-side/README.pt-BR.md), [Fronteiras de confiança](../../../modules/m01/trust-boundaries/README.pt-BR.md)

## Questão 9

**Um produto novo precisa de um login. Como você escolhe entre uma sessão no servidor e um JWT?**

Eu começo com uma pergunta: com que rapidez precisamos conseguir encerrar um login? Com uma sessão, o navegador tem um número aleatório e os fatos ficam comigo. Eu apago a linha, e ela termina agora. Com um JWT, os fatos viajam no token, e qualquer serviço com a chave pode conferi-los sozinho. Isso é útil, e também significa que ninguém me pergunta de novo até ele expirar.

Para um site de cursos, com páginas e um banco, eu escolho a sessão. A consulta custa pouco, e "sair de todos os aparelhos" é um comando.

Para um aplicativo em que seis serviços recebem a pessoa, eu posso usar um JWT de cinco ou dez minutos entre eles, com o algoritmo, o emissor, a audiência e a data conferidos. Algo com estado fica atrás dele, para renovar ou recusar. Se a equipe quer uma lista de tokens cancelados consultada em cada requisição, eu digo que construímos uma sessão de novo, com mais peças.

**Rubrica**

- Compara onde os fatos vivem e quem pode conferi-los.
- Usa o fim de um login como critério.
- Decide para um caso concreto, e diz o que mudaria a decisão.
- Cita as conferências ou os custos de um JWT.

**Aulas:** [Erros comuns com JWT](../../../modules/m03/mistakes-with-jwt/README.pt-BR.md), [Encerrar uma sessão](../../../modules/m03/ending-a-session/README.pt-BR.md)

## Questão 10

**Um chat mostra uma prévia de qualquer link que uma pessoa envia, e o servidor abre o link. O que preocupa você, e o que você faz?**

A pessoa escolhe o endereço e o meu servidor faz a visita, de dentro da nossa rede. Isto é SSRF. Um link para um painel interno, ou para o endereço em que uma nuvem guarda as credenciais da máquina, apareceria como uma bela prévia.

Uma lista de endereços ruins não resolve. O mesmo lugar tem muitas grafias, um nome inofensivo pode apontar para um número interno, uma página boa pode redirecionar, e a resposta do DNS pode mudar entre a minha conferência e a minha chamada. Quando os destinos são conhecidos, eu uso uma lista curta dos permitidos. Um chat não consegue fazer isso, porque qualquer site público é válido.

Então aqui eu coloco esse visitante em um lugar separado. Um serviço pequeno, em uma rede que não alcança nada interno, sem credenciais. Nele, eu resolvo o nome, aceito só números públicos, chamo o número que conferi, e repito isso em cada redirecionamento. Também limito tempo, tamanho e tipo, e devolvo só o título e uma imagem.

**Rubrica**

- Explica que o servidor vai aonde a pessoa não consegue.
- Dá dois motivos para uma lista de endereços ruins falhar.
- Escolhe uma lista de endereços permitidos quando é possível, e diz por que aqui não é.
- Isola a rede, e limita redirecionamentos, tempo e tamanho.

**Aulas:** [Endereços vindos de visitantes](../../../modules/m07/addresses-from-visitors/README.pt-BR.md), [Um cliente externo seguro](../../../modules/m07/a-safe-outgoing-client/README.pt-BR.md)

## Questão 11

**O que uma Content Security Policy resolve, e o que ela deixa aberto?**

Ela é uma segunda defesa contra scripts que entram em uma página. A primeira é escrever cada texto na forma certa para o seu lugar. A política é para o dia em que alguém esquece. Ela diz ao navegador quais scripts podem rodar, então um script inserido aparece na página e não faz nada.

Ela só funciona bem se for estrita. Em um site de notícias, eu usaria um nonce, novo em cada resposta, nos nossos próprios scripts. Se a política tem `'unsafe-inline'` sem um nonce ou um hash, o script inserido também roda, e o cabeçalho é quase só decoração.

Ela deixa muita coisa aberta. Um texto inserido sem script ainda pode mentir para o leitor, por exemplo com um aviso falso e um link. E ela não faz nada no servidor: nem pela injeção em SQL, nem pela permissão. O custo está nas páginas antigas e nos scripts de parceiros, então eu começo no modo que só relata, leio o que quebraria, e depois a ligo.

**Rubrica**

- Apresenta-a como uma segunda defesa, depois do escape.
- Diz o que torna uma política fraca.
- Dá duas coisas que ela não resolve.
- Tem um plano para ligá-la sem quebrar as páginas.

**Aulas:** [Política de conteúdo (CSP)](../../../modules/m05/content-security-policy/README.pt-BR.md), [Scripts em um comentário](../../../modules/m05/scripts-in-a-comment/README.pt-BR.md)

## Questão 12

**Como você limita tentativas de senha sem deixar um atacante trancar as pessoas fora das próprias contas?**

O limite precisa custar mais ao atacante do que ao dono. Uma trava depois de cinco senhas erradas faz o contrário: qualquer pessoa que sabe o meu nome pode fechar a minha conta toda manhã.

Para um site que vende ingressos de shows, eu combino alguns contadores. Por nome e endereço juntos, um limite pequeno para uma máquina contra uma pessoa, e o dono ainda entra de casa. Só por endereço, um limite bem mais alto, porque uma universidade pode dividir um. Só por nome, eu não fecho a porta. Eu deixo as próximas tentativas mais lentas, ou peço mais uma prova, e aviso o dono. Um aparelho que já entrou corretamente tem o próprio contador, então o dono quase nunca nota um ataque.

Nenhum limite para alguém com mil endereços e uma tentativa para cada nome. Para isso, eu olho o total de recusas, recuso as senhas vazadas, e ofereço um segundo fator. Os números dependem do público, então eu começaria medindo quantas vezes as pessoas honestas erram.

**Rubrica**

- Explica como uma trava por nome ajuda o atacante.
- Combina contadores, e diz o que cada um impede.
- Cita um ataque que os limites não veem, e outra medida.
- Diz que os números dependem do caso e precisam de uma medição.

**Aulas:** [Limitar tentativas de senha](../../../modules/m03/limiting-password-guesses/README.pt-BR.md), [Limites para o trabalho caro](../../../modules/m07/limits-on-expensive-work/README.pt-BR.md)

## Questão 13

**Quais fatos você escreve em um log de segurança, e quais deixa fora dele?**

Eu penso na pessoa que vai lê-lo, à noite, com uma pergunta: o que aconteceu com esta conta? Então cada evento tem a hora com o fuso, a ação, quem fez, a origem, o objeto, e se foi aceito ou recusado. Em um banco de sangue, isso significa "a conta 82 abriu a ficha do doador 510, recusado, deste endereço". Eu escrevo as mudanças de permissão, as exportações e os logins, não cada página que abre.

Eu deixo fora tudo o que abre uma porta: senhas, mesmo erradas, tokens de sessão, códigos, e endereços completos com um token dentro. Também deixo fora o que o leitor não precisa.

O vazamento comum é uma linha que copia a requisição inteira "por um tempo". Então eu escolho os campos, em vez de esconder os ruins.

Um log também é um depósito de dados pessoais. Precisa de poucos leitores, de uma data para ser apagado, e de uma cópia que o serviço atacado não consiga mudar. Quanto tempo depende da lei e de quão tarde costumamos perceber.

**Rubrica**

- Lista os fatos que respondem quem, o quê, quando, de onde e o resultado.
- Deixa os segredos fora, inclusive senhas erradas e tokens em endereços.
- Escolhe campos em vez de copiar a requisição.
- Fala de leitores, proteção e um fim para o log.

**Aulas:** [Eventos que merecem alerta](../../../modules/m08/events-worth-an-alert/README.pt-BR.md), [Guardar menos dados pessoais](../../../modules/m06/keeping-less-personal-data/README.pt-BR.md)

## Questão 14

**O scanner de código do seu projeto mostra zero achados. O que você conclui, e o que faz depois?**

Eu concluo que nenhuma das formas que essa ferramenta conhece aparece nos arquivos que ela leu. É uma boa notícia, e pequena. Primeiro eu confiro se ela realmente rodou: quais pastas, quais linguagens, quais regras, e quantas linhas alguém silenciou.

Depois eu penso no que ela não consegue saber. Em um sistema de férias, uma pessoa não pode aprovar o próprio pedido. Essa é uma regra da empresa, e o código sem ela parece perfeitamente normal. O scanner também não vê uma permissão que falta, um passo fora de ordem, uma configuração errada em produção, ou uma falha no modo como dois serviços confiam um no outro.

Então eu gasto ali o tempo das pessoas. Listo as rotas e pergunto de cada uma quem pode usá-la, e em quais registros. Escrevo testes com duas pessoas do mesmo papel. Leio as partes que lidam com login, dinheiro e arquivos. O scanner fica no pipeline, porque nunca se cansa dos erros simples.

**Rubrica**

- Limita a conclusão às regras e aos arquivos da ferramenta.
- Confere se a ferramenta realmente rodou e o que foi silenciado.
- Dá um exemplo de regra do negócio que ela não consegue ver.
- Diz onde usar o tempo das pessoas, e mantém a ferramenta.

**Aulas:** [Ferramentas que leem código](../../../modules/m08/tools-that-read-code/README.pt-BR.md), [Revisar o controle de acesso](../../../modules/m04/reviewing-access-control/README.pt-BR.md)

## Questão 15

**O front-end mostra um erro de CORS, e um colega quer aceitar toda origem para o trabalho continuar. O que você diz?**

Primeiro eu pergunto o que o serviço tem e como ele conhece a pessoa. CORS não fecha um servidor. Ele abre para outras páginas o que o navegador mantém fechado por padrão, então a questão é quais páginas podem ler essas respostas.

Se é uma tabela pública de feriados, sem login, `*` está certo e eu digo sim. Se é o serviço de salários com um cookie, aceitar qualquer origem e também credenciais significa que qualquer página que um funcionário visita pode ler os salários com a sessão dele. O navegador recusa `*` junto com credenciais, e então as pessoas escrevem código que copia o `Origin` da requisição para a resposta. É o mesmo buraco, sem o aviso.

O que eu proponho leva cinco minutos: uma lista com as origens exatas, uma para produção e, só na configuração de desenvolvimento, o endereço local do front-end. E eu diria que isso não protege contra formulários de outros sites, nem contra programas que não são navegadores.

**Rubrica**

- Diz que o CORS abre a leitura, e não protege o servidor.
- Decide pelos dados e pelo uso de cookies.
- Reconhece o perigo de copiar `Origin` para a resposta.
- Oferece uma solução rápida e exata para o colega.

**Aulas:** [CORS sem brechas](../../../modules/m05/cors-without-holes/README.pt-BR.md), [No que o navegador confia](../../../modules/m05/what-the-browser-trusts/README.pt-BR.md)

## Questão 16

**Como você garante que ninguém esqueça a conferência de permissão na próxima rota de uma API com cem rotas?**

Eu não conto com a memória. Eu mudo o que acontece quando alguém esquece: uma rota sem regra precisa recusar, em vez de abrir.

Em um serviço de aluguéis, eu colocaria uma conferência antes de toda rota, que lê a regra declarada para ela. Sem regra, a resposta é uma recusa e uma mensagem clara no log.

Depois um teste lê a lista de rotas da aplicação e a compara com uma tabela de respostas esperadas para cada papel. Uma rota nova sem uma linha faz o teste falhar, e a revisão mostra a linha que alguém escreveu. Essa tabela precisa vir das regras do negócio, não de uma cópia do que o serviço responde hoje.

Isso cobre quem pode usar a rota. Não cobre de quem é o registro. Para isso, eu dou às rotas só funções que já recebem a pessoa, e testo com dois clientes. Para cem rotas antigas, eu começaria avisando sem recusar, e fecharia grupo por grupo.

**Rubrica**

- Muda o padrão, para que esquecer signifique recusar.
- Tem um teste que encontra uma rota sem regra.
- Separa a regra da rota do dono do registro.
- Tem um jeito de chegar às rotas antigas sem parar o serviço.

**Aulas:** [Testar cada papel](../../../modules/m04/testing-every-role/README.pt-BR.md), [Um só lugar para decidir](../../../modules/m04/one-place-to-decide/README.pt-BR.md)

## Questão 17

**Um pacote que você usa tem uma falha crítica, mas o seu código nunca chama a parte afetada. O que você faz?**

"Nunca chama" é uma afirmação, então eu peço primeiro a prova dela. Leio o aviso para saber qual função é afetada e de que entrada ela precisa. Depois procuro no nosso código, e também nos outros pacotes, porque um deles pode chamá-la por nós. Por exemplo, uma falha no leitor de imagens TIFF: nós só aceitamos PNG, mas a biblioteca escolhe o leitor pela nossa configuração ou pelo conteúdo do arquivo? Essa diferença decide tudo, então eu experimento com um arquivo inofensivo.

Se é alcançável, é uma correção urgente. Se não é, eu baixo a urgência e não encerro o assunto. A atualização entra no trabalho normal da semana, porque uma mudança pequena hoje é mais barata do que uma grande no dia em que alguém começa a usar aquela parte. Se a atualização quebra algo, eu escrevo por que não somos afetados, quem conferiu, e uma data para olhar de novo. Um teste que falha se TIFF for aceito mantém o motivo verdadeiro.

**Rubrica**

- Pede evidência do alcance, inclusive chamadas feitas por outros pacotes.
- Baixa a urgência sem encerrar o assunto.
- Registra o motivo, o responsável e uma data para olhar de novo.
- Pesa o custo de atualizar agora contra o de atualizar depois.

**Aulas:** [Pacotes de que você depende](../../../modules/m08/packages-you-depend-on/README.pt-BR.md), [Uma lista de componentes](../../../modules/m08/a-list-of-components/README.pt-BR.md)

## Questão 18

**Uma pessoa desconhecida escreve que encontrou uma falha séria no seu produto. Como você conduz os próximos dias?**

No mesmo dia, uma pessoa responde: obrigado, recebemos, esta é a referência, e vamos escrever de novo em certa data. O silêncio é o que transforma quem ajuda em uma publicação aberta.

Depois alguém técnico repete o caso em um ambiente de teste. Suponha que o relato diz que o aplicativo de uma academia mostra o plano de qualquer membro. Se é verdade, eu meço o alcance, procuro nos logs outros que fizeram o mesmo, e decido pelo risco se fechamos a função até a correção. Isso é separado da conversa, então a correção não espera por ela.

A pessoa recebe a verdade em cada etapa: confirmado ou não, uma data para a correção, um pedido para esperar antes de publicar, e no fim um teste da correção e o crédito, se ela quiser. Se dados de membros foram vistos, o jurídico e a direção entram cedo, porque pode haver um dever de avisar.

E depois de tudo, eu procuro a mesma falha em outros lugares.

**Rubrica**

- Responde rápido, com respeito e com uma data.
- Confirma a falha com segurança, e procura uso passado nos logs.
- Decide a contenção pelo risco, separada da conversa.
- Combina a publicação e o crédito, e chama o jurídico quando dados foram vistos.

**Aulas:** [Receber o aviso de uma falha](../../../modules/m08/receiving-a-report/README.pt-BR.md), [Permissão e limites](../../../modules/m00/permission-and-limits/README.pt-BR.md)

## Questão 19

**Quando uma segunda conferência é uma boa defesa em profundidade, e quando é só a mesma regra escrita duas vezes?**

Eu faço uma pergunta: qual erro faria as duas falharem juntas? Se a resposta é "o mesmo", é uma cópia. Se elas falham por motivos diferentes, é profundidade.

Em um sistema de notas fiscais, imagine que a rota, o serviço e a consulta têm, cada um, um `if` que diz qual contador vê qual empresa. Três cópias de uma ideia. Quando a regra muda, alguém atualiza duas, e agora há uma diferença que ninguém sabe explicar.

Eu escreveria a regra uma vez, perto dos dados. Para a profundidade, acrescento coisas de outra natureza: o usuário do banco que atende a página não pode apagar notas, a exportação tem um limite de linhas, e um alerta toca quando uma conta abre duzentas empresas. Nenhuma delas conhece a regra do contador. Elas só deixam a falha dela menor ou visível.

Cada camada também custa leitura e manutenção, então eu pergunto o que ela teria impedido em um caso real. Para um risco baixo, uma boa conferência com um teste basta.

**Rubrica**

- Usa a falha independente como critério.
- Mostra como cópias de uma regra ficam diferentes com o tempo.
- Dá camadas de outra natureza: menos poder, limites ou alertas.
- Pesa o custo de cada camada contra o risco.

**Aulas:** [Um só lugar para decidir](../../../modules/m04/one-place-to-decide/README.pt-BR.md), [Política de conteúdo (CSP)](../../../modules/m05/content-security-policy/README.pt-BR.md)

## Questão 20

**O serviço que decide as permissões está fora do ar. Os outros serviços recusam todo mundo ou deixam todo mundo passar?**

O meu padrão é recusar, e eu decido isso ação por ação, junto com o negócio, antes de esse dia chegar. Um sistema que abre quando a conferência falha dá ao atacante um objetivo: fazer a conferência falhar.

Mas recusar também machuca, e às vezes pessoas. Em um hospital, uma médica sem as alergias de um paciente é um perigo real. Ali eu desenharia um acesso de emergência: só leitura, para quem já tem um login válido, com um motivo digitado, um registro forte e uma revisão no dia seguinte. No mesmo hospital, mudar uma dose ou exportar uma lista ainda espera.

Os serviços podem guardar a última decisão por alguns minutos. O custo é que uma permissão retirada agora ainda funciona durante esse tempo, então o número precisa ser aceito por alguém.

Eu também confiro se a recusa é honesta: um 503 que diz "tente de novo", e não um 403, e um alerta que toca na hora. Depois eu desligo o serviço em um teste, porque é no código que ninguém executa que a porta se abre.

**Rubrica**

- Toma a recusa como padrão, e explica por quê.
- Separa as ações pelo dano de abrir e de fechar.
- Desenha uma exceção com limites, registro e revisão.
- Cita o custo de guardar decisões antigas, e testa a falha.

**Aulas:** [Falhar com segurança](../../../modules/m07/failing-safely/README.pt-BR.md), [Ordenar por risco](../../../modules/m01/ordering-by-risk/README.pt-BR.md)

## Questão 21

**Muitos clientes dividem um banco de dados. Onde você coloca a separação entre eles: no código, no banco ou em bancos separados?**

Eu os comparo por um acidente: alguém esquece o filtro do cliente. Com a regra em uma camada do código, o acidente é mais difícil, mas um relatório escrito direto em SQL passa ao lado dela. Com linhas protegidas pelo banco, o filtro esquecido não devolve nada. Com bancos separados, a consulta nem alcança os outros.

A regra no banco precisa da identidade do cliente em cada conexão, e as conexões são reusadas, então uma identidade que sobrou da última requisição é uma falha nova. No PostgreSQL, o dono da tabela normalmente passa por cima das políticas, então a aplicação usa outro usuário. Bancos separados multiplicam migrações, backups e preço.

Para um produto para lojas pequenas, eu começo com uma camada no código e um teste com dois clientes para cada função, e acrescento a proteção do banco nas tabelas que mais doem. Para poucos hospitais grandes, com contratos que pedem isso, eu separo. Backups, caches, busca e exportações precisam da mesma separação.

**Rubrica**

- Compara as opções pelo que acontece quando alguém erra.
- Cita um custo real ou uma armadilha de cada opção.
- Escolhe para um caso concreto, com o risco e o número de clientes.
- Lembra das cópias fora do banco.

**Aulas:** [Separar as empresas](../../../modules/m04/separating-companies/README.pt-BR.md), [Testar cada papel](../../../modules/m04/testing-every-role/README.pt-BR.md)

## Questão 22

**A direção pergunta como você sabe que a segurança do produto está melhorando. Quais medidas você mostra, e quais recusa?**

Eu começo dizendo que nenhum número mostra que um produto é seguro. Números mostram se reagimos bem e se repetimos os nossos erros, e isso já vale uma página.

Eu recuso a contagem de achados como meta. No meu exemplo, uma equipe que vende seguros ligou uma ferramenta nova e foi de 12 para 90. Nada piorou, nós só começamos a ver. Se eu prometo menos achados, o jeito fácil é olhar menos.

Eu mostro quatro coisas. O tempo entre saber de uma falha séria e ter a correção em produção. Quantas sérias passaram da data que aceitamos, com o nome de quem aceitou. Quais falhas voltaram, ou apareceram em outro lugar com a mesma causa. E quanto da parte crítica, como login, pagamento e documentos, tem um modelo de ameaças e testes de permissão que rodaram neste mês.

Com cada número vai uma decisão de que eu preciso, como duas semanas para o serviço antigo de documentos.

**Rubrica**

- Diz que nenhum número prova que o produto é seguro.
- Explica como uma contagem de achados pode enganar.
- Escolhe medidas de reação, repetição e cobertura da parte crítica.
- Liga cada medida a uma decisão.

**Aulas:** [Verificações de segurança no pipeline](../../../modules/m08/security-checks-in-the-pipeline/README.pt-BR.md), [Manter o modelo atualizado](../../../modules/m01/keeping-the-model-alive/README.pt-BR.md)

## Questão 23

**A equipe de produto quer guardar todo fato sobre os clientes para sempre, porque pode ser útil. Como você discute isso?**

Pergunto que pergunta eles querem responder, porque normalmente ela precisa de muito menos do que tudo. E trago o outro lado da conta: o que guardamos pode ser copiado, pedido por um tribunal, ou enviado à pessoa errada.

Em um aplicativo de bicicletas, eles queriam todas as rotas de cada pessoa, para sempre, para planejar estações novas. Uma rota mostra onde alguém mora e a que hora a casa está vazia. Para as estações, bastava guardar a contagem de viagens por área e hora, e a rota exata por trinta dias, para reclamações. Tirar o nome não basta aqui, porque o começo e o fim da viagem apontam para a pessoa.

Então eu proponho uma tabela: cada fato, o seu propósito, quem o lê, e quando termina. A exclusão é uma tarefa que roda e que nós testamos, e inclui as cópias em relatórios e backups. Alguns fatos precisam ficar, como notas fiscais, e ali eu pergunto ao jurídico, porque depende do país.

**Rubrica**

- Começa pela pergunta que os dados deveriam responder.
- Mostra o dano concreto de guardar, e oferece menos detalhe ou menos tempo.
- Diz por que tirar o nome pode não bastar.
- Torna a exclusão real, com cópias, testes e exceções legais.

**Aulas:** [Guardar menos dados pessoais](../../../modules/m06/keeping-less-personal-data/README.pt-BR.md), [O que vale proteger](../../../modules/m01/what-is-worth-protecting/README.pt-BR.md)

## Questão 24

**Uma empresa parceira precisa ler dados dos seus clientes por uma API. O que você decide antes de entregar a primeira chave?**

Eu trato o parceiro como alguém que pode ser invadido um dia, mesmo que eu confie nas pessoas. Então a pergunta é o que um atacante com aquela chave conseguiria, e com que rapidez poderíamos pará-lo.

Digamos que uma clínica de animais envia registros de vacinas a uma seguradora. Primeiro, os dados: só os animais segurados ali, só as vacinas, e não o endereço do dono. Esse limite vive do nosso lado, preso à chave. Depois, o cliente: alguém precisa concordar com esse compartilhamento, e sair da seguradora precisa encerrá-lo.

Então a própria chave. Uma para cada parceiro e cada ambiente, guardada por nós só como hash, com um jeito de ter duas ao mesmo tempo, para que a troca não pare o serviço. Nós experimentamos essa troca antes de precisar dela. Só leitura, com um limite de requisições e um alerta para um volume estranho.

E as pessoas: quem recebe a ligação à noite, dos dois lados, em quanto tempo eles nos avisam de um incidente, e o que apagam no fim do contrato.

**Rubrica**

- Começa pelo que uma chave roubada abriria.
- Limita os dados do próprio lado, por cliente e por campo.
- Planeja a vida da chave: uma para cada parceiro, uma troca sem parada, um fim.
- Inclui alertas, contatos e o que acontece no fim do contrato.

**Aulas:** [Trocar uma chave em uso](../../../modules/m06/changing-a-key-in-use/README.pt-BR.md), [Fronteiras de confiança](../../../modules/m01/trust-boundaries/README.pt-BR.md)

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../interviews/questions/README.pt-BR.md)
