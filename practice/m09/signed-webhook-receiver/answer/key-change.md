# Changing the key of the notices

Who does each step: the person on duty at the theater (T) and the contact of the payment company (C). They agree on a day with both at work.

The payment company does not repeat a notice that receives 401. So no notice may ever arrive signed with a key that the theater does not accept yet.

## Steps

| Step | Who | The theater accepts | The company signs with |
|---|---|---|---|
| 1. Create a new key with `python -c "import secrets; print(secrets.token_hex(32))"` and give it by the channel of the contract, never by email or chat | T | old | old |
| 2. Start every copy of the service with `WEBHOOK_KEYS=old,new` | T | old, new | old |
| 3. Prove the new key: a signed notice about a payment of test receives 200 | T | old, new | old |
| 4. Change the key, on any day after step 3 | C | old, new | new |
| 5. Wait for the end of the notices that were signed before step 4, and start with `WEBHOOK_KEYS=new` | T | new | new |
| 6. Delete the old key from the place where the keys are kept | T | new | new |

## How we know that a step is finished

- Step 2: every copy of the service was started again, and step 3 was tried in each one.
- Step 4: the company says so, and the log shows only notices signed with the second key for one day. The log says the position of the key, never the key.
- Step 5: the company signs again each time that it repeats a notice, so an old signature lives five minutes at most. One day is for the machines of the company that were late.
- After step 5: the list of failed notices of the company is empty.

## If something goes wrong

- Before step 4, go back to `WEBHOOK_KEYS=old`. Nothing was signed with the new key.
- At step 4, the company goes back to the old key. The theater still accepts both.
- After step 5, if 401 appears, put `WEBHOOK_KEYS=old,new` back and ask the company to send the failed notices again. The identifiers make the repetition safe.
- If a stranger has the old key, there is no step 2 with two keys. Remove the old key at once, accept that some notices receive 401, give the new key to the company, and then ask for the failed notices again.
