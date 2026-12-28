# Execução segura dos ataques

[English](0004-safe-execution.md) · [Português](0004-safe-execution.pt-BR.md) · [Español](0004-safe-execution.es.md)

**Estado:** proposta no PR de fundação e aceita só com o squash autorizado.

Este guia ensina defesa e mostra um ataque só para provar que uma falha é real e que a correção funciona. Todo ataque é pequeno, comentado, publicado com a correção e dirigido ao Stockgate na máquina do próprio aluno. O portal escuta em `127.0.0.1` e recusa qualquer outra máquina ou nome, em todas as etapas. Uma falha que poderia dar o controle da máquina do aluno fica em uma forma limitada: um template roda em uma sandbox, e um upload nunca grava fora da pasta dele. O guia não tem ferramenta de ataque em massa, evasão, alvo real nem malware. As primeiras aulas explicam a permissão: testar um sistema sem a permissão do dono pode ser crime.

Pessoas, empresas, senhas e chaves são inventadas e não protegem nada. Cada falha plantada é marcada no código com o ID dela. O CI executa só o código fixo versionado neste repositório, nunca código de aluno, com permissão só de leitura, e cada ataque tem uma pasta de dados descartável.

Mudanças passam por um ADR revisado, e as versões anteriores são mantidas.
