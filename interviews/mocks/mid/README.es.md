# Simulacro de entrevista Mid-level

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Dificultad:** intermedia · 45 minutos

Usa un reloj y responde en voz alta. No abras las respuestas antes del final. Suma un punto por cada línea de la rúbrica que cubriste.

## Contexto

Te postulaste a un puesto de backend mid-level. La empresa hace dos productos: una plataforma para escuelas de idiomas y una aplicación que reserva canchas deportivas. El equipo tiene seis personas y nadie que trabaje solo en seguridad, así que cada persona responde por la seguridad de lo que entrega. Quienes entrevistan interrumpen con preguntas. Cuando falte un dato, pregúntalo o di qué supones.

## Etapa 1: Modelo de amenazas en la pizarra

**12 minutos**

Las escuelas piden esto: un docente graba una clase y comparte el video con un enlace. Los estudiantes lo abren sin cuenta, y el enlace deja de funcionar después de unos días. Dibújalo, di qué puede salir mal, elige lo que más importa y escribe los primeros requisitos.

## Etapa 2: Revisa este diff

**13 minutos**

Un colega pide tu revisión. La descripción dice: "Permitir reembolsos parciales en la aplicación de canchas, y corregir el error de certificado del nuevo servidor del banco". Todas las pruebas están en verde. Lee el diff y haz tu revisión: qué lo bloquea, qué es solo una sugerencia y qué preguntarías.

```diff
--- a/app/refunds.py
+++ b/app/refunds.py
@@ -12,8 +12,12 @@
 @router.post("/bookings/{booking_id}/refund")
-def refund(booking_id: int, person: Member, db: Database):
-    booking = find_own_booking(db, booking_id, person)
+def refund(booking_id: int, body: RefundBody, person: Member, db: Database):
+    booking = db.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
     if booking["refunded"]:
         raise HTTPException(409, "Already refunded")
-    bank.refund(booking["payment"], booking["paid"])
+    try:
+        requests.post(BANK_URL, json={"payment": booking["payment"], "amount": body.amount},
+                      timeout=10, verify=False)
+    except requests.RequestException as error:
+        log.warning("refund of booking %s failed: %s", booking_id, error)
     db.execute("UPDATE bookings SET refunded = 1 WHERE id = ?", (booking_id,))
     return {"status": "refunded"}
--- a/tests/test_refunds.py
+++ b/tests/test_refunds.py
@@ -8,2 +8,3 @@
-def test_a_member_does_not_refund_the_booking_of_another(client):
-    assert client.as_member("noa").post("/bookings/7/refund").status_code == 404
+def test_a_member_receives_a_partial_refund(client):
+    answer = client.as_member("iris").post("/bookings/7/refund", json={"amount": 10})
+    assert answer.status_code == 200
```

## Etapa 3: El sitio que se detiene a las nueve

**10 minutos**

El primer día hábil de cada mes, la plataforma de las escuelas se detiene desde las 9:00 hasta más o menos las 9:05, y nadie puede entrar. No hay direcciones extrañas en los logs. El servicio tiene 8 procesos de trabajo. A las 9:00, unas veinte personas de coordinación abren el informe mensual, que tarda 40 segundos dentro de la petición. La dirección pregunta si es un ataque. ¿Qué dices, y qué cambias?

## Etapa 4: Dónde está cada jugador

**10 minutos**

Marketing pide que la aplicación de canchas guarde la ubicación de cada jugador cada minuto, para siempre, "porque un día puede ser útil". La primera idea es enviar un descuento a quienes están cerca de una cancha vacía. ¿Cómo respondes?

---

[Guía](../../../docs/localized/README.es.md) · [Respuestas](../../../interviews/mocks/mid/answers/README.es.md)
