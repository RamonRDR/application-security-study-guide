# O Stockgate, as etapas e as falhas dele

[English](0005-stockgate-project.md) · [Português](0005-stockgate-project.pt-BR.md) · [Español](0005-stockgate-project.es.md)

**Estado:** proposta no PR de fundação e aceita só com o squash autorizado.

Um só projeto atravessa o guia inteiro: o Stockgate, o portal de fornecedores de uma empresa fictícia. Os fornecedores entram, veem os pedidos, comentam e enviam documentos. Ele tem sete etapas, de 0.1 a 0.6 e a 1.0. Cada uma é uma cópia completa na própria pasta, `stockgate/<etapa>`, que funciona e passa nos próprios testes. A etapa pronta é a solução dos módulos dela e o ponto de partida dos seguintes.

A etapa 0.1 tem todas as falhas plantadas abertas. O arquivo [flaws.json](../../stockgate/flaws.json) dá a cada falha um ID, o módulo que a ensina, a etapa que a corrige e a categoria dela no OWASP Top 10 de 2025. O arquivo [attacks.py](../../stockgate/attacks.py) tem um ataque para cada falha. A verificação executa todos os ataques contra todas as etapas: o ataque precisa funcionar enquanto a falha está aberta e precisa ser barrado depois da correção. Os testes de cada etapa provam que o portal continua fazendo o trabalho dele depois da correção.

As cópias repetem código de propósito, para o aluno ler uma pasta e não um histórico de remendos. A lista traz as falhas que o guia plantou. Ela não promete que o portal não tenha outra.

O Stockgate usa SQLite e páginas geradas no servidor, para tudo rodar igual no Linux e no Windows sem instalar um servidor e para as defesas do navegador terem páginas reais a proteger. Ele não copia os projetos de estoque dos outros guias.

Mudanças passam por um ADR revisado, e as versões anteriores são mantidas.
