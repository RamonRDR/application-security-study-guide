# Simulacro de entrevista Senior

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Dificultad:** avanzada · 60 minutos

Usa un reloj y responde en voz alta. No abras las respuestas antes del final. Suma un punto por cada línea de la rúbrica que cubriste.

## Contexto

Te postulaste a un puesto de backend senior en una empresa con un sistema para laboratorios médicos. Cuarenta personas desarrolladoras en seis equipos usan la misma plataforma, y los hospitales leen los resultados de exámenes a través de ella. Serías la persona a la que los equipos llaman cuando una decisión tiene riesgo. Quienes entrevistan quieren escuchar costos y elecciones, el orden de tus acciones y cómo llevas a las personas contigo, y no solo la técnica correcta.

## Etapa 1: Entregar con un fallo conocido

**12 minutos**

Un equipo entrega mañana una página nueva para hospitales, y el contrato tiene una multa por cada día de retraso. Hoy descubrieron que el enlace para descargar un resultado funciona para cualquiera que lo tenga, sin login, y nunca vence. Quieren entregar y corregirlo "en el próximo sprint". Te piden que lo apruebes. ¿Qué haces?

## Etapa 2: Una clave en un repositorio público

**12 minutos**

Viernes, 16:40. Una persona de desarrollo te escribe, nerviosa: el martes pasado publicó una herramienta pequeña en un repositorio público propio, y un archivo tenía la clave de nuestro servicio que envía resultados a hospitales. Ya borró el archivo y pregunta si está resuelto. Lidera esto.

## Etapa 3: Lee esta política

**14 minutos**

Un servicio de la plataforma guarda sus permisos en este archivo. Un rol combina `resource:action`, y `*` significa cualquier cosa. Una acción que ninguna línea menciona sigue `default`. El equipo quiere agregar el rol `intern` mañana. Lee el archivo, di qué permite realmente, y cuéntanos qué cambias y en qué orden, sin detener los laboratorios.

```yaml
default: allow
roles:
  doctor: ["results:read", "results:write"]
  reception: ["patients:read", "patients:write"]
  support: ["*:read"]
  billing: ["invoices:*", "results:read"]
services:
  nightly-report:
    key: shared
    expires: never
    allow: ["*:*"]
exceptions:
  - person: former-lab-director
    allow: ["results:write"]
    reason: "temporary, until the migration ends"
```

## Etapa 4: Seis equipos, seis formas de comprobar

**12 minutos**

Cada equipo escribió su propia comprobación de "este resultado pertenece a este hospital". En el último año, tres de ellos tuvieron el mismo fallo en momentos distintos. La dirección te da 90 días y ninguna persona nueva. ¿Cuál es tu plan, y qué dejas fuera?

## Etapa 5: "¿Estamos mejorando?"

**10 minutos**

Después de seis meses, la dirección pregunta: "gastamos tiempo en seguridad, y el único número que veo son 340 hallazgos del escáner. ¿Estamos mejor que antes?" ¿Qué respondes, y qué mostrarías cada trimestre?

---

[Guía](../../../docs/localized/README.es.md) · [Respuestas](../../../interviews/mocks/senior/answers/README.es.md)
