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
