# Handover of the rooms service

Written by the developer who left. Nobody checked it.

The members of three companies book meeting rooms. A member belongs to a company. The manager works for the house.

| Route | Who | What it does |
|---|---|---|
| `POST /login` | Anyone | `{"name", "password"}`, returns `{"token"}` for `Authorization: Bearer` |
| `GET /members/me` | Member | The own name, company, role and phone |
| `PATCH /members/me` | Member | Changes the own phone, 204 |
| `GET /members` | Manager | Name, company and phone of everyone |
| `GET /rooms?sort=` | Anyone, for the public site | The rooms, by `name` or by `seats` |
| `GET /rooms/suggestion` | Anyone, for the public site | The name of any room |
| `GET /rooms/{room}/calendar?day=` | Member | The bookings of a day. The page uses `id`, `hour`, `by` and `company` |
| `GET /bookings` | Member | The own bookings, with `door_code` |
| `POST /bookings` | Member | `{"room", "day", "hour"}`, returns `id` and `door_code`, or 409 |
| `PATCH /bookings/{id}` | Who booked, or the manager | `{"hour"}`, 204 or 409 |
| `DELETE /bookings/{id}` | Who booked, or the manager | 204 |
| `GET /invoices` and `GET /invoices/{id}` | The company, or the manager | The invoices |

Notes:

- The single login of the building ended in March. Everybody uses `POST /login` now.
- The service starts without any setting, which is good for a new colleague. I do not remember if production has `ROOMS_KEY`.
- The passwords are safe, because they have a salt.
- I ran a scanner once. It complained about the SQL of the rooms and about random numbers, and I had no time to look.
