# Auditoria

[English](audit.md) · [Português](audit.pt-BR.md) · [Español](audit.es.md)

## Sprint 1

Conferido localmente em 28/12/2026 no Linux:

- O validador da fundação, o validador do currículo e os testes unitários passam, só com a biblioteca padrão.
- O Stockgate 0.1 passa nos 27 testes dele, e os 22 ataques funcionam contra ele, cada um com uma cópia nova do portal.
- Todo link do mapa de sobreposição leva a um arquivo que existe na release publicada, nos três idiomas.

Os ataques falam HTTP diretamente: nenhum navegador foi usado neste sprint. Ainda não existe correção, então nada aqui prova que um ataque é barrado.

Repositório conferido por leitura em 28/12/2026: público, MIT, `main` em `458f0fd`. O ruleset `main protection` (30489966) está ativo e exige os quatro checks em modo estrito.

Este registro não verifica: os runners do GitHub e o Codex Review. A evidência deles fica no PR.
