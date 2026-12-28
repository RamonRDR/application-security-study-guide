# Review of the rooms service

Read and tried on one machine, with the invented data of the exercise. Every request below was sent to `http://127.0.0.1:8010`.

## Summary

Anyone who reaches this service can act as the manager, without a password. A member can also become the manager, read the invoices of other companies, open their rooms and move their bookings. These six findings are corrected in this version. Seven others stay open, each with a date, because they need another flaw or more time from the attacker. If production ran without `ROOMS_KEY`, every token of the past has to be seen as false.

## Findings, by risk

| Number | Finding | Proof | Who can use it, and what they reach | Risk and reason | Decision |
|---|---|---|---|---|---|
| 1 | The service believes a header that says who entered | `GET /members` with `X-Remote-Member: rita` and no token: 200, with the phones of everyone | Anyone, when a proxy on the same machine passes the request on. Acts as any person | Very high: one header, no login, all the data | Removed. The single login ended in March |
| 2 | The key of the tokens has a default in the code | A token of `rita` signed with the text of `app/settings.py`: 200, role `manager` | Whoever ever read the code, if `ROOMS_KEY` is missing. Acts as any person | Very high: nobody knows if production has the setting, and the service does not say it | Corrected. Without the setting, the machine creates a key |
| 3 | The profile accepts any field | `PATCH /members/me` with `{"role": "manager"}`: 204, and then `GET /members` answers | Any member. Becomes the manager, or a member of another company | Very high: a login and one extra field | Corrected. Only the phone changes |
| 4 | An invoice is shown to any member | `GET /invoices/2` as `ines`: the invoice of Vale | Any member. Reads what every company pays | High: the numbers are 1, 2, 3, and a reading cannot be undone | Corrected, with 404 |
| 5 | The calendar delivers the code of the door | `GET /rooms/1/calendar?day=2026-10-05` as `ines`: `"door_code": "7350"` | Any member. Enters a room during the meeting of another company | High: it leaves the computer and opens a door | Corrected. The columns are listed |
| 6 | Any member moves any booking | `PATCH /bookings/2` as `ines`: 204, and `tomas` finds another hour | Any member. Disturbs the work of others | High: easy, but it is noticed and can be undone | Corrected, with the rule that the cancellation already had |
| 7 | A token never ends | `app/access.py` writes the time in the token and never reads it | Whoever finds an old token, also of a person who left | Medium: it needs a token first | Open, October 15 |
| 8 | The login has no limit of tries | 200 wrong passwords in a row receive 401, and never 429 | Anyone, against one weak password | Medium: slow, and it depends on the password | Open, October 15 |
| 9 | The passwords have a fast hash | One processor of this machine calculated about 1.8 million hashes in a second | Whoever has a copy of the database | Medium: it needs the copy first, and then most weak passwords fall | Open, October 30, changing each one at the next login |
| 10 | The code of the door goes to the log | `ines booked room 2, door code 5882` | Whoever reads the logs | Medium: few people, but the logs are kept for longer than the booking | Open, October 8. It is one line |
| 11 | The code of the door comes from `random` | `app/bookings.py`, function `book` | Someone who sees many codes and calculates the next ones | Low: it is hard, and four digits are few anyway | Open, October 8, together with 10 |
| 12 | An error shows the code of the service | `GET /invoices/99999999999999999999`: 500, with paths and SQL | Any member. Learns how the service works | Low: it helps another attack and gives no data | Open, October 30. Support has to receive a number of the error in its place |
| 13 | The login says if a name exists | `This member does not exist` for one name, `Wrong password` for another | Anyone | Low: it helps finding 8 | Open, October 15, together with 8 |

Findings 1 to 3 come first because they give everything, to a stranger or to any member. Between 1 and 2, the first one works for sure, and the second depends on a setting. The order of 4 to 6 is by what cannot be undone.

## What looks wrong and is right

- The SQL of `app/rooms.py` is an f-string, and the scanner marks it. The visitor chooses only `name` or `seats`, and the text comes from the dictionary of the file.
- The loop of `change_profile` also joined a column to the SQL. The names were compared with the columns of the table, so it was not an injection. The flaw was in which columns, and the scanner does not say that.
- MD5 in `app/rooms.py` only says if a public list changed. Nobody wins anything with two equal values.
- `random.choice` suggests a room for the public site. Guessing it is no problem.
- `GET /rooms` has no login, because the public site uses it. It shows no booking.
- The salt and the comparison of `app/passwords.py` are right. The note of the handover is half true: the salt is there, and the hash is still too fast.

## What stays open

Findings 7 to 13. The manager of the house accepted the dates in the table. Until October 15, somebody reads the refused logins of the service each morning. If one date is missed, the finding comes back to this table with a new reason, and does not disappear.

Three actions are not in the code: ask production if `ROOMS_KEY` exists, and say to the members that they have to log in again after the change; look at the logs of the proxy for `X-Remote-Member` since March; and give new door codes to the bookings of the next days, because the old ones were readable.

## What this review did not look at

The packages and their versions, the machine, the proxy, the backups and the page of the public site. Nobody tried what happens when two requests arrive at the same moment. The invoices are written by another program, which was not read.
