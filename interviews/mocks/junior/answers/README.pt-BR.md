# Simulado de entrevista Junior: respostas

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Etapa 1: Uma falha que você encontrou e corrigiu

Foi em um projeto de estudo meu, um aplicativo em que pessoas que dividem uma casa repartem as contas. Um dia escrevi uma despesa chamada "Festa da Joana d'Arc", procurei por ela, e a página quebrou. Fiquei com curiosidade: por que um apóstrofo quebra uma busca? Com outro texto, a página mostrou as despesas de todas as casas, também as anotações privadas. Para as pessoas, isso significa que alguém desconhecido com uma conta podia ler quanto outra família gasta com remédio ou aluguel. Bastavam um login e uma linha de texto, então parei as outras tarefas e corrigi.

Antes de mudar o código, escrevi dois testes. O texto estranho não pode encontrar nada, e "Festa da Joana d'Arc" precisa encontrar uma despesa. Os dois falharam, e li cada falha para ter certeza de que era pelo motivo certo. A causa era que o texto da busca era juntado ao SQL, então o banco lia uma parte dele como comando. Minha primeira ideia foi recusar o apóstrofo, mas a despesa honesta tem um. Então enviei o texto como parâmetro, separado do comando, e os dois testes passaram.

Depois procurei a mesma forma no resto do código e achei outra consulta, no resumo do mês. Corrigi do mesmo jeito. Era a minha própria cópia, na minha máquina. O que não conferi são os lugares onde um texto entra em uma página ou em um arquivo, e essa foi a minha próxima tarefa.

**Rubrica**

- Diz quem podia perder o quê, em palavras sem tecnologia
- Nomeia a causa, e não só o ataque
- Provou a falha antes do conserto, com um teste que falhou pelo motivo certo
- Conferiu que o uso normal continua funcionando, e diz o que não conferiu
- Deixa claro que o teste foi em um sistema onde isso era permitido

## Etapa 2: Leia esta função

Começo pelo que o visitante escolhe: `pet_id` e `file`. `pet_id` é um número inteiro, porque o framework confere. `file` é um texto qualquer.

O pior problema para mim é `os.remove` com esse texto. Com `../../app/main.py`, ou com outro caminho que sai da pasta, um cliente apaga qualquer arquivo que o processo possa apagar. O segundo é que ninguém compara o dono. A consulta acha o animal e nunca olha para `person`, então qualquer cliente apaga fotos dos animais dos outros. O terceiro é a última consulta: `file` é juntado ao SQL, então uma aspa muda o comando, e aqui o comando apaga linhas. O quarto é que um GET muda dados. Um link em um email ou uma imagem em outra página basta para o navegador do dono apagar uma foto. O último é a resposta, que entrega a linha inteira do animal, talvez com anotações da clínica.

Eu consertaria assim: um POST com o token do formulário, e o animal procurado pelo número e por `person.client` juntos, com 404 quando não está lá. Depois procuro a foto na tabela com parâmetros, e o nome do arquivo no disco vem dessa linha, nunca da requisição. A resposta diz só que a foto foi apagada.

A consulta com `pet_id` também usa uma f-string. Não é um ataque hoje, porque o valor é um número, mas eu também a escreveria com parâmetro. Escreveria os testes primeiro: outro cliente recebe 404 e a foto continua lá, e o dono apaga uma.

**Rubrica**

- Começa pelos valores que o visitante escolhe
- Percebe que ninguém compara o dono do animal com a pessoa
- Encontra o caminho e o SQL que `file` consegue mudar
- Vê que um GET não deveria apagar, e explica com um link de outra página
- Ordena os problemas com um motivo, e não chama o número inteiro de injeção aberta

## Etapa 3: "Alguém entrou na minha conta"

Primeiro eu escuto e anoto: quem está ligando, qual conta, o que viram, a que horas e em qual fuso. Ligo de volta para o número que já temos, porque quem ligou também pode ser o atacante. Depois vou na hora até a outra pessoa do desenvolvimento. Na terceira semana eu não decido isso sozinho nem sozinha, e alguém precisa liderar e anotar os horários.

Antes de consertar qualquer coisa, copiamos o log e as linhas da conta. Depois disso, a menor ação que interrompe o problema: encerrar as sessões dessa conta, cancelar os códigos de redefinição e fazer a clínica escolher uma senha nova por um caminho seguro. Se alguém está mudando consultas agora mesmo, encerramos as sessões primeiro e anotamos que fizemos isso. Eu também olharia se o email ou o segundo fator da conta foi mudado, porque com eles a pessoa volta.

No log, procuro os logins de ontem à noite: de qual endereço, depois de quantas recusas, e se o mesmo endereço aparece em outras clínicas. Também pode ser alguém que saiu da clínica e ainda sabe a senha, ou um colega de outro turno, então pergunto sem acusar.

Para a clínica eu digo: "Agradecemos por ligar. Encerramos as sessões abertas e estamos vendo o que aconteceu. Por favor, confira as consultas de hoje com o papel ou a lista de telefones, porque ainda não sabemos quais estão certas. Ligo de novo às 11, mesmo sem novidade." Não digo que nada mais foi visto, porque eu não sei.

**Rubrica**

- Chama logo alguém com mais experiência, e sabe quem lidera
- Confirma quem está ligando por um contato que já existia
- Guarda uma cópia do log antes das mudanças, ou explica por que a contenção veio antes
- Encerra as sessões, e não só troca a senha
- Promete à clínica um horário para a próxima notícia, e nada que não se saiba

## Etapa 4: "A página já verifica"

Eu diria que a verificação na página é boa e a manteria: a pessoa vê o engano enquanto digita. Mas a página roda no computador do visitante. Qualquer programa consegue enviar a requisição sem ela, e também uma versão antiga da página ou o nosso próprio aplicativo de celular. O servidor é o único lugar que vê todas as requisições.

Eu mostraria em vez de discutir. Rodo o sistema na minha máquina e envio um peso 0 e um 5000 com o cliente de testes. Se os dois forem salvos, ninguém precisa acreditar em mim.

Antes de escrever a regra, tenho uma pergunta para a clínica: de 1 a 100 está certo? Um pássaro pesa menos de 100 gramas, e um cavalo, 500 quilos. Um limite errado faz as pessoas digitarem um peso falso para conseguir continuar, e aqui isso é perigoso. Talvez o limite dependa da espécie.

Meus testes: um peso normal é salvo e aparece na página. Os dois limites são aceitos. Um pouco abaixo, um pouco acima, um número negativo, um campo vazio e um texto recebem 422, e o peso antigo continua na tabela. Também quero a regra em um só lugar, com um nome, porque o formulário de um animal novo e o de uma consulta usam a mesma regra. Isso não prova que o peso é verdadeiro. Para a dose, quem atende ainda deve confirmar.

**Rubrica**

- Explica que a página roda do lado do visitante, e ainda mantém a verificação dela
- Propõe mostrar com uma requisição, com respeito pelo colega
- Tem testes para valores bons, para os limites e para valores ruins
- Confere que um valor recusado não muda os dados
- Pergunta ao negócio se os limites estão certos

**Aulas:** [Provar, corrigir e conferir](../../../../modules/m00/prove-fix-and-check/README.pt-BR.md), [Seu primeiro teste de segurança](../../../../modules/m00/your-first-security-test/README.pt-BR.md), [Injeção de SQL no portal](../../../../modules/m02/sql-injection-in-the-portal/README.pt-BR.md), [Validar na fronteira](../../../../modules/m02/validating-at-the-border/README.pt-BR.md), [Encerrar uma sessão](../../../../modules/m03/ending-a-session/README.pt-BR.md), [O pedido de outra pessoa](../../../../modules/m04/the-order-of-someone-else/README.pt-BR.md), [Formulários de outro site](../../../../modules/m05/forms-from-another-site/README.pt-BR.md), [Caminhos que escapam](../../../../modules/m07/paths-that-escape/README.pt-BR.md), [Eventos que merecem alerta](../../../../modules/m08/events-worth-an-alert/README.pt-BR.md)

---

[Guia](../../../../docs/localized/README.pt-BR.md) · [Voltar para os enunciados](../../../../interviews/mocks/junior/README.pt-BR.md)
