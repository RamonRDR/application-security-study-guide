# Preparar el entorno

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Instalar los paquetes bloqueados y ejecutar el portal solo en tu equipo

## Prerrequisitos

[El portal Stockgate](../the-stockgate-portal/README.es.md) y [Python 3.12](https://www.python.org/downloads/) o posterior. Ningún servidor de base de datos y ningún contenedor: SQLite viene con Python.

## Conceptos

Vas a trabajar en una copia, en una carpeta tuya llamada `my-stockgate`. La carpeta de la guía queda como está, así que siempre puedes comparar.

Dos protecciones ya están en esta preparación, y vale la pena conocer ambas por su nombre:

- **Paquetes bloqueados.** `requirements/dev.txt` tiene la versión exacta de cada paquete y un hash, que es una huella digital de su contenido. Con `--require-hashes`, pip rechaza un archivo distinto del que probamos, aunque tenga el mismo nombre y la misma versión.
- **Dirección local.** Un servidor escucha en una dirección. En `127.0.0.1`, solo llegan a él los programas del mismo equipo. En `0.0.0.0`, escucha en todas las redes del equipo, y la persona de la mesa de al lado en un café también puede llegar. Stockgate se inicia en la primera y además rechaza cualquier petición que no venga de tu equipo.

## Ejemplos

Abre una terminal en la carpeta que contiene `application-security-study-guide`, no dentro de ella. Estos comandos funcionan en Bash y en PowerShell. Si `python` no existe en tu equipo Linux o macOS, usa `python3` para crear el entorno:

```bash
cp -r application-security-study-guide/stockgate/0.1 my-stockgate
cp -r application-security-study-guide/stockgate/requirements my-stockgate/
cd my-stockgate
python -m venv .venv
```

Activa el entorno. En Bash:

```bash
source .venv/bin/activate
```

En PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Instala los paquetes, ejecuta las pruebas e inicia el portal:

```bash
python -m pip install --require-hashes -r requirements/dev.txt
python -m pytest -q
python -m app
```

La terminal queda ocupada. Abre `http://127.0.0.1:8000` en un navegador, ve a `/login` e inicia sesión como `ana`, con la contraseña `ana-practice`. Ctrl+C en la terminal detiene el portal.

## Resultados esperados

Las pruebas pasan. El tiempo cambia en cada ejecución:

```text
....................................                                     [100%]
36 passed in 1.34s
```

Lee este resultado con cuidado. Las 36 pruebas dicen que el portal hace su trabajo, y el portal tiene 22 fallos. Las pruebas que solo comprueban el uso normal no ven ninguno.

Al iniciarse, el portal muestra la dirección, y es la local:

```text
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

Antes de iniciar sesión, la primera página responde `{"detail":"Log in first"}`. Después, Ana ve dos pedidos, ambos de Serra Azul. Los comandos se ejecutaron en Linux. El proyecto ejecuta las pruebas y el portal también en Windows, en cada cambio, pero la activación con PowerShell no se ejecutó allí.

## Errores comunes

"No module named app": no estás en la carpeta `my-stockgate`. "No module named pytest" o "No module named uvicorn": el entorno no está activo en esta terminal. PowerShell se niega a ejecutar `Activate.ps1`: permítelo solo para esta ventana, con `Set-ExecutionPolicy -Scope Process RemoteSigned`. "Address already in use": otra copia del portal sigue en ejecución. Una carpeta `my-stockgate/0.1`: la carpeta `my-stockgate` ya existía cuando copiaste. Bórrala y copia de nuevo.

## Seguridad

No cambies `127.0.0.1` para ver el portal en el teléfono y no uses un servicio que da una dirección pública a un programa local. Las contraseñas de la práctica son públicas. No escribas una tuya en el portal: su base de datos guarda contraseñas de forma débil, a propósito.

## Actividad guiada

1. Con el portal en ejecución, encuentra la carpeta `data` dentro de `my-stockgate`. Cambia el teléfono de Ana en la página "Profile". Detén el portal, inícialo otra vez y mira el perfil. ¿Qué pasó con el cambio y con tu sesión?
2. Detén el portal, borra la carpeta `data` e inícialo otra vez. ¿Qué cambió ahora?
3. Abre `app/main.py` y encuentra la función `is_local`. ¿Qué dos cosas comprueba? ¿Qué recibe el visitante cuando una de ellas está mal?

Compara con la [respuesta](../answers/README.es.md#preparar-el-entorno).

## Resumen

Una copia tuya, paquetes bloqueados y una dirección local: ese es todo el laboratorio. Borra la carpeta `data` siempre que quieras volver al principio. Las pruebas que pasan dicen que el portal funciona, no que es seguro.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: El portal Stockgate](../the-stockgate-portal/README.es.md) · [Siguiente: Seguir una petición](../following-a-request/README.es.md)
