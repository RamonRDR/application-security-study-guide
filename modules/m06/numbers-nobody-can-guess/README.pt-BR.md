# Números que ninguém adivinha

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Diferenciar um número aleatório para um jogo de um para um segredo

## Pré-requisitos

[Atualizar senhas guardadas](../upgrading-stored-passwords/README.pt-BR.md).

## Conceitos

`uq64lIdjEkmG0oVa8KtP` parece impossível de adivinhar. Foi feito com o módulo `random` e a hora do relógio, e um programa o encontra de novo em menos de um segundo. A aparência de um código não diz nada. O que importa é quantos valores diferentes ele poderia ter sido.

Um gerador como o `random` parte de um número, a semente, e calcula todos os outros a partir dele. A mesma semente dá a mesma sequência. Isso é útil em um jogo ou em uma simulação, porque dá para repetir. Para um segredo, significa que quem encontra a semente tem todos os códigos. Sem uma semente, o Python pega uma do sistema operacional, mas quem vê números suficientes ainda consegue calcular os próximos. A [documentação](https://docs.python.org/library/secrets.html) diz que `random` é para modelagem e simulação, e `secrets` para segurança.

Contamos os valores possíveis em bits. Cada bit dobra a quantidade:

| Valor | Bits que um atacante não conhece |
|---|---|
| Um código feito a partir do segundo, na última hora | Cerca de 12 |
| Seis dígitos aleatórios | Cerca de 20 |
| UUID versão 7 | No máximo 74. O resto é a hora |
| UUID versão 4 | No máximo 122 |
| `secrets.token_urlsafe(32)` | 256 |

Um UUID é feito para ser único, que é outro trabalho. A versão 1 tem a hora e, em geral, um endereço da máquina. A [RFC 9562](https://datatracker.ietf.org/doc/html/rfc9562) diz que um UUID não deve ser aquilo que dá acesso. Use-o para dar nome a um pedido, e use `secrets` para abrir uma porta.

## Exemplos

O script `practice/m06/numbers-nobody-can-guess/find_moment.py` faz um código próprio em um segundo escondido da última hora e depois o procura:

```python
def code_from_clock(moment):
    """It looks random: 20 letters and digits. The clock decides all of them."""
    generator = random.Random(moment)
    return "".join(generator.choice(LETTERS) for _ in range(20))


def find_moment(code, latest, seconds):
    """Try each second, from the latest one to the past. Return it, or None."""
    for moment in range(latest, latest - seconds, -1):
        if code_from_clock(moment) == code:
            return moment
    return None
```

```bash
python ../application-security-study-guide/practice/m06/numbers-nobody-can-guess/find_moment.py
```

Depois, veja dois UUIDs da versão 1, feitos um depois do outro. O número da máquina é inventado aqui:

```bash
python -c "import uuid; [print(uuid.uuid1(node=0x020000000001)) for _ in range(2)]"
```

## Resultados esperados

Uma execução. Os valores mudam a cada vez:

```text
random and the clock  uq64lIdjEkmG0oVa8KtP  found, made 549 seconds ago, after 0.01 s
secrets               JCub2ZlkgVeFtWt2zKRx  not found, after 0.04 s
```

Os dois códigos têm 20 caracteres e parecem iguais. Uma hora tem só 3600 segundos, então o primeiro tinha 3600 valores possíveis. E estes são os dois UUIDs:

```text
2e53aca1-02de-11f2-82fc-020000000001
2e53e756-02de-11f2-ac11-020000000001
```

Só o começo mudou, por um passo pequeno do relógio.

## Erros comuns

Aumentar o código com `random`: 200 letras da mesma semente ainda são 3600 valores. Calcular o SHA-256 da hora: qualquer pessoa também calcula. Misturar a hora com o nome da pessoa: o nome é conhecido. Cortar `token_urlsafe(32)` para 6 caracteres porque é "comprido demais": sobram 36 bits. Usar `random` em um teste, ou para escolher uma cor: tudo bem, e trocar não ganha nada.

## Segurança

O programa encontra só o código que ele mesmo fez. Não tente encontrar os códigos de um serviço real, nem da sua própria conta: tentar adivinhar no formulário dele é um ataque a ele. Em um serviço da sua equipe, leia o código que cria o valor.

## Atividade guiada

1. Diga se `random` basta ou se você precisa de `secrets`: (a) o código de um convite para o portal; (b) a ordem das perguntas em um quiz interno; (c) preços para um teste; (d) o nome de um link público que mostra um pedido sem login; (e) a espera, entre 1 e 3 segundos, antes de um programa tentar de novo.
2. "Então eu uso o relógio em milissegundos." A partir do tempo da sua execução, estime quanto o programa precisa para tentar uma hora inteira de milissegundos. Quantos bits são? E se o atacante souber o minuto do código, porque ele veio em um e-mail?
3. Escreva `invitation_code()`: oito caracteres que uma pessoa lê no papel e digita, sem `0`, `O`, `1`, `I` e `L`. Quantos bits ele tem, e do que mais o formulário precisa?

Compare com a [resposta](../answers/README.pt-BR.md#números-que-ninguém-adivinha).

## Resumo

Conte quantos valores eram possíveis e não olhe a aparência. Se alguém ganha acesso ao adivinhar, tire de `secrets`, com 256 bits quando um programa o carrega. Um código mais curto precisa de um limite de tentativas. Um UUID dá um nome, não uma permissão.

## Navegação

[Guia](../../../docs/localized/README.pt-BR.md) · [Anterior: Atualizar senhas guardadas](../upgrading-stored-passwords/README.pt-BR.md) · [Próxima: Conferir o outro lado](../checking-the-other-side/README.pt-BR.md)
