# Amenazas y riesgo

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Las palabras y las etapas de un modelo de amenazas: qué vale la pena proteger, de quién, y qué hacer primero.

## Flaw, Threat and Risk

Tres palabras que la gente mezcla. Un fallo está en el sistema, una amenaza es lo que alguien podría hacer, y un riesgo une el daño con la facilidad.

**Forma**

```text
flaw:   what is wrong in the code or in the settings
threat: who does what to which asset
risk:   how bad it is, and how easy it is
```

**Ejemplo**

```text
flaw:   stage 0.1 opens an order without comparing its company
threat: a supplier reads the prices of a competitor
risk:   high impact, high ease: it needs only a login and another number
```

**Cuidado:** Un fallo no es lo mismo que un riesgo. Un fallo serio en una página que nadie alcanza puede esperar, y uno pequeño en el inicio de sesión quizás no.

**Aprende:** [Qué es la seguridad de aplicaciones](../../modules/m00/what-is-application-security/README.es.md) · [Documentación](https://csrc.nist.gov/glossary/term/risk)

## Asset

Algo que se echaría de menos si la persona equivocada lo leyera, lo cambiara o lo detuviera. La lista de activos dice para qué sirve el resto del trabajo.

**Forma**

```text
asset | if read | if changed | if stopped | who is hurt
```

**Ejemplo**

```text
price of an order | a competitor offers less | the company pays a wrong value | nobody approves | the supplier and Nortefrio
```

**Cuidado:** Un servidor no siempre es el activo. Pregunta qué se pierde con él: los datos, una función o la confianza de una persona.

**Aprende:** [Qué vale la pena proteger](../../modules/m01/what-is-worth-protecting/README.es.md) · [Documentación](https://community.owasp.org/Threat_Modeling_Process)

## Attacker Profile

Una descripción corta de quién podría atacar, por lo que quiere y por lo que ya puede hacer. Aleja al equipo de atacantes imaginarios.

**Forma**

```text
who | wants | can already | gives up when
```

**Ejemplo**

```text
a supplier | the prices of a competitor | log in and change a number in the address | the portal answers 404
```

**Cuidado:** No pienses solo en extraños. Una persona con cuenta, o un socio con una clave, ya pasó la primera puerta.

**Aprende:** [Quién atacaría](../../modules/m01/who-would-attack/README.es.md) · [Documentación](https://community.owasp.org/OWASP_Risk_Rating_Methodology)

## Data Flow Diagram

Una página con las personas, los procesos, los almacenes y los datos que pasan entre ellos. Muestra la entrada que nadie recordaba.

**Forma**

```text
external: a person or system that you do not control
process:  code of yours that runs
store:    where data waits
flow:     data that goes from one to another, with a number
```

**Ejemplo**

```mermaid
flowchart LR
    supplier([Browser of a supplier])
    portal[Portal]
    base[(stockgate.db)]
    supplier -->|F2 cookie and comment| portal
    portal <-->|F7 comments| base
```

**Cuidado:** Saca las entradas de las rutas del programa, y no del menú. El feed y el webhook no tienen enlace en ninguna página.

**Aprende:** [Dibujar el flujo de datos](../../modules/m01/drawing-the-data-flow/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

## Trust Boundary

El lugar donde tu código empieza a creer en un valor que escribió otra persona. Ahí van las comprobaciones.

**Forma**

```text
boundary | who is there | what proves it | what comes in | what goes out
```

**Ejemplo**

```text
the carrier and the portal | a system of the carrier | a signature with a shared key | the notice of a delivery | "received"
```

**Cuidado:** Algunas fronteras no tienen cable. Dos empresas en la misma tabla son una, y un valor que guardaste ayer y lees hoy también lo es.

**Aprende:** [Fronteras de confianza](../../modules/m01/trust-boundaries/README.es.md) · [Documentación](https://community.owasp.org/Threat_Modeling_Process)

## STRIDE

Seis preguntas para hacer en cada frontera, para que no veas solo el ataque que ya conoces.

**Forma**

```text
Spoofing                can someone pretend to be another?
Tampering               can someone change what they should not?
Repudiation             can someone do it and deny it later?
Information disclosure  can someone read what they should not?
Denial of service       can someone stop it for the others?
Elevation of privilege  can someone do more than their role allows?
```

**Ejemplo**

```text
F5, notice of a delivery
S: anyone who knows the address sends a false notice, and an order looks delivered
R: without a record of the sender, nobody can show who sent it
```

**Cuidado:** Las letras están para hacerte preguntar. No gastes la reunión decidiendo a qué letra pertenece una amenaza.

**Aprende:** [Encontrar amenazas con STRIDE](../../modules/m01/finding-threats-with-stride/README.es.md) · [Documentación](https://learn.microsoft.com/en-us/azure/security/develop/threat-modeling-tool-threats)

## Risk Order

Pone las amenazas en orden por impacto y facilidad, con el motivo por escrito, y le da una decisión a cada una.

**Forma**

```text
threat | impact, because ... | ease, because ... | reduce, avoid, transfer or accept
```

**Ejemplo**

```text
T5, becomes staff | high: the data of every company | high: a login and one extra field | reduce, first
```

**Cuidado:** El motivo vale más que el nivel. Un número con decimales parece medido, y sigue siendo una opinión. Aceptar un riesgo es decisión de quien responde por el negocio.

**Aprende:** [Ordenar por riesgo](../../modules/m01/ordering-by-risk/README.es.md) · [Documentación](https://community.owasp.org/OWASP_Risk_Rating_Methodology)

## Security Requirement

Una frase que convierte una amenaza en algo que una prueba, o una persona, puede responder con sí o no.

**Forma**

```text
WHO, who does WHAT, receives WHICH ANSWER, with WHICH EFFECT
```

**Ejemplo**

```python
def test_a_supplier_does_not_open_the_order_of_a_competitor(log_in):
    answer = log_in("ana").get("/orders/3")
    assert answer.status_code == 404
    assert "Wooden pallets" not in answer.text
```

**Cuidado:** "El acceso debe ser seguro" no puede ser falso, así que nadie puede comprobarlo. Escribe también lo que debe seguir funcionando, o un portal que rechaza a todos pasa.

**Aprende:** [Requisitos de seguridad](../../modules/m01/security-requirements/README.es.md) · [Documentación](https://asvs.owasp.org/)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Siguiente: Defensas contra inyección](../injection-defenses/README.es.md)
