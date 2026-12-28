# Erros comuns com JWT

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Encontrar as conferências que faltam na validação de um token e decidir quando uma sessão é melhor

## Pré-requisitos

[Um segundo fator](../a-second-factor/README.pt-BR.md). Para rever as partes de um token, veja [JWT](https://github.com/RamonRDR/http-api-study-guide/blob/v1.1.0/modules/m05/jwt/README.pt-BR.md).

## Conceitos

A sessão do Stockgate é um valor aleatório, e todos os fatos ficam no banco. Um JWT faz o contrário: os fatos, chamados de claims, viajam no token, e uma assinatura prova quem os escreveu. Um serviço consegue conferi-lo sem perguntar a ninguém. Essa é a vantagem dele, e também a origem dos erros: cada conferência que o serviço esquece é uma conferência que ninguém faz.

Imagine que a Nortefrio crie um pequeno serviço de preços. O portal assina um token para cada pessoa, e o serviço precisa fazer cinco perguntas:

1. **Que algoritmo?** O código decide. O cabeçalho `alg` foi escrito por quem enviou o token, e `none` é um dos valores possíveis.
2. **A assinatura está certa?** Calcule de novo e compare com `hmac.compare_digest`, que leva o mesmo tempo onde quer que esteja a diferença.
3. **Quem escreveu?** `iss` precisa ser o portal.
4. **É para mim?** `aud` precisa ser este serviço. Um token para outro serviço é verdadeiro e bem assinado, e mesmo assim não é para você.
5. **Ainda vale?** `exp` precisa existir e estar no futuro.

A assinatura responde só à segunda pergunta. A [RFC 8725](https://datatracker.ietf.org/doc/html/rfc8725) reúne esses erros e outros.

## Exemplos

O Stockgate não usa tokens, então esta aula tem uma pasta própria. Copie-a, na pasta que contém `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m03/mistakes-with-jwt my-jwt
cd my-jwt
python try_tokens.py
```

O arquivo `validator.py` tem o leitor do serviço de preços. Esta é a função importante:

```python
def read_token(token, key, now):
    """Return the claims of the token."""
    head, body, signature = token.split(".")
    header, claims = json.loads(decode(head)), json.loads(decode(body))
    if header["alg"] == "HS256" and signature != sign(f"{head}.{body}", key):
        raise BadToken("wrong signature")
    return claims
```

O programa `try_tokens.py` cria uma chave nova, assina um token bom para a Ana, prepara sete ruins e mostra o que o leitor faz com cada um. Antes de olhar o resultado, leia a função de novo e marque quais das cinco perguntas ela faz.

## Resultados esperados

```text
good                          accepted as ana
claims changed after signing  refused: wrong signature
algorithm none, no signature  accepted as carla
expired                       accepted as ana
without exp                   accepted as ana
for another service           accepted as ana
from another issuer           accepted as ana
not a token                   internal error: ValueError
```

O leitor passa no teste em que quase todo mundo pensa: alguém muda as claims, e a assinatura não combina mais. A terceira linha é a pior. Com `none` no cabeçalho, a assinatura nem é comparada, e qualquer um pode ser a Carla sem a chave. As quatro seguintes têm assinatura certa e não deveriam ser aceitas aqui.

Em código real, não escreva essa função. Use uma biblioteca mantida e diga a ela o que você espera. No PyJWT, por exemplo, a chamada recebe `algorithms`, `audience` e `issuer`, e [uma opção](https://pyjwt.readthedocs.io/en/stable/api.html) lista as claims que precisam existir. A biblioteca faz as conferências que você pede, então você ainda precisa conhecer as cinco perguntas.

## Erros comuns

Usar as claims antes de conferir a assinatura: até lá, elas são só um texto de um visitante. Conferir `exp` só quando ele existe: um token sem ele vive para sempre. Colocar dados privados no token: ele é codificado, não criptografado, e quem o tem consegue ler. Usar uma palavra curta como chave: quem tem um token pode testar palavras na própria máquina até a assinatura combinar, e nenhum limite vê isso.

## Segurança

O programa cria a chave a cada execução, e os tokens não valem nada fora dele. Nunca cole um token real em um site que o "decodifica": até ele vencer, quem o tem pode usá-lo.

## Atividade guiada

1. Conserte `read_token` no seu `validator.py`. O emissor é `stockgate` e a audiência é `prices`. Só o primeiro token pode ser aceito, e cada um dos outros deve terminar em `BadToken`, inclusive o texto que não é um token. Não abra `fixed.py` antes de terminar.
2. Um colega quer trocar as sessões do Stockgate por um JWT de 8 horas, "porque é mais moderno e economiza uma consulta". O que acontece com cada coisa que você construiu neste módulo: o logout, "Log out everywhere", os 30 minutos sem uso e a troca de senha?
3. Escolha sessão ou JWT e dê o motivo: (a) uma loja com um servidor e páginas; (b) um portal que chama quatro serviços internos em nome da pessoa, e cada um precisa saber quem ela é; (c) um link em um e-mail que confirma um endereço uma vez.

Compare com a [resposta](../answers/README.pt-BR.md#erros-comuns-com-jwt).

## Resumo

Uma assinatura diz que as claims não mudaram, e nada mais. Escolha o algoritmo no código, confira o emissor, a audiência e o vencimento, e deixe uma biblioteca fazer isso. Quando um servidor tem o banco à mão e as pessoas precisam poder sair, uma sessão é mais simples e mais segura.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Um segundo fator](../a-second-factor/README.pt-BR.md)
