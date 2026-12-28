# Changelog

[English](../../CHANGELOG.md) · [Português](CHANGELOG.pt-BR.md) · [Español](CHANGELOG.es.md)

## 1.0.0

[Notas da versão](../releases/v1.0.0.pt-BR.md)

A primeira versão tem o currículo completo em três idiomas, as sete etapas do Stockgate, as pastas de prática, os projetos, a referência, as avaliações, o contrato de integração e a identidade visual V1.

### Histórico do desenvolvimento

- Documentos básicos, um pequeno programa de exemplo com as defesas testadas e CI no Ubuntu e no Windows.
- Sprint 1: documentos de fundação, dez ADRs, o currículo planejado (12 módulos, 96 entradas) com o schema e o validador, o mapa de sobreposição e o Stockgate 0.1 com 22 falhas plantadas e um ataque para cada uma, que substitui o programa de exemplo.
- Sprint 2: M00 com sete aulas e respostas, e o verificador que o aluno usa na própria cópia do Stockgate: ele ataca a cópia e depois a usa de 13 jeitos normais. O CI o prova com nove exemplos de correção, certos e errados.
- Sprint 3: M01 Modelagem de ameaças, M02 Entradas e injeção e M03 Identidade e sessões, com 24 aulas e respostas. O Stockgate 0.2 e 0.3 corrige oito falhas e ganha busca ordenada, limites, sessões aleatórias e um segundo fator. O verificador é provado com 28 exemplos de correção.
- Sprint 4: M04 Controle de acesso, M05 Defesas do navegador e M06 Criptografia e segredos, com 22 aulas e respostas. O Stockgate 0.4 e 0.5 corrige sete falhas, decide todas as permissões em uma tabela, deixa os funcionários aprovarem um pedido e defende as páginas no navegador. O verificador é provado com 52 exemplos de correção.
- Sprint 5: M07 Arquivos e integrações e M08 Verificação e resposta, com 15 aulas e respostas, e M10 Referência de segurança, com 100 registros. O Stockgate 0.6 confere os documentos, chama só transportadoras conhecidas, exige avisos assinados e limita o trabalho caro. O Stockgate 1.0 fecha a última falha com um registro de segurança e alertas, e traz um pipeline de exemplo, uma página para avisos de falha e um plano para incidentes. O verificador é provado com 68 exemplos de correção.
- Sprint 6: M09 Projetos práticos, com oito projetos e soluções comentadas, e M11 Prática e entrevistas técnicas, com 36 quizzes, 12 desafios, 24 perguntas técnicas e três simulados de entrevista, todos com respostas. O `practice/exercise.py` inicia e confere os projetos e os desafios. O CI prova que cada resposta passa, que cada início não passa e que 126 defeitos plantados são recusados, e executa 16 quizzes.
- Sprint 7: uma revisão final do guia inteiro, o contrato de integração, a página de handoff e um consumidor de referência que recusa conteúdo alterado ou inseguro. Nenhuma aula precisou mudar.
- Sprint 8: a identidade visual, com um escudo com um sinal de certo em magenta, o README final nos três idiomas, a página do currículo completo e verificações que os comparam com os dados.
- Sprint 9: notas da versão nos três idiomas, com os números comparados com o currículo, e a versão no README. O `stockgate/portal.py` espera o portal de um jeito mais seguro ao iniciar. As aulas não mudaram.
