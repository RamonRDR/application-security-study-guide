# Especificação

[English](specification.md) · [Português](specification.pt-BR.md) · [Español](specification.es.md)

Meta: v1.0.0, ID do guia `application-security-study-guide`, público sob a licença MIT. Ao concluir o guia, o aluno consegue provar uma falha de uma aplicação web com um teste, corrigir a causa, mostrar que o ataque parou e explicar o risco que resta.

## Escopo

- **Incluído:** modelagem de ameaças, injeção, sessões, recuperação de senha, segundo fator, controle de acesso, XSS, CSRF, criptografia aplicada, uploads, SSRF, webhooks, dependências, análise de código, logs de segurança e resposta a incidentes.
- **Fora:** ataques a sistemas de outras pessoas, invasão de redes, malware, engenharia social, segurança de nuvem, Kubernetes, aplicativos móveis, certificações, macOS e serviços pagos.

## Pré-requisitos

- **Necessário:** Python, SQL, HTTP, uma primeira API com FastAPI e testes automatizados, em nível básico.
- **Ajuda:** Git, containers, GitHub Actions e um projeto completo de backend.
- **Ferramentas:** Python 3.12, Git e um navegador atual. Cada aula também pode ser lida sem instalar nada.
- **Custo:** nenhum.

## Metas por senioridade

São metas de estudo, sem promessa de cargo ou certificação.

- **Junior:** reconhece as falhas comuns, escreve um teste que prova uma delas e a corrige.
- **Mid-level:** protege sessões, permissões, uploads e integrações e explica o que uma ferramenta não encontra.
- **Senior:** modela ameaças, ordena por risco, revisa um serviço herdado e conduz a resposta a um incidente.

## Etapas

Cada etapa funciona sozinha. Veja a [ADR-0005](../../adr/0005-stockgate-project.pt-BR.md).

| Etapa | Depois do | O que muda |
|---|---|---|
| 0.1 | M00 | O portal funciona, com todas as falhas plantadas abertas |
| 0.2 | M02 | Entradas, consultas, templates e mensagens de erro corrigidos |
| 0.3 | M03 | Login, sessões e recuperação de senha corrigidos |
| 0.4 | M04 | Permissões por pedido, função, campo e empresa |
| 0.5 | M05 | Páginas protegidas no navegador |
| 0.6 | M07 | Armazenamento de senhas, segredos, arquivos e integrações corrigidos |
| 1.0 | M08 | Log de segurança, verificações no pipeline e plano de resposta |

O M01 entrega o modelo de ameaças do portal e não muda o código.

## Currículo planejado

| ID | Módulo | Entradas |
|---|---|---:|
| M00 | Primeiros passos | 7 |
| M01 | Modelagem de ameaças | 8 |
| M02 | Entradas e injeção | 8 |
| M03 | Identidade e sessões | 8 |
| M04 | Controle de acesso | 8 |
| M05 | Defesas do navegador | 7 |
| M06 | Criptografia e segredos | 7 |
| M07 | Arquivos e integrações | 8 |
| M08 | Verificação e resposta | 7 |
| M09 | Projetos práticos | 8 |
| M10 | Referência de segurança | 12 |
| M11 | Prática e entrevistas técnicas | 8 |

Total: 96 entradas planejadas (68 aulas, 8 projetos, 12 categorias de referência, 8 capítulos de avaliação). O [manifesto](../../../curriculum/manifest.json) diz quais estão publicadas.

## Projetos

- Junior: Busca sem injeção. Provar e corrigir a injeção de SQL na busca de um catálogo pequeno.
- Junior: Pedidos só para o dono. Fazer cada rota de um serviço de pedidos conferir quem é o dono do pedido.
- Junior: Comentários sem scripts. Mostrar comentários como texto em todos os lugares de uma página e acrescentar uma política como segunda defesa.
- Mid-level: Serviço de recuperação de senha. Construir uma recuperação de senha que resiste a adivinhação, reuso e descoberta de nomes.
- Mid-level: Envio de documentos. Receber, guardar e entregar documentos sem confiar no nome, no tipo ou no tamanho deles.
- Mid-level: Receptor de webhook assinado. Receber avisos assinados, recusar os antigos e os repetidos e trocar a chave sem perder nenhum.
- Senior: Revisão de um serviço herdado. Revisar um serviço que você não escreveu, relatar as falhas por risco e corrigir as piores.
- Senior: Incidente, do alerta ao relatório. Reconstruir um ataque pelos logs, contê-lo, corrigir a falha e escrever o relatório.

Perfil Standard: 36 quizzes (12/12/12), 12 desafios (4/4/4), 24 perguntas técnicas (8/8/8), 8 projetos (3/3/2) e 3 simulados de entrevista (1/1/1; 30/45/60 minutos), na ordem Junior/Mid-level/Senior. São 75 registros de avaliação mais 8 projetos. Idiomas não multiplicam as contagens, e a dificuldade é registrada separadamente da senioridade recomendada.
