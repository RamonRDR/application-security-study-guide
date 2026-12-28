# Receber o aviso de uma falha

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Publicar como avisar sobre uma falha e responder a quem encontrou uma

## Pré-requisitos

[Eventos que merecem alerta](../events-worth-an-alert/README.pt-BR.md) e a sua pasta `my-stockgate`.

## Conceitos

Uma pessoa desconhecida acha uma falha no seu portal e quer ajudar. Ela procura um endereço, só acha o formulário de vendas, e ninguém responde. Depois de um mês ela publica a falha, ou desiste, e a falha continua aberta. Muitos avisos se perdem porque ninguém disse para onde enviá-los.

Uma página sobre avisos precisa de quatro partes:

- **Para onde escrever**, uma caixa de mensagens que mais de uma pessoa lê.
- **O que você promete**, em dias que você consegue cumprir. Um prazo curto quebrado é pior do que um mais longo.
- **O que é permitido**, que é o escopo: contas próprias, uma prova, nenhum dado de outras pessoas, nada que deixe o portal lento.
- **Boa-fé.** Quem segue a página não será processado. Esta frase precisa da aprovação do jurídico e da direção, porque uma pessoa desenvolvedora não pode prometê-la sozinha.

Para que programas e pesquisadores achem a página, existe um pequeno arquivo de texto, o `security.txt`, definido na [RFC 9116](https://datatracker.ietf.org/doc/html/rfc9116). Um site o serve por HTTPS em `/.well-known/security.txt`. `Contact` e `Expires` são obrigatórios. A data existe porque um endereço velho é pior do que nenhum, e a RFC recomenda menos de um ano. O arquivo sozinho não dá permissão para testar: isso fica na política.

## Exemplos

Copie a página da etapa e leia. Para cada promessa, pergunte quem a cumpriria em um feriado:

```bash
cp ../application-security-study-guide/stockgate/1.0/SECURITY.md .
```

Este é um `security.txt` que acompanharia a página. É só um exemplo: a empresa é inventada, os endereços não existem, e o portal da prática não serve o arquivo, porque nunca é publicado:

```text
Contact: mailto:security@nortefrio.example
Expires: 2027-06-30T23:59:00Z
Preferred-Languages: pt, es, en
Canonical: https://portal.nortefrio.example/.well-known/security.txt
Policy: https://portal.nortefrio.example/security-policy
```

Quando um aviso chega, responda nesta ordem:

1. **Recebemos.** Agradeça, dê um número e a data da próxima notícia. Ainda não discuta se é verdade.
2. **Conseguimos repetir, ou não.** Repita na sua própria cópia, nunca com os dados de uma pessoa real. Se não funcionar, faça uma pergunta precisa.
3. **Quão grave é, e quando corrigimos.** Dê o motivo, com o impacto e a facilidade do M01.
4. **Está corrigido.** Pergunte se a pessoa quer o nome dela nos agradecimentos e combine a data de publicar.

Quando a falha está em um produto que outras empresas instalam, ela também pode receber um CVE, um número público que todos usam para falar da mesma falha. Você viu alguns em [Pacotes de que você depende](../packages-you-depend-on/README.pt-BR.md). Um portal que só uma empresa usa normalmente não precisa de um.

## Resultados esperados

Você tem uma página com um endereço, promessas, um escopo e boa-fé, e uma ordem de quatro respostas. Quem avisa sabe, todos os dias, o que vem depois. É isso que faz a pessoa esperar antes de publicar.

## Erros comuns

Responder primeiro com o jurídico: uma ameaça encerra este aviso e todos os próximos. Pedir um vídeo, um formulário de três páginas ou um número de severidade antes de ler. Dizer "não é uma falha" porque o texto é grosseiro ou mal escrito. Corrigir em silêncio, e a pessoa descobrir sozinha. Prometer dinheiro que ninguém aprovou. Esquecer a data de `Expires`: coloque a renovação no calendário da equipe.

## Segurança

Um aviso pode trazer um arquivo ou um link que ataca quem abre. Leia o texto primeiro e não execute um programa que veio com ele: refaça os passos por conta própria. Se o aviso tem dados de outras pessoas, limite quem vê e apague quando o caso terminar. E, quando é você quem acha uma falha, as regras de [Permissão e limites](../../m00/permission-and-limits/README.pt-BR.md) valem para você.

## Atividade guiada

Dois avisos inventados chegaram hoje. Nesta história, a Nortefrio ainda usa a versão 0.3.

```text
REPORT 1
Hello. I work for Serra Azul and use the portal every week (/health says 0.3.0).
I typed /orders/3 in the address instead of /orders/1 and I saw an order of Vale Verde,
with its price. I stopped there and I did not open other numbers.
I have not told anyone. Elisa
```

```text
REPORT 2 - CRITICAL!!! CVSS 9.8
Your site is VULNERABLE. The header X-XSS-Protection is missing in /login, hackers can
take everything. I will publish in 24 hours. Send the payment for my work today.
```

1. Repita o aviso 1 em uma cópia da etapa 0.3. Pare o seu portal e, na pasta que tem `my-stockgate` e o clone, com o ambiente do portal ativo, execute os comandos abaixo. Entre como Ana, abra `/orders/3`, pare e apague a pasta `reported`. Depois tente o mesmo em `my-stockgate`.
2. Escreva a primeira e a terceira resposta para Elisa.
3. Decida se o aviso 2 é uma falha. Você viu esse cabeçalho em [Cabeçalhos com motivo](../../m05/headers-with-a-reason/README.pt-BR.md). Escreva uma resposta que encerre o caso com respeito.

```bash
cp -r application-security-study-guide/stockgate/0.3 reported
cd reported
python -m app
```

Compare com a [resposta](../answers/README.pt-BR.md#receber-o-aviso-de-uma-falha).

## Resumo

Diga para onde escrever, o que você promete, o que é permitido e que a boa-fé está protegida. Responda em ordem: recebido, repetido, grave ou não e quando, corrigido. Julgue a falha, e não o tom de quem escreve. Uma resposta clara hoje traz o próximo aviso.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Eventos que merecem alerta](../events-worth-an-alert/README.pt-BR.md) · [Próxima: Responder a um incidente](../responding-to-an-incident/README.pt-BR.md)
