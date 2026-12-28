# Incidente, de la alerta al informe: solución

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

## Archivos

[`app/contain.py`](../../../practice/m09/incident-from-alert-to-report/answer/app/contain.py)

```diff
@@ -1,3 +1,3 @@
-"""End the sessions and the keys of some members. Its main part is missing on purpose.
+"""End the sessions and the keys of some members.
 
     python -m app.contain data NAME [NAME ...]
@@ -6,8 +6,33 @@
 from pathlib import Path
 
+from app import database, events
+
 
 def contain(folder: Path, names: list[str]) -> dict[str, int]:
     """Return how many sessions and keys ended now. An unknown name raises LookupError, and then nothing changes."""
-    raise NotImplementedError
+    db = database.connect(folder)
+    try:
+        # One transaction: either everything ends or nothing does. The lock also stops a new key in the middle.
+        db.execute("BEGIN IMMEDIATE")
+        members = {}
+        for name in names:
+            row = db.execute("SELECT id FROM members WHERE name = ?", (name,)).fetchone()
+            if row is None:
+                raise LookupError("There is no member called " + name)
+            members[name] = row["id"]
+        ended = {"sessions": 0, "keys": 0}
+        for member in members.values():
+            values = {"now": database.now(), "member": member}
+            # The lines stay, with the hour of the end, because they are evidence. A session belongs to who logged in
+            # and also to the profile that it uses: the one of the attacker is open in the profile of somebody else.
+            ended["sessions"] += db.execute(
+                "UPDATE sessions SET ended = :now WHERE ended IS NULL AND :member IN (account, member)", values).rowcount
+            ended["keys"] += db.execute("UPDATE keys SET ended = :now WHERE ended IS NULL AND member = :member", values).rowcount
+        db.commit()
+    finally:
+        db.close()
+    for name in members:
+        events.record(folder, "contained", None, name, None)
+    return ended
 
 
```

[`app/main.py`](../../../practice/m09/incident-from-alert-to-report/answer/app/main.py)

```diff
@@ -1,4 +1,5 @@
-"""The club: profiles, points and keys. This file has a defect on purpose."""
+"""The club: profiles, points and keys."""
 import secrets
+import sqlite3
 from pathlib import Path
 
@@ -24,4 +25,9 @@
 
 
+def same_household(account: sqlite3.Row, other: sqlite3.Row) -> bool:
+    """Two members without a household do not live together: None is equal to None, and it is not a house."""
+    return other["id"] == account["id"] or (account["household"] is not None and other["household"] == account["household"])
+
+
 def create_app(folder: Path) -> FastAPI:
     database.prepare(folder)
@@ -45,5 +51,6 @@
             raise HTTPException(403, "A key has only one profile")
         other = find(db, body.member)
-        if other is None:
+        # The rule is about who logged in. A profile of another household gets the answer of one that does not exist.
+        if other is None or not same_household(who.account, other):
             record(request, "switch_refused", who, who.member["name"], asked=body.member)
             raise HTTPException(404, "No such profile")
```

[`report.md`](../../../practice/m09/incident-from-alert-to-report/answer/report.md)

```diff
@@ -1,29 +1,81 @@
 # Incident report
+
+The hours are in UTC. The people are invented, and the owners of the actions are roles.
 
 ## Summary
 
-TODO: what happened, for whom and until when, for a person who does not read code.
+On September 14, from 21:04, a new member of the club entered the profiles of four other members, because the service did not check who may change to a profile. Until 03:11 of the next day, 1550 points of three of them were sent to this new member. A key for sending points was also created in the profile of one of them. The alert came at 07:55, somebody read it at 08:05, and at 08:31 the sessions and the keys were ended. The points can be given back. No password was used or shown.
 
 ## Times
 
-TODO: a table with the hour (UTC), what happened and the source.
+| Hour (UTC) | What happened | Source |
+|---|---|---|
+| September 14, 18:55:47 | `mauro` joins the club, from 198.51.100.23 | Log |
+| 20:30:19 | `ines` sends 20 points to `mauro`, from the usual address | Log |
+| 21:02:11 | `mauro` logs in, from the address of 18:55 | Log |
+| 21:03:05 | The service refuses a change to profile 99, which does not exist | Log |
+| 21:04:18 | `mauro` enters the profile of `celia` | Log |
+| 21:05:02 | 400 points go from `celia` to `mauro` | Log and table `movements` |
+| 21:06:30 | `mauro` enters the profile of `otto` | Log |
+| 21:07:12 | Key 4, called `sync`, is created in the profile of `otto` | Log and table `keys` |
+| 21:08:44 | `mauro` enters the profile of `dora`. This session is still there at 08:05 | Log and table `sessions` |
+| September 15, 02:58:20 | `mauro` logs in again, from 203.0.113.77 | Log |
+| 02:59:03 | `mauro` enters the profile of `raul` | Log |
+| 03:00:41 | 250 points go from `raul` to `mauro` | Log and table `movements` |
+| 03:11:27 | 900 points go from `otto` to `mauro`, with key 4 and without a session | Log and table `movements` |
+| 07:55:00 | The alert | `alert.txt` |
+| 08:05 | A person reads the alert, and copies the log and the data | Person on duty |
+| 08:31 | The sessions and the keys of the five accounts end | Person on duty |
+| 11:20 | The corrected version starts | Person on duty |
 
 ## What was reached
 
-TODO: three lists: proven, probable, and what the log cannot say.
+Proven:
+
+- The account `mauro` entered the profiles of `celia`, `otto`, `dora` and `raul`, which are of other households.
+- 1550 points left three of them: 400, 900 and 250.
+- Key 4 was created in one of these visits, and later used from the address of the second login.
+
+Probable:
+
+- One person did all of it. The account is the same, and key 4 was shown only to who created it. Two addresses do not prove two people.
+- The points and the name of `dora` were seen, because the page of the profile shows them.
+
+What the log cannot say:
+
+- Who the person is, and if `mauro` is a true name.
+- What was read in each profile. Reading leaves no event.
+- If this happened before September 14. The evidence has only two days.
+
+Not part of the incident: `ines` sent 20 points from the account and the address that `ines` always uses, before the first change of profile. The alert counted this gift, so it says 1570 points and 4 members. `raul` had four refused logins at 19:18, all from the address of the login that was accepted after them. `nilo` and `bia` changed to profiles of their own households. The alert also did not know about `dora`, who lost no points.
 
 ## Cause
 
-TODO: in the system, and not in a person.
+`POST /session/switch` looked only if the profile existed. The rule "only inside the household" was in the page, which shows the profiles of the house, and in no line of the service. No test tried a profile of another house. A second fact made it worse: a key that is created during a visit goes on working after the session ends.
 
 ## Containment
 
-TODO: what was done, in which order, and what it cost to honest people.
+1. Copy of the log and of the database, with the hash of each file.
+2. `python -m app.contain data celia otto dora raul mauro`: 5 sessions and 2 keys ended. The rows stay with the hour of the end.
+3. The route of the change of profile was closed until the corrected version started. Without this, `mauro` could log in and begin again.
+4. The gifts from the account `mauro` were stopped, so that the points do not go further.
+
+The cost: `celia`, `dora` and `raul` had to log in again. The till of the corner café stopped for 40 minutes, because its key also belongs to `otto`, and nobody could prove at 08:31 that only key 4 was in the wrong hands. `otto` received a phone call before the café opened. The other members noticed only that the change of profile was closed for less than three hours.
 
 ## What helped and what delayed
 
-TODO
+Helped: each event has the account and the profile, so one search showed the four visits. The movements are never deleted, so each point can be given back. The alert existed.
+
+Delayed: the alert looks at points and not at the changes of profile, so it came 10 hours and 51 minutes after the first visit. It gave a total with an honest gift inside, and it did not have the name of `dora`. There was no command to contain, and it was written during the incident.
 
 ## Actions
 
-TODO: a table with the action, its owner (a role) and a date.
+| Action | Owner | Date |
+|---|---|---|
+| Correct the rule of the household, with tests for another house and for members without a house | Development | September 15, done |
+| Give the 1550 points back with new movements, and tell the four members what happened and what we do not know | Support | September 16 |
+| Ask the lawyer if this has to be reported to the authority, because names and points were seen | Direction | September 15 |
+| Read the logs of the last 90 days for changes between households | Operations | September 17 |
+| Add an alert for each refused change of profile, and for a second household in one session | Operations | September 22 |
+| Ask for the login again before a key is created, and show the keys in the profile | Development | September 30 |
+| Practice the containment twice a year, with a copy of the data | Operations | October 15 |
```

[`timeline.json`](../../../practice/m09/incident-from-alert-to-report/answer/timeline.json)

```diff
@@ -1,9 +1,9 @@
 {
-  "account": "",
-  "addresses": [],
-  "first_switch": "",
-  "last_action": "",
-  "reached": [],
-  "points": {},
-  "keys": []
+  "account": "mauro",
+  "addresses": ["198.51.100.23", "203.0.113.77"],
+  "first_switch": "2026-09-14T21:04:18+00:00",
+  "last_action": "2026-09-15T03:11:27+00:00",
+  "reached": ["celia", "dora", "otto", "raul"],
+  "points": {"celia": 400, "otto": 900, "raul": 250},
+  "keys": [4]
 }
```

## Verificación

Lo ejecutamos en Linux, con la sesión `practice-s09`, que es de Dora. Pide el perfil 5, que es de Otto. Antes y después de la corrección:

```text
before   POST /session/switch {"member":5}    200 {"name":"otto"}
         GET /me                              200 {"id":5,"name":"otto","points":1210}

after    POST /session/switch {"member":5}    404 {"detail":"No such profile"}
         GET /me                              200 {"id":6,"name":"dora","points":2300}
         log   "event": "switch_refused", "account": "dora", "member": "dora", "asked": 5
```

La contención, y después un nombre equivocado:

```text
python -m app.contain data celia otto dora raul mauro
5 session(s) and 2 key(s) ended.

python -m app.contain data nobody
Nothing changed. There is no member called nobody
```

El verificador encuentra 16 problemas en el inicio, con el documento, y ninguno en la solución.

## Decisiones

**Seguir la cuenta, y después lo que dejó.** Una dirección muestra tres víctimas. La cuenta muestra la segunda dirección y a Raul. La clave muestra el último movimiento, que no tiene ninguna cuenta: se hizo con la clave 4, seis horas después de la visita que la creó. La alerta contó a Ines, que envió un regalo, y no conocía a Dora, que no perdió nada.

**Una sesión tiene dos dueños.** La sesión `s04` la abrió `mauro` y usa el perfil de Dora. Si la contención mira solo quién la abrió, contener a Dora deja al atacante dentro. Si mira solo el perfil, es contener a `mauro` lo que lo deja. Por eso la pregunta es `:member IN (account, member)`.

**Terminada, y no borrada.** La hora en `ended` dice después qué sesión estaba abierta durante el ataque. Un `DELETE` limpiaría la tabla y el informe.

**Nadie vive en la casa llamada nada.** `mauro` y `raul` no tienen hogar, así que los dos tienen un valor vacío ahí. En Python, `None == None` es verdadero, y la corrección más corta dejaría la puerta abierta entre todos los miembros que viven solos. La función pregunta primero si hay un hogar.

**Las dos claves de Otto.** La clave 1 es de una caja y no hizo nada malo. La terminamos porque el atacante estuvo dentro de ese perfil, y costó 40 minutos de un café. Dejarla abierta es defendible si alguien muestra que su texto no se podía leer. Anota la elección, sea cual sea.

## Lo que quedó fuera

La corrección no termina una visita que empezó antes: solo lo hace la contención. Quien visita un perfil todavía puede crear una clave que vive más que la visita, y el informe tiene una acción para esto. La lectura de un perfil no deja evento. La cuenta `mauro` sigue en el club hasta que una persona decida, porque las evidencias dicen qué hizo la cuenta, y no quién la usaba.

## Extensiones

1. Un ejemplo: avisar cuando una cuenta entra en un perfil fuera de su hogar, o cuando pide un perfil que no existe. En estos dos días, la regla avisa a las 21:03:05 por el número rechazado y a las 21:04:18 por Celia, y calla con Bia y Nilo, que se quedan en casa. Necesita el hogar en el evento, o una mirada a la tabla. Después de la corrección, la segunda parte pasa a ser "un cambio de perfil rechazado", y una persona que escribe mal un número una vez también la causa. Dos rechazos en diez minutos es una regla más tranquila.
2. Los miembros reciben todos sus puntos ahora, con movimientos nuevos que paga el club. Los puntos que `mauro` todavía tiene vuelven al club también con un movimiento, después de la decisión de una persona. Cambiar las filas viejas haría correctas las sumas y falsa la historia. La diferencia es una pérdida del club, porque el fallo era del club, y el informe dice de cuánto fue.

---

[Guía](../../../docs/localized/README.es.md) · [Volver al proyecto](../README.es.md)
