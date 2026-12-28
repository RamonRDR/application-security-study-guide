# Envío de documentos

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Recibir, guardar y entregar documentos sin confiar en su nombre, tipo o tamaño.

**Nivel:** Mid-level · **Tiempo:** 6-8 horas · **Antes:** [Recibir archivos](../../modules/m07/receiving-files/README.es.md), [Rutas que escapan](../../modules/m07/paths-that-escape/README.es.md)

## Contexto

Una oficina de contabilidad pide a los clientes facturas y fotos de recibos. Un prototipo los recibe, y debía durar una semana. Guarda cada archivo con el nombre que dio el cliente, cree en el final de ese nombre y muestra el archivo en el navegador.

El cuerpo de la petición es el propio archivo, sin formulario. Es una forma común de que una aplicación envíe un documento, y aquí tiene una ventaja: tu código ve cada trozo cuando llega, antes de que alguien lo guarde.

El dueño quiere abrirlo a 400 clientes el lunes. El login y las listas por persona ya están bien. El resto es tu trabajo, casi todo en `app/documents.py`.

## Requisitos

1. `POST /documents?name=` recibe el documento en el cuerpo y responde 201 con `{"id"}`. `GET /documents` lista `id`, `name`, `type` y `size` de los documentos propios, `GET /documents/{id}` entrega uno, y `DELETE /documents/{id}` responde 204. Un documento de otra persona es 404.
2. Entran tres tipos: PDF, PNG y JPEG. Los primeros bytes deciden el tipo, que es `application/pdf`, `image/png` o `image/jpeg`, y el final del nombre tiene que coincidir: `.pdf`, `.png`, `.jpg` o `.jpeg`, también en mayúsculas. Todo lo demás recibe 415.
3. Un documento tiene como máximo `largest` bytes. El servicio los cuenta mientras llegan, digan lo que digan los encabezados, se detiene en el primer trozo que se pasa y responde 413.
4. Cada persona tiene como máximo `most` documentos y `space` bytes en total. Por encima de eso, 409, también cuando dos documentos de una persona llegan al mismo tiempo. Un documento lento no detiene a los demás. Borrar devuelve el espacio.
5. El nombre solo se muestra. Tiene de 1 a 100 caracteres, todos imprimibles, o recibe 422. Vuelve como se escribió, con acentos, comillas y también `../`. Dos documentos pueden tener el mismo nombre.
6. Los archivos quedan en la carpeta `files` de los datos. Sus nombres en el disco son aleatorios, con 16 caracteres o más, y no dicen nada sobre la persona o el documento.
7. Después de cualquier rechazo, de un visitante que se va a la mitad o de un borrado, no queda ningún archivo en el disco.
8. Un documento entregado tiene su tipo, `Content-Disposition: attachment` con el nombre, y `X-Content-Type-Options: nosniff`.

## Inicio

Ejecuta los dos comandos en la carpeta de la guía, con el entorno de tu Stockgate activo. El primero crea el proyecto al lado de la guía. El segundo lo comprueba tantas veces como quieras, y nunca lo cambia:

```bash
python practice/exercise.py start m09/document-upload ../document-upload
python practice/exercise.py check m09/document-upload ../document-upload
```

En la carpeta nueva, `python -m app` inicia el servicio en `http://127.0.0.1:8010`, y Ctrl+C lo detiene. Lo que guarda queda en la carpeta `data`. Detén el servicio y borra esa carpeta para empezar de nuevo.

Los tokens son `practice-ines` y `practice-tomas`. Con el servicio en marcha, abre Python en otra terminal, con el mismo entorno, y envía una página que dice ser un documento:

```python
import httpx2
ines = httpx2.Client(base_url="http://127.0.0.1:8010", headers={"Authorization": "Bearer practice-ines"})
print(ines.post("/documents", params={"name": "../moved.pdf"}, content=b"<h1>practice</h1>").text)
```

Después mira la carpeta `data`. El prototipo tiene un límite del ejercicio que rechaza una ruta fuera de esa carpeta, para que un intento nunca toque tus archivos. No es la corrección, y se va con ella.

## Qué ve el verificador

El verificador usa límites pequeños. Envía algunos documentos trozo a trozo, para saber cuántos trozos tomaste, para irse a la mitad y para dejar que un segundo documento termine mientras llega el primero. Después de cada rechazo, mira el disco.

No ve qué pasa si la máquina se detiene entre el archivo y la tabla, y no abre un PDF. Piensa en los dos antes de leer la [solución](solution/README.es.md).

## Rúbrica

| Criterio | Falta trabajo | Bien | Muy bien |
|---|---|---|---|
| Nombre | Se limpia y se usa en el disco | Es solo un texto de la tabla | Ninguna función que toca el disco lo recibe |
| Recursos | Mide al final | Cuenta mientras llega | Rechaza pronto a quien ya está lleno y decide otra vez al final |
| Limpieza | Algún rechazo deja un archivo | Un solo lugar limpia después de cada salida | Sabes qué fallo todavía deja un archivo y cómo encontrarlo |
| Lector | El navegador puede mostrar el documento | Adjunto, tipo correcto y `nosniff` | Sabes decir qué puede hacerle todavía un documento a quien lo abre |

## Extensiones

1. La máquina se detiene justo después de escribir el archivo y antes de guardar la línea. ¿Qué queda, y cómo lo encuentras?
2. Un visitante envía un byte por minuto. ¿Cuál de tus límites lo detiene?
3. La oficina quiere ver las fotos dentro de la página, sin guardarlas. ¿Qué cambias?

---

[Guía](../../docs/localized/README.es.md) · [Solución](solution/README.es.md) · [Anterior: Servicio de recuperación de contraseña](../password-reset-service/README.es.md) · [Siguiente: Receptor de webhook firmado](../signed-webhook-receiver/README.es.md)
