# Quiz Senior: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Questão 1

**Resposta:** D. Não usar a chave, anotar onde ela está e chamar o contato da permissão

A chave já é um achado da loja, que a publicou. O painel é de outra empresa, então até um único login é um teste sem permissão, e o dono veria uma pessoa desconhecida entrando. O contato do cliente pode trocar a chave hoje e falar com o fornecedor dele. Duas semanas na gaveta deixam a chave funcionando para a próxima pessoa que ler o script. Escrever à transportadora sem o cliente passa por cima de quem tem o contrato.

**Aulas:** [Permissão e limites](../../../modules/m00/permission-and-limits/README.pt-BR.md)

## Questão 2

**Resposta:** B. Um funcionário pede uma transferência, e o registro diz que foi o cliente

Até hoje, uma ação em uma conta vinha do dono ou de um ladrão com a senha. Agora há uma terceira pessoa que age com a sessão do cliente, e o registro não separa as duas. Então o modelo precisa de requisitos novos: a função só mostra e nunca muda, cada uso tem um motivo, e o registro guarda os dois nomes. As outras três ameaças são reais e já estavam no modelo antes dessa função.

**Aulas:** [Manter o modelo atualizado](../../../modules/m01/keeping-the-model-alive/README.pt-BR.md), [Encontrar ameaças com STRIDE](../../../modules/m01/finding-threats-with-stride/README.pt-BR.md)

## Questão 3

**Resposta:** Falso

Alguém aceita um risco pelos fatos que foram escritos ao lado dele. Aqui o motivo era "só dez funcionários chegam até ela", e em março isso deixou de ser verdade. A falha é a mesma, a facilidade mudou, e ninguém assinou o risco novo. A data é o último dia para olhar de novo, e não o único. Por isso o motivo vale mais do que o nível: ele diz qual mudança reabre a pergunta.

**Aulas:** [Ordenar por risco](../../../modules/m01/ordering-by-risk/README.pt-BR.md)

## Questão 4

**Resposta:** `refused admin`

A verificação olha um texto, e o fórum salva outro. A letra larga não é a comum, então o nome não está na lista e passa. Depois disso, `normalize` com `NFKC` a transforma na letra comum, e o nome reservado é criado. A ordem estava errada: leve o texto à forma final primeiro, confira exatamente essa forma e não mude mais nada. Uma coluna com `UNIQUE` na forma final é uma segunda defesa.

**Aulas:** [Validar na fronteira](../../../modules/m02/validating-at-the-border/README.pt-BR.md)

## Questão 5

**Resposta:** C. Tokens de poucos minutos, e uma consulta à conta antes de cada novo

Um token assinado repete o que era verdade quando foi feito, e ninguém consegue chamá-lo de volta. Com vida curta, a verdade antiga dura minutos, e o servidor de login olha a conta cada vez que entrega outro token. O custo é que alguns minutos permanecem e que o servidor de login é necessário o dia todo. Uma chave maior protege a assinatura, que aqui nunca foi falsa. Uma data escrita antes não conhece o futuro, e uma cópia do token não obedece a uma ordem ao navegador.

**Aulas:** [Erros comuns com JWT](../../../modules/m03/mistakes-with-jwt/README.pt-BR.md)

## Questão 6

**Resposta:** A. Que a pessoa também é editora do projeto que recebe a tarefa

A ação toca dois projetos, e a função pergunta por um. O número do destino vem do corpo, então um editor de qualquer projeto pequeno pode colocar tarefas no projeto de outra equipe. Sempre que uma requisição cita dois registros, cada um precisa da sua pergunta. Exigir o autor recusaria editores honestos. Um número aleatório é mais difícil de adivinhar e ainda não dá permissão. E o título é escapado quando uma página o mostra, não aqui.

**Aulas:** [Revisar o controle de acesso](../../../modules/m04/reviewing-access-control/README.pt-BR.md), [O pedido de outra pessoa](../../../modules/m04/the-order-of-someone-else/README.pt-BR.md)

## Questão 7

**Resposta:** `/reports/ /salaries`

Existe um só lugar para decidir, e o padrão dele é sim: `not rule` é verdadeiro para todo endereço que ninguém escreveu na tabela. Então a página que alguém esqueceu está aberta, e `/reports/`, a página protegida com outra grafia, também. Uma regra vazia deveria recusar. A tabela também deveria usar a rota que o framework escolheu, e não o texto que o visitante enviou. Assim, uma linha esquecida é notada pela primeira pessoa honesta, e não por um atacante.

**Aulas:** [Um só lugar para decidir](../../../modules/m04/one-place-to-decide/README.pt-BR.md), [Falhar com segurança](../../../modules/m07/failing-safely/README.pt-BR.md)

## Questão 8

**Resposta:** B. Um comentário agora pode trazer o nonce certo, e o script dele roda para os outros

Um nonce funciona porque ninguém o conhece antes de a página ser escrita. No cache, ele é aleatório uma vez e depois público por uma hora: qualquer pessoa abre a página, copia o valor e o escreve em um comentário, e o navegador aceita aquele script. O tamanho não importa quando dá para ler. Navegadores não lembram os nonces do passado, então nada para de funcionar e ninguém recebe um aviso. Crie o valor em cada resposta, ou permita o script como arquivo com `script-src 'self'`.

**Aulas:** [Política de conteúdo (CSP)](../../../modules/m05/content-security-policy/README.pt-BR.md)

## Questão 9

**Resposta:** D. Alguém leva para casa um disco antigo do servidor que foi para o lixo

A criptografia responde "quem pode ler o disco quando ele está longe da máquina?". Enquanto o servidor roda, o banco lê dados abertos e os entrega a quem pede por ele: uma consulta que um visitante mudou, ou um funcionário com login. Uma cópia feita pela aplicação é escrita depois que os dados foram abertos, então precisa da própria criptografia. A proteção vale a pena e não substitui nenhuma das outras.

**Aulas:** [Hash, assinatura ou cifra](../../../modules/m06/choosing-the-right-tool/README.pt-BR.md)

## Questão 10

**Resposta:** `wait pay`

Toda comparação de tamanho com `NaN` é falsa. A função pergunta "é grande demais?", recebe um não e trata isso como permissão. A regra foi escrita ao contrário: ela lista o que impede o pagamento, então um valor que ninguém imaginou passa. Faça a pergunta positiva, `0 < amount <= 500`, e `NaN` espera junto com os valores negativos. Melhor ainda, recuse na borda tudo que não for um número inteiro de centavos.

**Aulas:** [Falhar com segurança](../../../modules/m07/failing-safely/README.pt-BR.md), [Validar na fronteira](../../../modules/m02/validating-at-the-border/README.pt-BR.md)

## Questão 11

**Resposta:** C. Ler a largura e a altura, e recusar antes de abrir os pixels

O tamanho do arquivo é o que chega, e a memória depende do que sai: 900 milhões de pixels, com 4 bytes cada, são 3,6 GB. A largura e a altura estão nos primeiros bytes de um PNG, então o serviço pode multiplicá-las e recusar antes da parte cara. Um limite de 1 MB deixa a mesma imagem passar. O arquivo é um PNG de verdade, então os primeiros bytes estão certos. E reiniciar rápido dá ao atacante um botão que para o serviço de novo e de novo.

**Aulas:** [Arquivos compactados](../../../modules/m07/archives-and-their-contents/README.pt-BR.md), [Limites para o trabalho caro](../../../modules/m07/limits-on-expensive-work/README.pt-BR.md)

## Questão 12

**Resposta:** A. Nos últimos 30 dias não vimos nenhum acesso. Dos 45 dias anteriores não temos log e não podemos dizer

Ela separa o que foi conferido do que ninguém pode saber: 30 dias com log e 45 sem. O cliente pode então decidir, por exemplo, trocar uma senha. "Nada foi lido" transforma a falta de log em prova e desmorona quando alguém encontra uma cópia dos dados. "Tudo foi lido" também é uma afirmação sem prova. O silêncio até uma resposta final não ajuda, porque o log daqueles 45 dias nunca vai voltar. Antes de enviar, quem responde por isso na empresa lê o texto.

**Aulas:** [Responder a um incidente](../../../modules/m08/responding-to-an-incident/README.pt-BR.md), [Eventos que merecem alerta](../../../modules/m08/events-worth-an-alert/README.pt-BR.md)

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../quizzes/senior/README.pt-BR.md)
