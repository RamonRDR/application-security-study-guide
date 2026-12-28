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
