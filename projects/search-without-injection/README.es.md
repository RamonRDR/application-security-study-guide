# Búsqueda sin inyección

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Demostrar y corregir la inyección de SQL en la búsqueda de un catálogo pequeño.

**Nivel:** Junior · **Tiempo:** 3-4 horas · **Antes:** [Inyección de SQL en el portal](../../modules/m02/sql-injection-in-the-portal/README.es.md)

## Contexto

Un vivero de plantas tiene un catálogo público. El visitante busca por una parte del nombre, elige una categoría y ordena la lista. El servicio también cuenta los resultados para el botón de la página. Dos personas lo escribieron, en momentos diferentes, y cada una armó el SQL a su manera.

Ayer una clienta buscó `lion's` y vio un error. El dueño te pide corregir "el problema del apóstrofo". Sospechas que es más grande: la misma base de datos tiene plantas que nadie anunció todavía y los teléfonos de los productores.

Primero demuestra el fallo con pruebas tuyas. Después corrígelo, en cada lugar que recibe un texto del visitante.

## Requisitos

1. `GET /plants` recibe `term`, `category`, `sort` y `direction`, todos opcionales. `GET /plants/count` recibe `term` y `category`. Los nombres y el formato de las respuestas no cambian.
2. Ningún texto del visitante cambia la consulta. Un texto que no está en ningún nombre, tenga lo que tenga, no encuentra nada y recibe 200.
3. `%`, `_` y `\` en el término son caracteres comunes: `100%` encuentra solo un nombre con `100%`.
4. `sort` es `name`, `price` o `newest`, y `direction` es `asc` o `desc`. Sin ellos, la lista es por `name` y `asc`. Cualquier otro valor, también uno vacío, recibe 422.
5. Una búsqueda honesta sigue funcionando: las mayúsculas no importan, se encuentran los apóstrofos y palabras como `select`, una categoría vacía significa todas, y una desconocida da una lista vacía. Las dos rutas coinciden en el número.
6. Tus pruebas, en la carpeta `tests`, pasan con tu corrección y fallan con el `app/plants.py` original o con el `app/count.py` original. Conserva un `router` en estos dos archivos, para que el verificador pueda poner los antiguos.

## Inicio

Ejecuta los dos comandos en la carpeta de la guía, con el entorno de tu Stockgate activo. El primero crea el proyecto al lado de la guía. El segundo lo comprueba tantas veces como quieras, y nunca lo cambia:

```bash
python practice/exercise.py start m09/search-without-injection ../search-without-injection
python practice/exercise.py check m09/search-without-injection ../search-without-injection
```

En la carpeta nueva, `python -m app` inicia el servicio en `http://127.0.0.1:8010`, y Ctrl+C lo detiene. Lo que guarda queda en la carpeta `data`. Detén el servicio y borra esa carpeta para empezar de nuevo.

Tus pruebas se ejecutan con `python -m pytest -q`. El archivo `tests/conftest.py` ya tiene un `client`. Para una primera mirada, abre esta dirección en el navegador y después reemplaza `rose` por un texto tuyo:

```text
http://127.0.0.1:8010/plants?term=rose
```

Haz una lista de los textos del visitante que llegan al SQL, en los dos archivos, antes de escribir la primera prueba. Son seis.

## Qué ve el verificador

El verificador envía comillas, comentarios, comodines y opciones que no existen a las dos rutas, y después busca como un visitante honesto. Cuando todo pasa, ejecuta tus pruebas, y las ejecuta otra vez con cada archivo original en su lugar.

No puede ver si la consulta es fácil de leer, si la próxima ruta también estará bien, ni si una prueba tuya falla por el motivo que dice su nombre. Usa la rúbrica para esto, y solo entonces abre la [solución](solution/README.es.md).

## Rúbrica

| Criterio | Falta trabajo | Bien | Muy bien |
|---|---|---|---|
| Demostración | Una prueba con un apóstrofo | Cada lugar de las dos rutas tiene una prueba que antes fallaba | Los nombres de las pruebas dicen qué alcanzaría un visitante |
| Causa | Limpia o duplica caracteres | Los valores van como parámetros, y las columnas vienen del código | Ningún texto de un visitante llega al texto del SQL, y eso se ve de un vistazo |
| Una sola regla | Cada ruta tiene sus condiciones | Las dos rutas comparten las condiciones | Una tercera ruta las recibiría sin copiar |
| Uso honesto | Algún texto honesto dejó de funcionar | Los apóstrofos, `%` y las palabras comunes funcionan | Las pruebas también protegen el uso honesto |

## Extensiones

1. El dueño quiere buscar en el nombre y en la categoría con el mismo campo. ¿Qué cambia y qué se queda?
2. Incluso con una consulta perfecta, este servicio puede leer los teléfonos de los productores. ¿Cómo limitarías lo que puede alcanzar el próximo error?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Siguiente: Pedidos solo para su dueño](../orders-only-for-their-owner/README.es.md)
