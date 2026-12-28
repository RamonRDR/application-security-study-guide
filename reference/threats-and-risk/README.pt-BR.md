# Ameaças e risco

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

As palavras e as etapas de um modelo de ameaças: o que vale proteger, de quem, e o que fazer primeiro.

## Flaw, Threat and Risk

Três palavras que as pessoas misturam. Uma falha está no sistema, uma ameaça é o que alguém poderia fazer, e um risco junta o dano com a facilidade.

**Forma**

```text
flaw:   what is wrong in the code or in the settings
threat: who does what to which asset
risk:   how bad it is, and how easy it is
```

**Exemplo**

```text
flaw:   stage 0.1 opens an order without comparing its company
threat: a supplier reads the prices of a competitor
risk:   high impact, high ease: it needs only a login and another number
```

**Cuidado:** Uma falha não é o mesmo que um risco. Uma falha séria em uma página que ninguém alcança pode esperar, e uma pequena no login talvez não.

**Aprenda:** [O que é segurança de aplicações](../../modules/m00/what-is-application-security/README.pt-BR.md) · [Documentação](https://csrc.nist.gov/glossary/term/risk)

## Asset

Algo que faria falta se a pessoa errada lesse, mudasse ou parasse. A lista de ativos diz para que serve o resto do trabalho.

**Forma**

```text
asset | if read | if changed | if stopped | who is hurt
```

**Exemplo**

```text
price of an order | a competitor offers less | the company pays a wrong value | nobody approves | the supplier and Nortefrio
```

**Cuidado:** Um servidor nem sempre é o ativo. Pergunte o que se perde com ele: os dados, uma função ou a confiança de uma pessoa.

**Aprenda:** [O que vale proteger](../../modules/m01/what-is-worth-protecting/README.pt-BR.md) · [Documentação](https://community.owasp.org/Threat_Modeling_Process)

## Attacker Profile

Uma descrição curta de quem poderia atacar, pelo que quer e pelo que já consegue fazer. Ela afasta a equipe de atacantes imaginários.

**Forma**

```text
who | wants | can already | gives up when
```

**Exemplo**

```text
a supplier | the prices of a competitor | log in and change a number in the address | the portal answers 404
```

**Cuidado:** Não pense só em estranhos. Uma pessoa com login, ou um parceiro com uma chave, já passou pela primeira porta.

**Aprenda:** [Quem atacaria](../../modules/m01/who-would-attack/README.pt-BR.md) · [Documentação](https://community.owasp.org/OWASP_Risk_Rating_Methodology)

## Data Flow Diagram

Uma página com as pessoas, os processos, os armazenamentos e os dados que passam entre eles. Ela mostra a entrada que ninguém lembrava.

**Forma**

```text
external: a person or system that you do not control
process:  code of yours that runs
store:    where data waits
flow:     data that goes from one to another, with a number
```

**Exemplo**

```mermaid
flowchart LR
    supplier([Browser of a supplier])
    portal[Portal]
    base[(stockgate.db)]
    supplier -->|F2 cookie and comment| portal
    portal <-->|F7 comments| base
```

**Cuidado:** Tire as entradas das rotas do programa, e não do menu. O feed e o webhook não têm link em nenhuma página.

**Aprenda:** [Desenhar o fluxo de dados](../../modules/m01/drawing-the-data-flow/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

## Trust Boundary

O lugar onde o seu código passa a acreditar em um valor que outra pessoa escreveu. É ali que ficam as conferências.

**Forma**

```text
boundary | who is there | what proves it | what comes in | what goes out
```

**Exemplo**

```text
the carrier and the portal | a system of the carrier | a signature with a shared key | the notice of a delivery | "received"
```

**Cuidado:** Algumas fronteiras não têm fio. Duas empresas na mesma tabela são uma, e um valor que você gravou ontem e lê hoje também é.

**Aprenda:** [Fronteiras de confiança](../../modules/m01/trust-boundaries/README.pt-BR.md) · [Documentação](https://community.owasp.org/Threat_Modeling_Process)

## STRIDE

Seis perguntas para fazer em cada fronteira, para você não ver só o ataque que já conhece.

**Forma**

```text
Spoofing                can someone pretend to be another?
Tampering               can someone change what they should not?
Repudiation             can someone do it and deny it later?
Information disclosure  can someone read what they should not?
Denial of service       can someone stop it for the others?
Elevation of privilege  can someone do more than their role allows?
```

**Exemplo**

```text
F5, notice of a delivery
S: anyone who knows the address sends a false notice, and an order looks delivered
R: without a record of the sender, nobody can show who sent it
```

**Cuidado:** As letras existem para fazer você perguntar. Não gaste a reunião decidindo a qual letra uma ameaça pertence.

**Aprenda:** [Encontrar ameaças com STRIDE](../../modules/m01/finding-threats-with-stride/README.pt-BR.md) · [Documentação](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats)

## Risk Order

Põe as ameaças em ordem pelo impacto e pela facilidade, com o motivo por escrito, e dá uma decisão a cada uma.

**Forma**

```text
threat | impact, because ... | ease, because ... | reduce, avoid, transfer or accept
```

**Exemplo**

```text
T5, becomes staff | high: the data of every company | high: a login and one extra field | reduce, first
```

**Cuidado:** O motivo vale mais que o nível. Um número com casas decimais parece medido, e continua sendo uma opinião. Aceitar um risco é decisão de quem responde pelo negócio.

**Aprenda:** [Ordenar por risco](../../modules/m01/ordering-by-risk/README.pt-BR.md) · [Documentação](https://community.owasp.org/OWASP_Risk_Rating_Methodology)

## Security Requirement

Uma frase que transforma uma ameaça em algo que um teste, ou uma pessoa, consegue responder com sim ou não.

**Forma**

```text
WHO, who does WHAT, receives WHICH ANSWER, with WHICH EFFECT
```

**Exemplo**

```python
def test_a_supplier_does_not_open_the_order_of_a_competitor(log_in):
    answer = log_in("ana").get("/orders/3")
    assert answer.status_code == 404
    assert "Wooden pallets" not in answer.text
```

**Cuidado:** "O acesso deve ser seguro" não pode ser falso, então ninguém consegue conferir. Escreva também o que precisa continuar funcionando, ou um portal que recusa todo mundo passa.

**Aprenda:** [Requisitos de segurança](../../modules/m01/security-requirements/README.pt-BR.md) · [Documentação](https://asvs.owasp.org/)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Próxima: Defesas contra injeção](../injection-defenses/README.pt-BR.md)
