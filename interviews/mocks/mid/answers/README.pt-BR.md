# Simulado de entrevista Mid-level: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Etapa 1: Modelo de ameaças no quadro

Duas perguntas primeiro: os vídeos mostram alunos, e alguns são crianças? Suponho que sim para as duas, e isso muda tudo, porque o ativo passa a ser a imagem e a voz de pessoas, e não a aula.

Desenho três pessoas do lado de fora: quem dá aula, com login, o aluno só com um link, e qualquer pessoa que receba esse link de alguém. Do lado de dentro ficam o nosso serviço, uma tabela de links e o lugar dos vídeos. A fronteira que me interessa é o link, porque ali ele é a única prova.

Então faço as seis perguntas ali. Alguém adivinha um link. Alguém encaminha para um grupo, e isso vai acontecer. Quem dá aula compartilha o vídeo de outra escola mudando um número na requisição. Um aluno guarda o arquivo depois que o link acabou. Alguém abre o mesmo vídeo mil vezes, e nós pagamos o tráfego. Uma escola pergunta quem viu, e não temos registro.

Meus três primeiros são o vídeo de outra escola, o link encaminhado e o link que ninguém consegue cancelar. O primeiro precisa só de um login e atinge todas as escolas. O segundo é provável, e não conseguimos impedir por completo, então digo isso às escolas em vez de esconder.

Meus requisitos: quem pede um link de um vídeo de outra escola recebe 404, e nenhum link é criado. Um link tem 256 bits aleatórios, só o hash dele é guardado, e ele acaba em 7 dias, um número para a escola decidir. Quem dá aula cancela um link, e o próximo pedido para abrir é recusado. A página não aparece em buscadores e não envia seu endereço a outros sites. E o uso normal: um aluno com um link bom vê o vídeo sem conta.

O que eu aceito, com a assinatura de quem responde pelo produto: uma pessoa que consegue ver um vídeo consegue gravar a tela. Para aulas com crianças, eu proporia contas no lugar de links.

**Rubrica**

- Pergunta quem aparece nos vídeos, e nomeia o ativo antes dos ataques
- Desenha as pessoas, os lugares de dados e a fronteira onde o link é a única prova
- Escreve ameaças com alguém, uma ação e uma perda, também de quem dá aula e tem login
- Ordena com um motivo, e diz qual permanece e quem aceita
- Tem requisitos que um teste pode provar que são falsos, um deles para o uso normal

## Etapa 2: Revise este diff

Começo pelos testes, porque verde diz pouco quando um teste saiu. O que sumiu dizia que um membro não reembolsa a reserva de outra pessoa. E a primeira mudança explica: `find_own_booking` virou uma busca só pelo número. Qualquer membro agora reembolsa qualquer reserva. Isso bloqueia.

O segundo ponto que bloqueia é o valor. Ele vem do corpo, e ninguém o compara com o que foi pago. O banco talvez recuse um valor maior, mas a regra é nossa: de 1 centavo até o que foi pago menos o que já voltou. Com reembolsos parciais, a coluna `refunded` com 0 ou 1 também não basta, porque depois de 10 de 80 ninguém consegue devolver o resto. O desenho precisa de uma tabela com cada reembolso.

Terceiro, `verify=False`. O erro dizia que o cliente não confia no certificado do novo servidor, e essa linha aceita qualquer servidor no meio do caminho, que pode ler o pagamento e responder "feito". Eu perguntaria ao banco qual autoridade o assinou e carregaria essa.

Quarto, o `except`. Quando o banco não responde, escrevemos uma linha no log e marcamos a reserva como reembolsada, então o cliente nunca recebe o dinheiro. Uma resposta 400 ou 500 também não é uma exceção, e ninguém olha o status. E depois de um timeout, não sabemos se o banco fez. Eu registraria o reembolso como pendente, enviaria um identificador que não muda, para o banco não pagar duas vezes, e confirmaria depois.

Quinto, duas requisições juntas leem as duas `refunded` como 0. A mudança é que deve decidir: atualizar só enquanto ainda é possível, olhar o número de linhas e só então chamar o banco.

Como sugestões: uma reserva que não existe agora termina em erro 500, e este pull request tem dois assuntos que eu separaria. Eu escreveria tudo isso com um teste curto para os dois primeiros pontos e ofereceria sentar junto, porque o erro de certificado era um problema real, e meu colega precisa de uma saída hoje.

**Rubrica**

- Percebe o teste que foi removido, e o liga à verificação perdida do dono
- Diz que o servidor precisa comparar o valor com o que foi pago e já devolvido
- Recusa `verify=False`, e dá outro caminho ao colega
- Vê que uma chamada com erro é salva como reembolso, e fala de duas requisições juntas
- Separa o que bloqueia do que é sugestão, com um texto respeitoso

## Etapa 3: O site que para às nove

Eu diria à direção: "Pelo que vemos, não é um ataque. É o nosso próprio relatório, aberto por vinte pessoas honestas no mesmo minuto. Mas isso mostra que uma só pessoa com login poderia parar o serviço em qualquer dia, então tratamos também como um problema de segurança."

Os números combinam. Oito relatórios ocupam os oito processos por 40 segundos. Vinte relatórios precisam de três rodadas, então por dois minutos ninguém mais consegue um processo. Aí as pessoas apertam o botão de novo, e cada clique põe mais um relatório na fila. Isso explicaria os cinco minutos. Eu confirmaria antes de mudar qualquer coisa, com a hora e o endereço de cada requisição daquela manhã.

Nesta semana eu faria o pequeno: no máximo dois relatórios ao mesmo tempo, e quem chega depois recebe 503 com `Retry-After` e uma frase clara. O login volta a ter processos. O custo é que alguém da coordenação espera, então aviso as escolas antes.

Depois, a causa. O relatório de um mês fechado não muda, então pode ser calculado uma vez, de madrugada, e guardado para cada escola. A requisição só entrega um arquivo pronto, depois de perguntar se essa pessoa pertence àquela escola. Se precisar rodar na hora, vai para uma fila fora da requisição, um por pessoa, e um segundo clique mostra o que já está rodando.

Eu não começaria com mais processos, porque isso só muda o número. E um limite de requisições por endereço não enxerga isso, já que cada pessoa enviou uma ou duas.

Para saber se funcionou, meço o tempo do login no próximo primeiro dia e, antes disso, um teste pede vinte relatórios no nosso ambiente de testes. Também criaria um alerta para quando todos os processos ficarem ocupados por mais de alguns segundos.

**Rubrica**

- Usa os números para explicar por que os outros ficam sem processo
- Responde à direção de forma simples, e diz que uma só pessoa poderia causar o mesmo
- Tem uma ação pequena para agora, com o custo dela, e outra para a causa
- Explica por que mais processos ou um limite por endereço não resolvem
- Diz como confirmar a ideia e como medir o resultado

## Etapa 4: Onde está cada jogador

Eu começaria pelo que eles precisam, porque o desconto é uma boa ideia: avisar quem está perto de uma quadra que está vazia agora. Para isso, precisamos saber onde a pessoa está hoje, mais ou menos, e só se ela quiser. Não precisamos de onde ela esteve em março.

Depois explico o custo com um exemplo. Com um ponto por minuto, quem lê essa tabela sabe onde uma pessoa dorme, trabalha e vai ao médico. Se alguém copia o nosso banco, hoje perdemos reservas. Com essa tabela, perdemos a vida dos nossos clientes. Um funcionário curioso também basta. Nenhuma criptografia muda isso por completo, porque a nossa própria aplicação precisa ler.

Eu proporia outra forma. A pessoa escolhe receber as ofertas. O celular compara o lugar dele com a lista de quadras vazias, que o servidor envia a todos na cidade, e a localização nunca chega até nós. Se isso não funcionar em alguns celulares, o servidor recebe o bairro, e não o ponto exato, usa para escolher a oferta e não guarda nada. Se quisermos medir, contamos quantas ofertas viraram reservas em cada quadra, sem nomes.

Também existem leis para dados pessoais, como a LGPD no Brasil e o GDPR na Europa. Elas pedem uma finalidade clara e um fim, e "pode ser útil" não é uma finalidade. Eu chamaria quem responde por isso na empresa antes de escrevermos qualquer código, porque eu não trabalho com direito.

Se a empresa ainda decidir guardar a localização, quero por escrito: para quê, quem lê, por quantos dias, a tarefa que apaga, com um teste, e como a pessoa desliga. E eu incluiria esse novo lugar de dados no nosso modelo de ameaças.

**Rubrica**

- Encontra a necessidade por trás do pedido, e não diz só não
- Explica o dano com um exemplo concreto de uma pessoa
- Propõe um caminho que coleta menos, ou que não guarda nada
- Pede uma finalidade, quem lê e um fim que algum código aplique
- Sabe que existem leis, e chama a pessoa certa sem fazer papel de advogado

**Aulas:** [Encontrar ameaças com STRIDE](../../../../modules/m01/finding-threats-with-stride/README.pt-BR.md), [Requisitos de segurança](../../../../modules/m01/security-requirements/README.pt-BR.md), [Revisar o controle de acesso](../../../../modules/m04/reviewing-access-control/README.pt-BR.md), [Abusar de uma regra de negócio](../../../../modules/m04/abusing-a-business-rule/README.pt-BR.md), [Conferir o outro lado](../../../../modules/m06/checking-the-other-side/README.pt-BR.md), [Guardar menos dados pessoais](../../../../modules/m06/keeping-less-personal-data/README.pt-BR.md), [Limites para o trabalho caro](../../../../modules/m07/limits-on-expensive-work/README.pt-BR.md), [Falhar com segurança](../../../../modules/m07/failing-safely/README.pt-BR.md)

---

[Guia](../../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../../interviews/mocks/mid/README.pt-BR.md)
