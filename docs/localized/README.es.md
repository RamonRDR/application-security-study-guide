# Application Security Study Guide

[English](../../README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

<div align="center">

### Estudia. Comprende. Practica.

<img src="../assets/learning-hub/banner.png" alt="Ramon Rodriguez Learning Hub, Application Security Study Guide. Escudo magenta con una marca de verificación dentro de llaves de código y hexágono cian, con un libro abierto. Estudia. Comprende. Practica." width="100%" />

<p align="center"><strong>Elige tu idioma</strong><br/><sub>Disponible en 3 idiomas</sub></p>
<p align="center">
  <a href="../../README.md"><img src="../assets/language-badges/language-en-v2.svg" alt="English (EN)" width="207" height="34" /></a>
  <a href="README.pt-BR.md"><img src="../assets/language-badges/language-pt-br-v2.svg" alt="Português do Brasil (PT-BR)" width="207" height="34" /></a>
  <a href="README.es.md"><img src="../assets/language-badges/language-es-v2.svg" alt="Español (ES)" width="207" height="34" /></a>
</p>

<!-- learning-hub:start -->
<p align="center"><strong>Ramon Rodriguez Learning Hub</strong><br/><sub>Estudia. Comprende. Practica.</sub></p>
<p align="center"><a href="https://github.com/RamonRDR/learning-hub/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/badge-es.svg" alt="Explora Learning Hub" width="207" height="34" /></a></p>
<p align="center">
  <a href="https://github.com/RamonRDR/python-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-python-es.svg" alt="Estudia Python" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/git-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-git-es.svg" alt="Estudia Git" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/sql-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-sql-es.svg" alt="Estudia SQL" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/terminal-cli-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-terminal-es.svg" alt="Estudia Terminal" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/http-api-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-http-api-es.svg" alt="Estudia HTTP &amp; API" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/fastapi-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-fastapi-es.svg" alt="Estudia FastAPI" width="207" height="34" /></a>
  <a href="https://github.com/RamonRDR/software-testing-study-guide/blob/main/docs/localized/README.es.md"><img src="../assets/learning-hub/study-software-testing-es.svg" alt="Estudia Software Testing" width="207" height="34" /></a>
  <a href="README.es.md" title="Guía actual"><img src="../assets/learning-hub/study-application-security-es.svg" alt="Estudia Application Security (Guía actual)" width="207" height="34" /></a>
  <br/><sub>Guía actual: Application Security</sub>
</p>
<p align="center"><a href="../specs/project-foundation/overlap-map.es.md">Lo que ya enseñan las otras guías</a></p>
<!-- learning-hub:end -->

<p align="center"><sub>Creado y mantenido por Ramon Rodriguez</sub></p>
<p align="center">
  <a href="https://www.linkedin.com/in/ramon-e-rodriguez/"><img alt="LinkedIn" src="https://img.shields.io/badge/LinkedIn-0A66C2" /></a>
  <a href="https://ramonrodriguez.com.br/"><img alt="Portfolio" src="https://img.shields.io/badge/Portfolio-334155" /></a>
  <a href="https://rdrlabs.com.br/"><img alt="RDR Labs" src="https://img.shields.io/badge/RDR%20Labs-0F766E" /></a>
  <a href="https://github.com/RamonRDR"><img alt="GitHub" src="https://img.shields.io/badge/GitHub-24292F" /></a>
</p>

<hr />

<!-- technical-badges:start -->
<p align="center"><strong>Tecnología e integración continua</strong></p>
<p align="center">
  <a href="../../.github/workflows/quality.yml"><img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB" /></a>
  <a href="../adr/0010-platform-compatibility.es.md"><img alt="CI runners Ubuntu · Windows" src="https://img.shields.io/badge/CI%20runners-Ubuntu%20%C2%B7%20Windows-334155" /></a>
  <a href="../../LICENSE"><img alt="License MIT" src="https://img.shields.io/badge/License-MIT-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/workflows/quality.yml"><img alt="GitHub Actions Quality" src="https://github.com/RamonRDR/application-security-study-guide/actions/workflows/quality.yml/badge.svg?branch=main" /></a>
</p>

<hr />

<p align="center"><strong>Herramientas y dependencias</strong></p>
<p align="center">
  <a href="../../stockgate/requirements/runtime.in"><img alt="FastAPI 0.169.1" src="https://img.shields.io/badge/FastAPI-0.169.1-176B87" /></a>
  <a href="../../stockgate/requirements/runtime.in"><img alt="Jinja2 3.1.6" src="https://img.shields.io/badge/Jinja2-3.1.6-176B87" /></a>
  <a href="../../stockgate/requirements/runtime.in"><img alt="Uvicorn 0.58.0" src="https://img.shields.io/badge/Uvicorn-0.58.0-176B87" /></a>
  <a href="../../stockgate/1.0/app/database.py"><img alt="SQLite comes with Python" src="https://img.shields.io/badge/SQLite-comes%20with%20Python-176B87" /></a>
  <a href="../adr/0003-dependency-policy.es.md"><img alt="Actions full commit SHA" src="https://img.shields.io/badge/Actions-full%20commit%20SHA-176B87" /></a>
</p>

<hr />

<p align="center"><strong>Pruebas y ejecución</strong></p>
<p align="center">
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Repository tests 120 PASS" src="https://img.shields.io/badge/Repository%20tests-120%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Stockgate 1.0 tests 256 PASS" src="https://img.shields.io/badge/Stockgate%201.0%20tests-256%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Exercise proofs 166 PASS" src="https://img.shields.io/badge/Exercise%20proofs-166%20PASS-2E7D32" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Proved quizzes 16 PASS" src="https://img.shields.io/badge/Proved%20quizzes-16%20PASS-2E7D32" /></a>
</p>

<hr />

<p align="center"><strong>Documentación e integridad del repositorio</strong></p>
<p align="center">
  <a href="../curriculum.es.md"><img alt="Documentation EN · PT-BR · ES" src="https://img.shields.io/badge/Documentation-EN%20%C2%B7%20PT--BR%20%C2%B7%20ES-176B87" /></a>
  <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959"><img alt="Curriculum PASS" src="https://img.shields.io/badge/Curriculum-PASS-2E7D32" /></a>
  <a href="../learning-hub/handoff.es.md"><img alt="Integration contract schema 1" src="https://img.shields.io/badge/Integration%20contract-schema%201-176B87" /></a>
</p>

<hr />

<p align="center"><strong>Ingeniería y desarrollo</strong></p>
<p align="center">
  <a href="../../projects/search-without-injection/README.es.md"><img alt="Practical projects 8" src="https://img.shields.io/badge/Practical%20projects-8-A21CAF" /></a>
  <a href="../../reference/README.es.md"><img alt="Reference entries 100" src="https://img.shields.io/badge/Reference%20entries-100-A21CAF" /></a>
  <a href="../specs/project-foundation/specification.es.md"><img alt="SDD Specifications" src="https://img.shields.io/badge/SDD-Specifications-A21CAF" /></a>
</p>

<sub>Registro verificado: <a href="https://github.com/RamonRDR/application-security-study-guide/actions/runs/52395621959">GitHub Actions run 52395621959</a>, main d5bda17, árbol aecb788f, 28/12/2026 UTC. Los números son de esa ejecución en Ubuntu, no en vivo. En Windows, los defectos plantados de los ejercicios no se ejecutan. Los grupos son diferentes: no sumes los números.</sub>
<!-- technical-badges:end -->

</div>

Una guía gratuita e independiente de seguridad defensiva de aplicaciones para quienes desarrollan backend, en inglés, portugués y español. Recibes un portal con fallos plantados. Demuestras cada fallo con una prueba, corriges su causa y muestras que el ataque se detuvo, siempre en tu propio equipo. El proyecto es Stockgate, el portal de proveedores de una empresa ficticia, con Python, FastAPI y SQLite.

> **Aviso:** la carpeta `stockgate` y los ejercicios tienen fallos a propósito. Ejecútalos solo en tu equipo, no los publiques nunca y nunca pruebes un sistema sin el permiso de su dueño.

**Estado:** en desarrollo. Los 12 módulos están publicados, y la versión 1.0.0 todavía no se ha lanzado.

## Cómo estudiar

Empieza por M00 y sigue el orden de la tabla de abajo. El [currículo completo](../curriculum.es.md) lista todas las entradas. Trabajas en tu propia copia del primer portal, que tiene 22 fallos, y la haces más segura en cada lección. La carpeta `stockgate` tiene el código terminado de siete etapas, así que puedes compararlo con el tuyo o empezar de nuevo desde cualquier punto. Después de una corrección, un [verificador](../../practice/check.py) ataca tu copia y luego la usa de las formas normales, porque una defensa que rompe el portal no es una corrección. Solo después abre las respuestas del módulo.

Después de las lecciones, usa M09 para los proyectos, M10 para consulta y M11 para quizzes, desafíos y simulacros de entrevista.

## Prerrequisitos

Necesitas lo básico de Python, SQL, HTTP, FastAPI y pruebas automatizadas. La guía no lo enseña de nuevo: la página [Qué enseñan ya las otras guías](../specs/project-foundation/overlap-map.es.md) dice dónde repasar cada tema. Git, los contenedores y GitHub Actions ayudan en algunas lecciones.

Para hacer los ejercicios, necesitas Python 3.12 o más reciente, Git y un navegador actual. La lección [Preparar el entorno](../../modules/m00/preparing-the-environment/README.es.md) muestra cada paso. SQLite viene con Python, así que no hay un servidor de base de datos que instalar. No hace falta ninguna cuenta ni servicio de pago, y los datos son ficticios. También puedes leer todas las lecciones sin instalar nada.

El CI ataca todas las etapas de Stockgate y prueba los ejercicios en Ubuntu y Windows. Las lecciones se siguieron paso a paso solo en Linux, y macOS no se probó. Ningún verificador demuestra que un sistema es seguro: cada uno solo busca los fallos que conoce.

## Ruta de estudio

<table align="center">
<thead><tr><th scope="col">ID</th><th scope="col">Módulo</th><th scope="col">Primera entrada</th><th scope="col">Entradas</th></tr></thead>
<tbody>
  <tr><td>M00</td><td>Primeros pasos</td><td><a href="../../modules/m00/what-is-application-security/README.es.md">Qué es la seguridad de aplicaciones</a></td><td align="right">7</td></tr>
  <tr><td>M01</td><td>Modelado de amenazas</td><td><a href="../../modules/m01/what-is-worth-protecting/README.es.md">Qué vale la pena proteger</a></td><td align="right">8</td></tr>
  <tr><td>M02</td><td>Entradas e inyección</td><td><a href="../../modules/m02/data-that-becomes-code/README.es.md">Datos que se convierten en código</a></td><td align="right">8</td></tr>
  <tr><td>M03</td><td>Identidad y sesiones</td><td><a href="../../modules/m03/limiting-password-guesses/README.es.md">Limitar los intentos de contraseña</a></td><td align="right">8</td></tr>
  <tr><td>M04</td><td>Control de acceso</td><td><a href="../../modules/m04/the-order-of-someone-else/README.es.md">El pedido de otra persona</a></td><td align="right">8</td></tr>
  <tr><td>M05</td><td>Defensas del navegador</td><td><a href="../../modules/m05/what-the-browser-trusts/README.es.md">En qué confía el navegador</a></td><td align="right">7</td></tr>
  <tr><td>M06</td><td>Criptografía y secretos</td><td><a href="../../modules/m06/choosing-the-right-tool/README.es.md">Hash, firma o cifrado</a></td><td align="right">7</td></tr>
  <tr><td>M07</td><td>Archivos e integraciones</td><td><a href="../../modules/m07/receiving-files/README.es.md">Recibir archivos</a></td><td align="right">8</td></tr>
  <tr><td>M08</td><td>Verificación y respuesta</td><td><a href="../../modules/m08/tools-that-read-code/README.es.md">Herramientas que leen código</a></td><td align="right">7</td></tr>
  <tr><td>M09</td><td>Proyectos prácticos</td><td><a href="../../projects/search-without-injection/README.es.md">Búsqueda sin inyección</a></td><td align="right">8</td></tr>
  <tr><td>M10</td><td>Referencia de seguridad</td><td><a href="../../reference/threats-and-risk/README.es.md">Amenazas y riesgo</a></td><td align="right">12</td></tr>
  <tr><td>M11</td><td>Práctica y entrevistas técnicas</td><td><a href="../../quizzes/junior/README.es.md">Quiz Junior</a></td><td align="right">8</td></tr>
</tbody>
</table>

Módulos: 12 · Entradas: 96 · Proyectos: 8 · Quizzes: 36 · Desafíos: 12 · Preguntas técnicas: 24 · Simulacros: 3

## Práctica y entrevistas

- **Proyectos:** [Búsqueda sin inyección](../../projects/search-without-injection/README.es.md) es el primero de ocho, cada uno con rúbrica y solución separada.
- **Quizzes:** [Junior](../../quizzes/junior/README.es.md) · [Mid-level](../../quizzes/mid/README.es.md) · [Senior](../../quizzes/senior/README.es.md)
- **Desafíos:** [doce servicios con fallos para corregir](../../challenges/README.es.md), con un verificador.
- **Entrevistas:** [preguntas técnicas](../../interviews/questions/README.es.md) y simulacros: [Junior](../../interviews/mocks/junior/README.es.md) · [Mid-level](../../interviews/mocks/mid/README.es.md) · [Senior](../../interviews/mocks/senior/README.es.md)

Los niveles son metas de estudio, sin promesa de empleo ni de certificación.

## Identidad visual

La [identidad visual V1](../assets/learning-hub/README.es.md) tiene la marca, los créditos y los archivos para descargar.

## Más sobre la guía

- [Roadmap](../roadmap.es.md)
- [Entrega para Learning Hub](../learning-hub/handoff.es.md)
- [Especificación](../specs/project-foundation/specification.es.md)
- [Qué enseñan ya las otras guías](../specs/project-foundation/overlap-map.es.md)
- [Cómo contribuir](CONTRIBUTING.es.md)
- [Licencia MIT](../../LICENSE)

Ramon Rodriguez mantiene este proyecto independiente. Nortefrio, los proveedores y las personas de los ejemplos son inventados.
