# Simulado de entrevista Mid-level

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

**Dificuldade:** intermediária · 45 minutos

Use um relógio e responda em voz alta. Não abra as respostas antes do fim. Dê um ponto para cada linha da rubrica que você cobriu.

## Contexto

Você se candidatou a uma vaga de backend mid-level. A empresa faz dois produtos: uma plataforma para escolas de idiomas e um aplicativo que reserva quadras esportivas. A equipe tem seis pessoas e ninguém que trabalhe só com segurança, então cada pessoa responde pela segurança do que entrega. Quem entrevista interrompe com perguntas. Quando faltar um fato, pergunte ou diga o que você está supondo.

## Etapa 1: Modelo de ameaças no quadro

**12 minutos**

As escolas pedem isto: quem dá aula grava a aula e compartilha o vídeo com um link. Os alunos abrem sem conta, e o link para de funcionar depois de alguns dias. Desenhe, diga o que pode dar errado, escolha o que mais importa e escreva os primeiros requisitos.

## Etapa 2: Revise este diff

**13 minutos**

Um colega pede a sua revisão. A descrição diz: "Permitir reembolsos parciais no aplicativo de quadras, e corrigir o erro de certificado do novo servidor do banco". Todos os testes estão verdes. Leia o diff e faça a revisão: o que bloqueia, o que é só sugestão e o que você perguntaria.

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

## Etapa 3: O site que para às nove

**10 minutos**

No primeiro dia útil de cada mês, a plataforma das escolas para das 9:00 até mais ou menos 9:05, e ninguém consegue entrar. Não há endereço estranho nos logs. O serviço tem 8 processos de trabalho. Às 9:00, cerca de vinte pessoas da coordenação abrem o relatório mensal, que leva 40 segundos dentro da requisição. A direção pergunta se é um ataque. O que você diz, e o que muda?

## Etapa 4: Onde está cada jogador

**10 minutos**

O marketing pede que o aplicativo de quadras salve a localização de cada jogador a cada minuto, para sempre, "porque um dia pode ser útil". A primeira ideia é enviar um desconto a quem está perto de uma quadra vazia. Como você responde?

---

[Guia](../../../docs/localized/README.pt-BR.md) · [Respostas](../../../interviews/mocks/mid/answers/README.pt-BR.md)
