# Threats and Risk

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

The words and the steps of a threat model: what is worth protecting, from whom, and what to do first.

## Flaw, Threat and Risk

Three words that people mix. A flaw is in the system, a threat is what someone could do, and a risk joins the damage with how easy it is.

**Form**

```text
flaw:   what is wrong in the code or in the settings
threat: who does what to which asset
risk:   how bad it is, and how easy it is
```

**Example**

```text
flaw:   stage 0.1 opens an order without comparing its company
threat: a supplier reads the prices of a competitor
risk:   high impact, high ease: it needs only a login and another number
```

**Caution:** A flaw is not the same as a risk. A serious flaw in a page that nobody can reach may wait, and a small one on the login may not.

**Learn:** [What Application Security Is](../../modules/m00/what-is-application-security/README.md) · [Documentation](https://csrc.nist.gov/glossary/term/risk)

## Asset

Something that would be missed if the wrong person read it, changed it or stopped it. The list of assets says what the rest of the work is for.

**Form**

```text
asset | if read | if changed | if stopped | who is hurt
```

**Example**

```text
price of an order | a competitor offers less | the company pays a wrong value | nobody approves | the supplier and Nortefrio
```

**Caution:** A server is not always the asset. Ask what is lost with it: the data, a function or the trust of a person.

**Learn:** [What Is Worth Protecting](../../modules/m01/what-is-worth-protecting/README.md) · [Documentation](https://community.owasp.org/Threat_Modeling_Process)

## Attacker Profile

A short description of who could attack, by what they want and what they can already do. It keeps the team away from imaginary attackers.

**Form**

```text
who | wants | can already | gives up when
```

**Example**

```text
a supplier | the prices of a competitor | log in and change a number in the address | the portal answers 404
```

**Caution:** Do not think only of strangers. A person with a login, or a partner with a key, is already past the first door.

**Learn:** [Who Would Attack](../../modules/m01/who-would-attack/README.md) · [Documentation](https://community.owasp.org/OWASP_Risk_Rating_Methodology)

## Data Flow Diagram

One page with the people, the processes, the stores and the data that goes between them. It shows the entry that nobody remembered.

**Form**

```text
external: a person or system that you do not control
process:  code of yours that runs
store:    where data waits
flow:     data that goes from one to another, with a number
```

**Example**

```mermaid
flowchart LR
    supplier([Browser of a supplier])
    portal[Portal]
    base[(stockgate.db)]
    supplier -->|F2 cookie and comment| portal
    portal <-->|F7 comments| base
```

**Caution:** Take the entries from the routes of the program, and not from the menu. The feed and the webhook have no link on any page.

**Learn:** [Drawing the Data Flow](../../modules/m01/drawing-the-data-flow/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

## Trust Boundary

The place where your code starts to believe a value that someone else wrote. Checks belong there.

**Form**

```text
boundary | who is there | what proves it | what comes in | what goes out
```

**Example**

```text
the carrier and the portal | a system of the carrier | a signature with a shared key | the notice of a delivery | "received"
```

**Caution:** Some boundaries have no wire. Two companies in the same table are one, and so is a value that you stored yesterday and read today.

**Learn:** [Trust Boundaries](../../modules/m01/trust-boundaries/README.md) · [Documentation](https://community.owasp.org/Threat_Modeling_Process)

## STRIDE

Six questions to ask at each boundary, so that you do not see only the attack that you already know.

**Form**

```text
Spoofing                can someone pretend to be another?
Tampering               can someone change what they should not?
Repudiation             can someone do it and deny it later?
Information disclosure  can someone read what they should not?
Denial of service       can someone stop it for the others?
Elevation of privilege  can someone do more than their role allows?
```

**Example**

```text
F5, notice of a delivery
S: anyone who knows the address sends a false notice, and an order looks delivered
R: without a record of the sender, nobody can show who sent it
```

**Caution:** The letters are there to make you ask. Do not spend the meeting deciding which letter a threat belongs to.

**Learn:** [Finding Threats with STRIDE](../../modules/m01/finding-threats-with-stride/README.md) · [Documentation](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats)

## Risk Order

Puts the threats in order by impact and ease, with the reason in writing, and gives each one a decision.

**Form**

```text
threat | impact, because ... | ease, because ... | reduce, avoid, transfer or accept
```

**Example**

```text
T5, becomes staff | high: the data of every company | high: a login and one extra field | reduce, first
```

**Caution:** The reason is worth more than the level. A number with decimals looks measured, and it is still an opinion. Accepting a risk is a decision of the owner of the business.

**Learn:** [Ordering by Risk](../../modules/m01/ordering-by-risk/README.md) · [Documentation](https://community.owasp.org/OWASP_Risk_Rating_Methodology)

## Security Requirement

A sentence that turns a threat into something that a test, or a person, can answer with yes or no.

**Form**

```text
WHO, who does WHAT, receives WHICH ANSWER, with WHICH EFFECT
```

**Example**

```python
def test_a_supplier_does_not_open_the_order_of_a_competitor(log_in):
    answer = log_in("ana").get("/orders/3")
    assert answer.status_code == 404
    assert "Wooden pallets" not in answer.text
```

**Caution:** "The access must be secure" cannot be false, so nobody can check it. Write also what must continue to work, or a portal that refuses everyone passes.

**Learn:** [Security Requirements](../../modules/m01/security-requirements/README.md) · [Documentation](https://asvs.owasp.org/)

---

[Guide](../../README.md) · [Reference](../README.md) · [Next: Injection Defenses](../injection-defenses/README.md)
