# Permissão e limites

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Decidir o que você pode testar, com a permissão de quem e onde parar

## Pré-requisitos

[O que é segurança de aplicações](../what-is-application-security/README.pt-BR.md).

## Conceitos

Testar a segurança de um sistema é a mesma ação que atacá-lo. O que faz a diferença é a permissão. Em muitos países, entrar em um sistema sem ela pode ser crime, mesmo que nada tenha sido danificado e mesmo que a intenção fosse ajudar. Esta aula não é orientação jurídica: a lei muda de um lugar para outro, e uma dúvida real é uma pergunta para um advogado.

Uma permissão que você pode usar responde a cinco perguntas, por escrito:

1. **Quem** dá? Só o dono do sistema pode. O seu gerente pode não ser o dono do servidor de um fornecedor.
2. **O que** pode ser testado? Endereços, contas e ambientes. O que não está na lista está fora.
3. **Como**? Por exemplo: nenhuma tentativa de derrubar o serviço, nenhuma mensagem para pessoas reais.
4. **Quando** começa e termina?
5. **A quem** você avisa, e como, quando encontra algo?

Algumas empresas publicam essas respostas para todos, em uma página chamada política de divulgação de vulnerabilidades ou em um programa de recompensas. Outras publicam um arquivo chamado `security.txt`, que diz como falar com elas. O arquivo sozinho não é uma permissão: [o padrão dele](https://datatracker.ietf.org/doc/html/rfc9116) diz isso, na seção "No Implied Permission for Testing". Leia a política e fique dentro dela.

A permissão também tem um fim dentro do teste. Pare quando tiver provado a falha. Um pedido de outra empresa prova que a porta está aberta. Os outros dez mil não provam nada a mais e são dados de pessoas reais na sua mão.

## Exemplos

Ana compra em uma loja virtual. O endereço do recibo dela termina com `/receipts/8120`. Ela se pergunta o que acontece com 8121.

| O que a Ana faz | Dentro do limite? |
|---|---|
| Abre o próprio recibo de novo | Sim. É dela, e é o uso normal da loja |
| Troca o número para 8121 "só para ver" | Não. Ninguém permitiu o teste, e o recibo é de outra pessoa |
| Conta à loja o que a preocupa, sem testar | Sim. Ela descreve o endereço e deixa o dono conferir |
| Instala uma cópia do mesmo programa na máquina dela e testa | Sim, se a licença do programa permitir. A cópia é dela |

## Resultados esperados

Repare que a segunda linha é o menor ataque possível: um dígito em um endereço, sem nenhuma ferramenta. O tamanho da ação não decide. Quem é o dono do sistema, e o que ele permitiu, decide.

Neste guia, as cinco respostas estão prontas. Você é o dono, o alvo é o Stockgate, o lugar é `127.0.0.1`, o prazo é agora, e quem recebe o aviso é você.

## Erros comuns

"Minha intenção era boa": o dono só vê uma pessoa desconhecida nos registros. "É o site da minha empresa": confira quem pode autorizar e peça por escrito. "Está na nuvem, e eu pago por ela": o provedor também tem regras para testes. "Peço permissão depois que achar algo": então o teste sem permissão já aconteceu.

## Segurança

Se você já está diante de algo que não deveria ver, pare, não copie, não compartilhe e não procure mais. Anote a hora e o que você fez, e avise o dono pelo contato que ele publica. Não peça dinheiro em troca dos detalhes.

## Atividade guiada

Para cada situação, responda: você pode seguir? Se não, o que falta?

1. Um amigo diz: "tente invadir o meu site novo". O site usa um serviço de loja virtual que o seu amigo aluga.
2. Uma empresa tem uma política pública que permite testes em `shop.example`. Você achou um endereço interessante em `mail.example`, da mesma empresa.
3. Você tem uma permissão por escrito para o ambiente de teste, até sexta. Na sexta, você provou que um fornecedor consegue ler um pedido de outro. Seria fácil escrever um laço que salva todos, para o relatório.
4. Você quer executar os ataques deste guia contra a sua própria cópia do Stockgate, na sua máquina.

Depois, escreva a permissão que o seu amigo da primeira situação precisaria dar, com as cinco respostas. Compare com a [resposta](../answers/README.pt-BR.md#permissão-e-limites).

## Resumo

A permissão vem do dono, por escrito, antes do teste, e diz o quê, como, quando e a quem avisar. Sem ela, não teste: avise. Com ela, prove a falha com o mínimo possível e pare.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: O que é segurança de aplicações](../what-is-application-security/README.pt-BR.md) · [Próxima: O portal Stockgate](../the-stockgate-portal/README.pt-BR.md)
