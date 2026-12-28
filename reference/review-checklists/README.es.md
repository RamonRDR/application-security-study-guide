# Listas de comprobación para revisión

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Listas cortas de preguntas de sí o no, una para cada tipo de cambio. Un "no" es un hallazgo o una decisión con motivo.

## New Route Checklist

Para un cambio que agrega una dirección, una página o una función que recibe peticiones.

**Forma**

```text
[ ] Does the policy have a rule for this address?
[ ] Does the table of roles in the tests have it, with every role?
[ ] Is each record compared with the person of the session?
[ ] Does each input have a type, limits and a length?
[ ] Do the values go to the database as parameters?
[ ] Does the answer show only columns that were listed?
[ ] Does GET change nothing?
```

**Ejemplo**

```text
GET /staff/people
[x] Rule:    "GET /staff/people": STAFF, in app/policy.py
[x] Roles:   nobody 401, supplier 403, staff 200, in tests/test_access.py
[x] Columns: name, company, role, phone. No password
```

**Cuidado:** Una prueba con la persona correcta demuestra poco. Pide la prueba con el rol equivocado y la prueba con el registro de otra persona.

**Aprende:** [Revisar el control de acceso](../../modules/m04/reviewing-access-control/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## New Form Checklist

Para un cambio que agrega un formulario, o un campo a un formulario que existe.

**Forma**

```text
[ ] Is it sent by POST?
[ ] Does it have the token, and does the server refuse it without one?
[ ] Is a form of another site refused?
[ ] Is an extra field, such as role, ignored?
[ ] Is each text escaped where a page shows it?
[ ] Is the action refused when the state is wrong?
```

**Ejemplo**

```text
POST /orders/{order_id}/approval
[x] Token: checked by check_form, for the whole application
[x] State: only an open order, and only with the price that the person saw
[x] Role:  STAFF, and the button is not the protection
```

**Cuidado:** Un campo con `type="hidden"` o un límite en el HTML no protege nada: el visitante escribe la petición. Repite la comprobación en el servidor.

**Aprende:** [Formularios de otro sitio](../../modules/m05/forms-from-another-site/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## New File Upload Checklist

Para un cambio que recibe un archivo de afuera, o le muestra uno a otra persona.

**Forma**

```text
[ ] Are the size and the number limited, before the whole file is read?
[ ] Do the content and the end of the name decide the type?
[ ] Is the name on the disk made by the server?
[ ] Is the file sent as an attachment, with nosniff?
[ ] Does the reader need permission for the record of the file?
[ ] Is it written what this check does not solve?
```

**Ejemplo**

```text
POST /orders/{order_id}/documents
[x] Size:       5 MB, and 20 documents for each order
[x] Type:       PDF, PNG and JPEG, by kind_of
[x] Name:       secrets.token_hex(16)
[ ] Not solved: a harmful PDF for who opens it. There is no scanner
```

**Cuidado:** El tipo que envía el navegador y el nombre del archivo son textos del visitante. Una lista que confía en uno de ellos tiene un agujero.

**Aprende:** [Recibir archivos](../../modules/m07/receiving-files/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)

## New Integration Checklist

Para un cambio que llama a otro sistema, o deja que otro sistema llame al tuyo.

**Forma**

```text
[ ] Is the new partner in the threat model?
[ ] Is its address in the settings, and not in the request?
[ ] Is the certificate checked, and are redirects refused?
[ ] Is there a limit of time, size and calls at once?
[ ] Is what arrives signed, recent and new?
[ ] Is the key outside the code, and can it change without a stop?
[ ] Without the setting, does the system refuse?
```

**Ejemplo**

```text
the tracking page of the carrier
[x] Address: STOCKGATE_CARRIERS. Without it, the portal calls nobody
[x] Limits:  5 seconds, 20 kB and 4 calls at once
[x] Answer:  shown as text, and never as a page
```

**Cuidado:** Un socio en el que confías también puede ser atacado. Comprueba lo que llega con el mismo cuidado que el texto de un visitante.

**Aprende:** [Un cliente externo seguro](../../modules/m07/a-safe-outgoing-client/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)

## Login Change Checklist

Para un cambio en el inicio de sesión, la contraseña, la recuperación, el segundo factor o la sesión.

**Forma**

```text
[ ] Is there one answer for every mistake?
[ ] Is each try counted before the check?
[ ] Is the session identifier new after the login?
[ ] Does the cookie have HttpOnly, Secure over HTTPS, and SameSite?
[ ] Does the logout end the session on the server?
[ ] Does a new password end the other sessions?
[ ] Is there no password, code or token in the log?
```

**Ejemplo**

```text
POST /reset
[x] Code:     random, stored as a hash, 15 minutes, used once
[x] Sessions: sessions.end_all, after the new password
[x] Warning:  a letter tells the person
[x] Login:    the person still has to log in, with the second factor
```

**Cuidado:** Mira cada puerta que lleva adentro, y no solo la que cambió. Un inicio de sesión fuerte no ayuda al lado de una recuperación débil.

**Aprende:** [Recuperación segura de contraseña](../../modules/m03/safe-password-reset/README.es.md) · [Documentación](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)

## New Package Checklist

Para un cambio que agrega una dependencia o pasa una a otra versión.

**Forma**

```text
[ ] Is it needed, or does the standard library do it?
[ ] Is the name exactly the one of the official project?
[ ] Is someone still taking care of it?
[ ] Did somebody read what changed between the versions?
[ ] Are the version and the hash in the lock file?
[ ] Is it without known flaws today, with the date written?
[ ] Does the list of components have it?
```

**Ejemplo**

```text
python-multipart==0.0.37
[x] Needed:   FastAPI reads forms with it
[x] Locked:   requirements/runtime.txt, with hashes
[ ] Audited:  write the date and the result of pip-audit
```

**Cuidado:** Un paquete trae otros. Lee la diferencia del archivo de bloqueo, y no solo la línea que agregaste.

**Aprende:** [Paquetes de los que dependes](../../modules/m08/packages-you-depend-on/README.es.md) · [Documentación](https://best.openssf.org/Concise-Guide-for-Evaluating-Open-Source-Software)

## Release Checklist

Para el momento antes de que una versión nueva llegue a las personas que la usan.

**Forma**

```text
[ ] Do all the tests pass, with the ones of each fixed flaw?
[ ] Is each warning of the scanner fixed, or explained in the code?
[ ] Did someone read the audit of the packages today?
[ ] Is the list of components stored with this version?
[ ] Is the code free of secrets?
[ ] Does a wrong setting stop the program at the start?
[ ] Is there a copy of the data, and a way back?
[ ] Is the file for reports of flaws right?
```

**Ejemplo**

```bash
python -m pytest -q
bandit -q -r app
pip-audit --require-hashes --disable-pip -r requirements/runtime.txt
cyclonedx-py requirements requirements/runtime.txt --output-reproducible -o sbom.json
```

**Cuidado:** Las comprobaciones en verde dicen que los problemas conocidos están ausentes. No dicen que la versión sea segura, así que mantén listos el log, las alertas y el plan.

**Aprende:** [Comprobaciones de seguridad en el pipeline](../../modules/m08/security-checks-in-the-pipeline/README.es.md) · [Documentación](https://csrc.nist.gov/pubs/sp/800/218/final)

## Incident Checklist

Para las primeras horas después de que alguien nota que un ataque pudo haber funcionado.

**Forma**

```text
[ ] Does one person lead and write the times?
[ ] Are the logs and the database copied, with their hashes?
[ ] Did the damage stop?
[ ] Are the sessions and the keys that may be known changed?
[ ] Is it written what is proven, probable and unknown?
[ ] Does the person who answers for the law know, on the first day?
[ ] Is the cause fixed, with a test that fails without the fix?
[ ] Do the actions of the report have an owner and a date?
```

**Ejemplo**

```bash
python -m app.alerts data/events/2026-12-28.jsonl
```

**Cuidado:** Lee la lista en un día tranquilo, con los nombres y los teléfonos ya escritos. En un incidente, nadie tiene tiempo de discutir quién decide.

**Aprende:** [Responder a un incidente](../../modules/m08/responding-to-an-incident/README.es.md) · [Documentación](https://csrc.nist.gov/pubs/sp/800/61/r3/final)

---

[Guía](../../docs/localized/README.es.md) · [Referencia](../README.es.md) · [Anterior: Logs e incidentes](../logs-and-incidents/README.es.md)
