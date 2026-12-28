# Auditoria

[English](audit.md) · [Português](audit.pt-BR.md) · [Español](audit.es.md)

## Sprint 1

Conferido localmente em 28/12/2026 no Linux:

- O validador da fundação, o validador do currículo e os testes unitários passam, só com a biblioteca padrão.
- O Stockgate 0.1 passa nos 36 testes dele, e os 22 ataques funcionam contra ele, cada um com uma cópia nova do portal.
- Todo link do mapa de sobreposição leva a um arquivo que existe na release publicada, nos três idiomas.

Os ataques falam HTTP diretamente: nenhum navegador foi usado neste sprint. Ainda não existe correção, então nada aqui prova que um ataque é barrado.

Repositório conferido por leitura em 28/12/2026: público, MIT, `main` em `458f0fd`. O ruleset `main protection` (30489966) está ativo e exige os quatro checks em modo estrito.

Este registro não verifica: os runners do GitHub e o Codex Review. A evidência deles fica no PR.

## Sprint 2

O Sprint 1 foi encerrado em 28/12/2026: o PR 2 entrou por squash como `3f0d284`, com os quatro checks obrigatórios verdes na `main`.

Conferido localmente em 28/12/2026 no Linux:

- Os comandos do M00 foram executados em uma pasta separada, como um aluno faz, e as saídas mostradas vêm deles. O código das duas últimas aulas foi extraído dos arquivos publicados e executado.
- O verificador dá a resposta exata esperada nos nove exemplos de correção. Ele aceita uma correção errada que a última aula mostra de propósito, para ensinar o limite de um verificador.
- O comentário com `<b>` foi aberto no Chromium, e a palavra aparece em negrito.

Não verificado: a instalação do Python, que foi lida na documentação oficial, e os comandos PowerShell, que não foram executados.

## Sprint 3

O Sprint 2 foi encerrado em 28/12/2026: o PR 3 entrou por squash como `5747c88`, com os quatro checks obrigatórios verdes na `main`.

Conferido localmente em 28/12/2026 no Linux:

- O código do M02 e do M03 foi extraído das aulas publicadas em inglês e aplicado em uma pasta só, do fim do M00 ao fim do M03. Os testes que provam uma falha falharam antes da correção e passaram depois dela. O verificador aceitou os dois módulos.
- O modelo de ameaças do M01 foi escrito a partir do comportamento e do código da etapa 0.1. Seus dois diagramas foram desenhados com o Mermaid no Chromium, e não no GitHub.
- O comportamento do cookie de sessão foi visto no Chromium 159, em um endereço local sem HTTPS.
- Um defeito do Stockgate foi encontrado e corrigido nas três etapas: a resposta saía antes de os dados serem salvos, então a requisição seguinte ainda podia ver os dados antigos.

Limites conhecidos da etapa 0.3, que as aulas explicam: uma senha tentada contra muitos nomes passa, o segundo fator não tem recuperação, o segredo dele fica guardado como texto puro e as sessões vencidas continuam na tabela.

Não verificado: os comandos PowerShell, que não foram executados, e o segundo fator com um aplicativo de celular de verdade.

## Sprint 4

O Sprint 3 foi encerrado em 28/12/2026: o PR 4 entrou por squash como `1282ea9`, com os quatro checks obrigatórios verdes na `main`.

Conferido localmente em 28/12/2026 no Linux:

- O código do M04, M05 e M06 foi extraído das aulas publicadas em inglês e aplicado em uma pasta só, do fim do M03 ao fim do M06, com um banco que já tinha dados. Os testes que provam uma falha falharam antes da correção e passaram depois dela. O verificador aceitou do M02 ao M06 no final.
- Os ataques do M05 foram feitos no Chromium 159, entre duas portas da mesma máquina: o script em um comentário, o formulário de outro site e a página dentro de outra página. Funcionaram antes da correção e pararam depois dela.
- O ataque às senhas guardadas agora também tenta o sal que fica junto de cada hash, porque um hash rápido com sal passava antes.

Limites conhecidos da etapa 0.5, que as aulas explicam: as senhas têm um hash rápido, a chave do feed está no código, e sessões e cartas antigas ficam no banco. O M06 corrige os três na cópia do aluno. A etapa 0.6 pronta chega no Sprint 5, junto com o M07.

Não verificado: os comandos PowerShell, que não foram executados, e outros navegadores.

## Sprint 5

O Sprint 4 foi encerrado em 28/12/2026: o PR 5 entrou por squash como `e26a487`, com os quatro checks obrigatórios verdes na `main`.

Conferido localmente em 28/12/2026 no Linux:

- O código do M07 e M08 foi extraído das aulas publicadas em inglês e aplicado em uma pasta só, do fim do M06 ao fim do M08, com um banco e documentos de uma etapa anterior. Os documentos mudaram de lugar sem perda. Os testes das etapas prontas passaram ali, e o verificador atacou as 22 falhas e não encontrou problema.
- O cliente de saída foi testado com dois servidores locais com certificados próprios: aceitou o nome certo e recusou o certificado de outro nome.
- Os comandos do pipeline de exemplo foram executados um a um, e o zizmor leu o arquivo sem nenhum achado. Neste dia o pip-audit não conhecia falha nos pacotes fixados, e essa resposta pode mudar.
- Todas as páginas oficiais da referência foram abertas. Os exemplos dela vêm do Stockgate ou dizem que são inventados.
- Quatro ataques ficaram mais fortes: um caminho completo e a barra do Windows, um desenho com script, outros nomes da mesma máquina e um log que guarda a senha tentada.

Limites conhecidos da etapa 1.0, que as aulas explicam: um documento não passa por antivírus, uma mudança de preço ou de perfil não deixa evento, um endereço ainda pode tentar muitos nomes, e ninguém lê os alertas se uma pessoa ou um agendamento não os executar.

Não verificado: os comandos PowerShell, que não foram executados, e o pipeline de exemplo no GitHub.

## Sprint 6

O Sprint 5 foi encerrado em 28/12/2026: o PR 6 entrou por squash como `f48f175`, com os quatro checks obrigatórios verdes na `main`.

Conferido localmente em 28/12/2026 no Linux:

- Os testes fixos aceitam as 20 respostas dos projetos e desafios, e recusam os 20 inícios e os 126 defeitos plantados, cada um com exatamente os testes esperados. O CI repete tudo no Ubuntu, e as respostas e os inícios no Windows.
- Onde o início tem uma falha, ela também foi tentada à mão contra o serviço em execução, antes e depois da correção. As saídas mostradas nas soluções vêm dessas execuções. O projeto dos comentários foi aberto no Chromium.
- Os testes de requisições simultâneas decidem a ordem eles mesmos. Cada um foi executado pelo menos 20 vezes, com o mesmo resultado.
- As respostas de 16 quizzes são provadas pela execução, e o CI repete isso nos dois sistemas. As outras foram revisadas por leitura, algumas com a documentação.
- As pessoas, as empresas, os logs e os endereços são inventados. Todo ataque fica na máquina do aluno.

Não verificado: os projetos e desafios em uma máquina Windows, passo a passo como um aluno; lá o CI executa só os testes deles. Nenhum arquivo CSV foi aberto em uma planilha de verdade. Nenhuma outra pessoa fez um projeto do início ao fim, e nenhuma pessoa externa revisou as respostas-modelo. As horas de cada projeto são estimativas. Passar no verificador não prova que um serviço é seguro: cada página diz o que o verificador não vê.

## Sprint 7

O Sprint 6 foi encerrado em 28/12/2026: o PR 7 entrou por squash como `7d9f286`. Os quatro checks obrigatórios estão verdes na `main`.

Conferido localmente em 28/12/2026 no Linux:

- Lidos em português: as aulas e respostas do M00 ao M08 e a referência. Exemplos longos de código foram cortados nesta leitura, porque os verificadores e as execuções dos sprints anteriores os cobrem. Lidos em inglês, durante o Sprint 6: os projetos, quizzes, desafios, perguntas e entrevistas simuladas. Lidos por amostra: duas aulas com as respostas do M02 e do M05 e uma do M08, as perguntas, um projeto e uma página da referência em espanhol, e duas aulas com as respostas do M04 e do M07 em inglês. Nenhum erro que precise de correção foi encontrado.
- Uma comparação das 142 páginas que existem em três idiomas encontrou o mesmo código, os mesmos títulos, listas e tabelas. As 2 diferenças que restam são um nome de exemplo traduzido, em um registro de decisão.
- Os 81 arquivos de outros guias de estudo para os quais este guia aponta existem na tag publicada de cada guia.
- O consumidor de referência aceita os arquivos congelados desta versão e recusa cada caso inválido dos testes. Ele lê o conteúdo e nunca o executa.

Dois limites do Stockgate 1.0 ficam de propósito, e as aulas dizem isso: uma mudança de preço ou de perfil não deixa evento no log, e um endereço ainda pode tentar muitos nomes.

Não verificado: os links externos de documentação foram lidos nos sprints anteriores e não foram abertos de novo. Nenhum site usa o conteúdo ainda, então ninguém o viu lá. Nenhuma pessoa seguiu o guia do início ao fim, e podem restar erros nas páginas em espanhol e inglês que não foram relidas.

## Sprint 8

O Sprint 7 foi encerrado em 28/12/2026: o PR 8 entrou por squash como `d5bda17`, com os quatro checks obrigatórios verdes na `main`.

Conferido localmente em 28/12/2026 no Linux:

- O mantenedor escolheu o símbolo A, um escudo com um sinal de certo, e o magenta `#C026D3` em uma prancha com quatro símbolos e três cores.
- O magenta tem contraste de 4,03:1 com o fundo azul-marinho e de 4,30:1 com o claro, então serve para formas, não para texto pequeno. Em 24 pixels, o sinal de certo, o livro e o símbolo de código perdem detalhe.
- O nome do guia é longo, então o título do banner é um pouco menor que nos outros guias, e os badges de estudo dizem "Security".
- Os 27 badges compartilhados são iguais, byte a byte, aos do Learning Hub no commit registrado na proveniência.
- O README foi visto em uma simulação do GitHub, em larguras de computador e celular, claro e escuro. Os badges técnicos eram aproximações, porque o site deles não estava acessível dali.
- Os números dos badges técnicos vêm dos logs da execução na `main` que o README indica: 120 testes do repositório, 256 testes do Stockgate 1.0, 166 provas dos exercícios e 16 quizzes provados.
- O README não tem link para os guias de Docker, CI/CD e Backend Capstone, porque as versões 1.0.0 deles ainda não foram publicadas.

Este registro não verifica: o README no próprio GitHub, como cada site mostra a imagem de prévia, que o mantenedor envia nas configurações do GitHub, e o Windows e o Codex Review, que pertencem ao PR.

## Sprint 9

O Sprint 8 foi encerrado em 28/12/2026: o mantenedor aprovou a arte e o README, e o PR 9 entrou por squash como `e4d43fd`, com os quatro checks obrigatórios verdes na `main`.

Conferido em 28/12/2026:

- O README agora usa os números dessa execução na `main`: 131 testes do repositório, 256 testes do Stockgate 1.0, 166 provas dos exercícios e 16 quizzes provados.
- Os números das notas da versão são comparados com o currículo e as avaliações, e um teste prova que um número errado é encontrado.
- A descrição, o site, a licença MIT e os 20 tópicos do repositório correspondem ao conteúdo e não precisam mudar.
- A política de segurança não diz mais que não há release estável.
- Uma execução no Windows parou enquanto uma cópia do Stockgate iniciava: o programa que espera o portal leu o próprio pedido, porque o sistema deu a ele a porta que o portal ia usar. O `stockgate/portal.py` agora tenta de novo, e um teste repete o caso.
- Além desse arquivo e do teste dele, este sprint muda só a apresentação, as notas, os registros e as verificações deles. Os outros caminhos congelados são iguais aos de `e4d43fd`.

Este registro faz parte da versão, então foi escrito antes da tag. A tag, a release e a imagem de prévia são conferidas depois da publicação, fora deste arquivo.
