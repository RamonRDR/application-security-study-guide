# Comprobaciones de seguridad en el pipeline

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Objetivo

Elegir qué comprobaciones de seguridad detienen un cambio y cuáles solo informan

## Prerrequisitos

[Una lista de componentes](../a-list-of-components/README.es.md). En esta lección solo lees el workflow: tu carpeta no está en GitHub, y nada aquí te pide ponerla allí.

## Conceptos

Ahora tienes pruebas, un analizador, una auditoría y una lista de componentes. Todos dependen de que alguien recuerde ejecutarlos, y la gente olvida más el día de la prisa. Así que un pipeline los ejecuta en cada cambio. Entonces llega la pregunta más difícil: cuando una comprobación falla, ¿se detiene el cambio?

Detener tiene un precio. Una comprobación que detiene cambios buenos le enseña a la gente a esquivarla, y entonces tampoco detiene los malos. Una comprobación puede detener cuando las tres respuestas son sí:

1. ¿El resultado depende solo del cambio? El mismo código debe dar la misma respuesta hoy y mañana.
2. ¿Quien hizo el cambio puede corregirlo ahora, en ese cambio?
3. ¿Es un resultado negativo casi siempre un problema real?

Todo lo demás informa. Pero la información sin lector es ruido, así que cada comprobación que solo informa necesita el nombre de quien la lee y el plazo.

## Ejemplos

Abre `stockgate/1.0/.github/workflows/security.yml` en el clon. Tiene dos jobs. Estos son los comandos que deciden:

| Job | Comando | Depende de | Decisión |
|---|---|---|---|
| `checks` | `python -m pytest -q` | Del cambio | Detiene |
| `checks` | `bandit -q -r app` | Del cambio | Detiene |
| `packages` | `pip-audit` en `runtime.txt` | De la lista pública de ese día | Informa |

¿Por qué la auditoría solo informa? Si detuviera cambios, un fallo publicado esta mañana frenaría a un colega que solo corrige un texto, y la corrección quizá ni exista todavía. Por el mismo motivo, la auditoría también se ejecuta todos los lunes: un paquete sin ningún cambio puede tener un fallo conocido nuevo.

El archivo no dice qué job es obligatorio. Eso es una configuración del repositorio, los [required status checks](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) de una rama protegida. Sin ella, los dos jobs solo informan.

El pipeline ejecuta código de otras personas, así que también es un objetivo. Busca estas líneas:

- `permissions: contents: read`: un job atacado no puede cambiar el repositorio.
- `uses: actions/checkout@` y 40 caracteres: exactamente este código, y no un nombre como `v7`, que su dueño puede mover.
- `persist-credentials: false`: el token del job no queda disponible para los pasos siguientes.
- `--require-hashes` y `timeout-minutes`: los paquetes que probamos, y un final para un job colgado.

Los comandos son los mismos que tienes, así que ejecuta el job obligatorio en tu equipo:

```bash
python -m pytest -q
.venv-tools/bin/bandit -q -r app
echo $?
```

En PowerShell, la última línea es `echo $LASTEXITCODE`.

## Resultados esperados

Las pruebas pasan, y Bandit termina con `0`, después de las cuatro decisiones de la primera lección. Antes de ellas terminaba con `1`, y el job detendría todos los cambios, incluso los buenos. Ejecutamos los comandos de los dos jobs en Linux, con la etapa 1.0, y no el workflow en GitHub.

## Errores comunes

Activar un analizador como obligatorio el primer día, con 200 hallazgos viejos: decide antes los viejos, o empieza solo informando. Hacer que una comprobación pase con `|| true`: queda verde para siempre y no dice nada. Poner un secreto de producción en un job que ejecuta el código de cualquier cambio. Contar comprobaciones como si más fuera siempre más seguro: diez que nadie lee protegen menos que dos.

## Seguridad

El log de un job en un repositorio público lo puede leer cualquiera. Un hallazgo ahí le cuenta al mundo dónde está el fallo, antes de que lo corrijas. No imprimas secretos y piensa en quién ve los informes.

## Actividad guiada

1. Para cada comprobación, elige entre detener el cambio, informar o quedar fuera del pipeline. Escribe el motivo, y quién la lee cuando solo informa: (a) la prueba de la tabla de roles de M04; (b) una búsqueda de claves en las líneas del cambio; (c) una página que mide qué tan "seguro" es el código, de 0 a 100; (d) los hashes de los paquetes; (e) un ataque de 40 minutos contra una copia de prueba del portal; (f) una regla del analizador que se equivocó en 9 de sus últimos 10 avisos.
2. El job `packages` lleva tres semanas en rojo, y todos hacen merge de todos modos. Un colega propone hacerlo obligatorio, "para que se lo tomen en serio". Otro propone borrarlo. ¿Qué haces, hoy y después de hoy?

Compara con la [respuesta](../answers/README.es.md#comprobaciones-de-seguridad-en-el-pipeline).

## Resumen

El pipeline recuerda lo que la gente olvida. Una comprobación detiene un cambio cuando el resultado depende solo del cambio, quien lo hizo puede corregirlo y rara vez se equivoca. Las demás informan a una persona con nombre y plazo. El propio pipeline necesita pocos permisos y versiones fijas.

## Navegación

[Guía](../../../docs/localized/README.es.md) · [Anterior: Una lista de componentes](../a-list-of-components/README.es.md) · [Siguiente: Eventos que merecen una alerta](../events-worth-an-alert/README.es.md)
