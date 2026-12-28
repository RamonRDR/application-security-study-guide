# Simulado de entrevista Senior: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Etapa 1: Entregar com uma falha conhecida

Primeiro agradeço por trazerem isso hoje, porque quero que a próxima equipe faça o mesmo. Depois peço fatos, não opiniões. Como o link é feito? Se o número é 1, 2, 3, qualquer pessoa lê todos os resultados, e não há discussão. Se tem 256 bits aleatórios, o perigo é um link encaminhado, que fica em um histórico ou em um log. A página funciona sem o download? De quanto é a multa? Quanto tempo leva a correção de verdade?

Depois separo as opções, porque "entregar ou não" quase nunca é a única escolha. Um: entregar amanhã sem o download, e o hospital recebe o arquivo pelo caminho que usa hoje. Dois: entregar com uma proteção pequena que cabe em um dia, que é pedir o login no download, já que a página tem um. Três: entregar como está, com uma assinatura. Quatro: atrasar.

Eu defenderia a segunda se a equipe conseguir terminar hoje com dois testes: uma pessoa desconhecida é recusada, e o hospital certo ainda baixa. Se não conseguir, defendo a primeira. Um exame que uma pessoa desconhecida leu não volta atrás, e uma multa pode ser paga. Essa é a comparação que eu mostraria à direção.

Eu não aprovo a terceira, e também não cabe a mim aprovar. O risco é de quem responde pelo produto e pelos dados. Se essa pessoa quiser aceitar, escrevo uma página: o que pode acontecer, com quem, por quanto tempo, o que reduz, quem assina e a data em que termina. Com dados de saúde, quem responde por privacidade também lê. Pela minha experiência, a página muda a conversa, porque "na próxima sprint" não tem dono, e uma página tem.

Eu ficaria com a equipe nesta tarde. E na semana seguinte perguntaria, sem culpar ninguém, por que achamos isso um dia antes: provavelmente ninguém perguntou quem pode abrir aquele endereço quando a página foi desenhada.

**Rubrica**

- Pergunta os fatos que mudam o risco, como a forma de criar o link
- Encontra opções entre entregar tudo e atrasar tudo
- Toma uma posição, e compara uma perda que tem volta com uma que não tem
- Sabe quem pode aceitar o risco, e pede um nome, um motivo e uma data
- Agradece à equipe, e depois procura a causa no processo

## Etapa 2: Uma chave em um repositório público

Respondo no primeiro minuto: "Que bom que você me avisou logo. Ainda não está resolvido, e vamos resolver juntos. Por favor, não mexa mais no repositório por enquanto." Se essa pessoa for punida, a próxima chave fica escondida.

O arquivo continua no histórico, e ficou público por três dias. Trato a chave como conhecida por pessoas desconhecidas, sem esperar uma prova.

Abro um incidente com uma pessoa que anota os horários. Depois, duas perguntas: o que essa chave pode fazer, e quem a usa? Suponha que ela envia e também lê resultados, e que dois dos nossos serviços a usam. Em uma troca planejada, eu aceitaria as duas chaves por alguns dias. Aqui não, porque a antiga está nas mãos de qualquer um. Crio uma chave nova, coloco nos dois serviços e recuso a antiga, nessa ordem se levar minutos. Se levar horas, recuso a antiga primeiro. Hospitais vão esperar resultados, então falo com quem está de plantão no laboratório, e os resultados urgentes vão por telefone.

Ao mesmo tempo, alguém copia os logs do serviço desde terça, antes que alguma coisa os apague. Procuramos usos da chave vindos de endereços que não são nossos. Se uma pessoa desconhecida leu resultados, isso é um vazamento de dados de saúde. Os prazos legais podem já estar correndo, então quem responde por privacidade entra hoje, e não na segunda. Se os logs não mostram nada, digo "não vimos nenhum uso desde terça, e nossos logs têm estes campos", e não "ninguém usou".

Depois disso, procuramos outras: outros arquivos desse repositório, o histórico inteiro dele e o nosso próprio código, porque, se alguém tinha a chave em casa, ela provavelmente está em mais lugares. Só então discutimos o histórico do repositório. Reescrever é boa higiene, e nenhuma cópia volta.

Na semana seguinte, as causas. Por que uma pessoa tinha uma chave de produção em uma ferramenta pessoal? Provavelmente porque o ambiente de testes é difícil de usar. Minhas ações: uma chave para cada serviço só com o que ele precisa, de vida curta onde pudermos, uma chave de testes para quem desenvolve e uma busca por chaves antes de o código sair da máquina. Cada uma com responsável e data.

**Rubrica**

- Recusa a chave antes de qualquer trabalho com o histórico, e explica por que esta troca não tem dias de espera
- Pergunta o que a chave abre e quem depende dela, e cuida dos hospitais
- Guarda os logs, procura usos desde terça e não transforma silêncio em prova
- Chama no mesmo dia quem responde por dados pessoais
- Protege quem avisou, e termina com causas que têm responsável e data

## Etapa 3: Leia esta política

Leio `default` primeiro, porque ele decide tudo que as outras linhas não dizem. É `allow`. Então as listas dos papéis não limitam ninguém: quando `reception` escreve um resultado, nenhuma linha cita isso, e a resposta é sim. O papel `intern`, sem nenhuma linha, poderia fazer tudo amanhã. Este arquivo parece uma política, e hoje é um comentário.

Depois leio como se o padrão já fosse `deny`, para ver o que sobra. `support` lê tudo, também os resultados, e provavelmente só precisa das contas. `billing` lê resultados, e eu perguntaria por quê: para enviar uma cobrança, o nome do exame pode bastar. `doctor` lê e escreve resultados, e nada aqui diz de quais pacientes. Uma tabela de papéis não consegue dizer isso, então procuro essa verificação no código. `nightly-report` pode fazer qualquer coisa, a chave dele é compartilhada, então nenhum log diz quem a usou, e ela nunca expira. A exceção não tem o nome de quem aprovou nem um fim, e o motivo diz "temporary".

A ordem importa, porque `deny` amanhã às 9:00 pode parar um laboratório. Hoje: a equipe espera com `intern`, ou o cria depois da mudança. Coloco no serviço um registro que diz "com deny, isto seria recusado", com o papel e a ação e sem dados de pacientes. Se a chave do relatório foi compartilhada fora da equipe, eu a troco agora.

Nas próximas duas semanas, que devem incluir um fim de mês, leio esse registro com as pessoas que conhecem o trabalho e escrevo as linhas que realmente faltam. Nem toda linha que aparece é uma necessidade: algumas são o abuso que procuramos. Depois, `deny` no ambiente de testes, depois em um laboratório que concordou, com uma volta rápida, e depois em todos.

Em seguida conserto o resto: uma chave para o relatório só com o que ele lê e com um fim, a exceção removida ou assinada com uma data, e `support` com uma lista. E incluo um teste com uma tabela escrita à mão, papel por ação, que falha quando alguém muda `default` ou cria um papel sem decidir cada linha.

Enquanto o padrão ainda estiver aberto, eu fecharia o pior caso direto no código: só `doctor` escreve um resultado.

**Rubrica**

- Vê que `default` torna as listas inúteis, e diz o que `intern` poderia fazer
- Questiona a leitura ampla de `support`, o serviço que pode tudo e a exceção sem fim
- Percebe que um papel não diz de qual paciente, e procura essa verificação em outro lugar
- Vai para `deny` em etapas, observando antes e com um caminho de volta
- Termina com um teste independente do arquivo

## Etapa 4: Seis equipes, seis jeitos de verificar

Três equipes com o mesmo engano me dizem que o problema não é a atenção das pessoas. A nossa plataforma facilita o esquecimento. Então meu objetivo para os 90 dias é uma frase: para ler um resultado, quem desenvolve precisa dizer para qual hospital, e esquecer dá um erro, e não dados.

Nas duas primeiras semanas eu só meço. Com uma pessoa de cada equipe, listo os endereços que devolvem resultados, e escrevemos dois testes para cada um: outro hospital recebe 404, e o certo recebe seus dados. Isso me dá as portas abertas, que as equipes consertam na hora, e também a proteção para a mudança que vem depois.

Depois escolho a forma com as equipes, e levo duas opções. Uma é uma biblioteca pequena e comum que entrega resultados só por um objeto que conhece o hospital. É fácil de testar, e uma equipe ainda pode contorná-la com a própria consulta. A outra é uma regra no próprio banco, para cada linha. Ela também cobre a consulta esquecida, mas é mais difícil de entender quando algo vem vazio, e as tarefas da madrugada precisam de um caminho próprio. Para 90 dias, eu começaria pela biblioteca e usaria a regra do banco só na tabela de resultados, se um teste no primeiro mês mostrar que conseguimos operá-la.

Eu moveria duas equipes primeiro: a que tem mais tráfego e a que mais discorda de mim, porque as objeções dela vão melhorar o desenho. O código das outras fica, com os testes em volta. Para código novo, a pipeline recusa uma consulta direta à tabela de resultados fora da biblioteca. Para o antigo, mantém uma lista que só pode diminuir.

Deixo de fora: um serviço central de permissões, que seria um novo ponto capaz de parar todo mundo, uma reescrita do login e as outras tabelas. Digo isso à direção no primeiro dia, com o motivo.

No dia 90, mostro quantos endereços têm os dois testes, quantos passam pelo caminho comum e quais não passam, com responsável. Se não terminar, pelo menos as portas estão testadas e a lista existe. E alguém de cada equipe sabe manter isso, porque eu não devo ser a única pessoa.

**Rubrica**

- Procura a causa na plataforma, e não no cuidado das pessoas
- Encontra e fecha primeiro as portas abertas, com testes para os dois lados
- Compara pelo menos dois desenhos, com o custo de cada um
- Diz o que fica de fora, e avisa cedo
- Evita casos novos por padrão, e mostra um resultado que dá para contar

## Etapa 5: "Estamos melhorando?"

Começo pela parte honesta: "340 não responde à sua pergunta. Diz quanto uma ferramenta fala. Se ligarmos uma regra, vai para 600, e se a silenciarmos, para 100, e nos dois casos ninguém fica mais seguro."

Depois digo o que acredito que dá para responder: fechamos rápido o que importa, paramos de repetir os mesmos enganos, e perceberíamos um ataque? Para cada uma levo algo que conseguimos contar.

Para a primeira, o tempo desde o dia em que conhecemos uma falha com alcance até o conserto estar em uso, com o caso mais lento, e não só a média. Para a segunda, as causas das falhas do trimestre: se a verificação do hospital faltou três vezes no ano passado e nenhuma neste, essa é uma melhora que consigo explicar. Acrescento quantos endereços têm os testes de permissão, porque é um fato sobre o nosso código. Para a terceira, um exercício: duas vezes por ano, alguém ataca o nosso ambiente de testes com permissão, sem dizer o dia a quem está de plantão, e medimos quanto tempo leva até alguém olhar, e o que faz.

Eu também mostraria os riscos que aceitamos, com o nome e a data de cada um. Para a direção, essa é a página mais útil, porque as decisões ali são dela.

Tenho cuidado com metas. Se eu prometer menos achados, as pessoas vão fechá-los sem ler. Se uma equipe for julgada pelo número de incidentes, vai parar de contá-los. Nos primeiros trimestres, os relatos podem crescer porque as pessoas confiam mais em nós, então digo isso antes que aconteça.

Sobre os 340: eu usaria uma semana com as equipes, decidiria o que tem alcance, desligaria as regras que quase sempre erram e escreveria o motivo. Depois disso, um achado novo significa alguma coisa.

E termino com o que não sei: "Nenhum número prova que estamos seguros. Estes mostram se estamos aprendendo, e onde a próxima hora de trabalho vale mais."

**Rubrica**

- Explica por que o número de achados não responde à pergunta
- Escolhe poucas medidas, e cada uma responde a uma pergunta da direção
- Mostra os riscos aceitos, com responsável e data
- Diz como uma medida pode ser enganada ou pode calar as pessoas
- Tem um plano para os 340, e não promete que o sistema é seguro

**Aulas:** [Ordenar por risco](../../../../modules/m01/ordering-by-risk/README.pt-BR.md), [Um só lugar para decidir](../../../../modules/m04/one-place-to-decide/README.pt-BR.md), [Testar cada papel](../../../../modules/m04/testing-every-role/README.pt-BR.md), [Separar as empresas](../../../../modules/m04/separating-companies/README.pt-BR.md), [Trocar uma chave em uso](../../../../modules/m06/changing-a-key-in-use/README.pt-BR.md), [Um segredo no histórico](../../../../modules/m06/a-secret-in-the-history/README.pt-BR.md), [Falhar com segurança](../../../../modules/m07/failing-safely/README.pt-BR.md), [Verificações de segurança no pipeline](../../../../modules/m08/security-checks-in-the-pipeline/README.pt-BR.md), [Responder a um incidente](../../../../modules/m08/responding-to-an-incident/README.pt-BR.md)

---

[Guia](../../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../../interviews/mocks/senior/README.pt-BR.md)
