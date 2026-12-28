# Limites de execução

[English](0008-runtime-boundaries.md) · [Português](0008-runtime-boundaries.pt-BR.md) · [Español](0008-runtime-boundaries.es.md)

**Estado:** proposta no PR de fundação e aceita só com o squash autorizado.

Toda aula pode ser lida sem instalar nada e mostra os comandos e os resultados em texto. A prática acontece na máquina do aluno, com Python e um navegador. Docker e servidor de banco não são necessários. Cada aula diz como o exemplo dela foi conferido: executado no CI, executado localmente ou só analisado. O resultado de uma ferramenta que consulta uma lista on-line de falhas conhecidas muda com o tempo, então a aula o mostra com data, e ele nunca é um check obrigatório.

Ataques a sistemas de outras pessoas, invasão de redes, malware, engenharia social, segurança de nuvem, Kubernetes, aplicativos móveis, certificações e serviços pagos estão fora do escopo. Passar em todas as verificações não torna um sistema seguro, e o guia diz isso. Não há simulador, execução hospedada, correção por IA nem entrevistador por IA.

Mudanças passam por um ADR revisado, e as versões anteriores são mantidas.
