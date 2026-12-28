# Revisar el control de acceso

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Revisar los permisos de un servicio e informar cada hallazgo con su evidencia

## Prerrequisitos

[Probar cada rol](../testing-every-role/README.es.md).

## Conceptos

Hasta ahora tenías una lista de fallos y un verificador. En una revisión no tienes ninguno de los dos. Otro equipo te da un servicio y pregunta: "¿están bien los permisos?". Leer el código de la primera a la última línea no funciona bien, porque el ojo cree lo que lee. Empieza por las reglas y busca el lugar donde se aplica cada una:

1. **Reglas.** Escribe quién puede hacer qué, en las palabras del negocio. Si nadie sabe decirlo, ese es el primer hallazgo.
2. **Direcciones.** Enumera todas, desde el código y no desde las pantallas.
3. **Preguntas.** Para cada dirección: ¿qué rol, registro de quién, qué campos, en qué estado? ¿Y de dónde viene cada respuesta, de la sesión o del visitante?
4. **Demostración.** Envía la petición. Una sospecha sin demostración entra en el informe como pregunta.

Cada hallazgo tiene cuatro partes: el lugar, la demostración que cualquiera puede repetir, el impacto en personas reales y la corrección. Escribe también lo que comprobaste y encontraste bien. "No encontré nada aquí" es útil cuando dice qué intentaste. "El servicio es seguro" no lo es, porque ninguna revisión puede demostrarlo.

## Ejemplos

El servicio de esta lección controla las reservas de los muelles de descarga de Nortefrio. Es un archivo pequeño y no abre la red. Copia su carpeta, en la carpeta que contiene `application-security-study-guide`:

```bash
cp -r application-security-study-guide/practice/m04/reviewing-access-control my-review
cd my-review
python service.py rosa GET "/bookings/1"
python service.py rosa GET "/bookings/3"
python service.py noa GET "/bookings"
```

Las reglas están en las primeras líneas de `service.py`. Rosa y Davi conducen para dos transportistas, Mara hace la planificación, y Noa está en formación y todavía no puede hacer nada. Cada comando es una petición, y los datos empiezan de nuevo cada vez. Mira la función detrás del tercer comando:

```python
def list_bookings(person, form):
    found = BOOKINGS.values()
    if person["role"] == "driver":
        found = [booking for booking in found if booking["carrier"] == person["carrier"]]
    return 200, list(found)
```

## Resultados esperados

```text
200 [{"carrier": "Rota Sul", "hour": 9, "cargo": "Frozen fish", "state": "booked"}]
404 "No such booking"
200 [{"carrier": "Rota Sul", "hour": 9, "cargo": "Frozen fish", "state": "booked"}, {"carrier": "Rota Sul", "hour": 7, "cargo": "Ice", "state": "arrived"}, {"carrier": "Via Norte", "hour": 11, "cargo": "Vaccines", "state": "booked"}]
```

Las dos primeras respuestas son correctas. La tercera es un hallazgo, y así se informa:

| Parte | Hallazgo 1 |
|---|---|
| Lugar | `list_bookings`, dirección `GET /bookings` |
| Demostración | `python service.py noa GET "/bookings"` muestra las tres reservas. La regla dice que quien está en formación no puede hacer nada |
| Impacto | Cualquier rol que no sea `driver`, también uno creado el año que viene, lee la carga y los horarios de todos los transportistas |
| Corrección | Preguntar a `may_reach` por cada reserva, sea cual sea el rol. Un rol desconocido recibe entonces una lista vacía |

## Errores comunes

Informar todo lo que parece extraño: `opening_hours` no tiene comprobación, y la regla dice que es público. Escribir "control de acceso roto" como título: el equipo no sabe qué cambiar. Detenerse en el primer hallazgo de una función. Confiar en un buen nombre, como `may_reach`, sin mirar quién lo llama, y con qué.

## Seguridad

Un informe de fallos abiertos también es un secreto hasta que se cierren. Envíalo solo a quienes los van a corregir, por un canal privado, y usa datos inventados en la demostración. No hagas una demostración que borre algo en un sistema en uso: di cómo verlo en una copia.

## Actividad guiada

1. Revisa el resto de `service.py`. Escribe un hallazgo con las cuatro partes para cada problema que puedas demostrar y ponlos en orden: ¿qué debe corregir primero el equipo? Un campo va al final del comando, como en `carrier="Rota Sul" hour=15`. No abras `fixed.py` todavía.
2. Escribe la sección "Lo que comprobé y encontré bien", para al menos dos direcciones, con las peticiones que intentaste.
3. Repara tu `service.py` y repite cada demostración. Después haz un uso normal de cada rol: ¿todos pueden seguir trabajando?

Compara con la [respuesta](../answers/README.es.md#revisar-el-control-de-acceso).

## Resumen

Revisa desde las reglas hacia el código: enumera las direcciones, haz las mismas preguntas a cada una y demuestra lo que encuentres con la petición más pequeña. Informa el lugar, la demostración, el impacto y la corrección, y di también qué comprobaste y encontraste bien.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Probar cada rol](../testing-every-role/README.es.md)
