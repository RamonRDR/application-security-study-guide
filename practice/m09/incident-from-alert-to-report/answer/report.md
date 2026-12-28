# Incident report

The hours are in UTC. The people are invented, and the owners of the actions are roles.

## Summary

On September 14, from 21:04, a new member of the club entered the profiles of four other members, because the service did not check who may change to a profile. Until 03:11 of the next day, 1550 points of three of them were sent to this new member. A key for sending points was also created in the profile of one of them. The alert came at 07:55, somebody read it at 08:05, and at 08:31 the sessions and the keys were ended. The points can be given back. No password was used or shown.

## Times

| Hour (UTC) | What happened | Source |
|---|---|---|
| September 14, 18:55:47 | `mauro` joins the club, from 198.51.100.23 | Log |
| 20:30:19 | `ines` sends 20 points to `mauro`, from the usual address | Log |
| 21:02:11 | `mauro` logs in, from the address of 18:55 | Log |
| 21:03:05 | The service refuses a change to profile 99, which does not exist | Log |
| 21:04:18 | `mauro` enters the profile of `celia` | Log |
| 21:05:02 | 400 points go from `celia` to `mauro` | Log and table `movements` |
| 21:06:30 | `mauro` enters the profile of `otto` | Log |
| 21:07:12 | Key 4, called `sync`, is created in the profile of `otto` | Log and table `keys` |
| 21:08:44 | `mauro` enters the profile of `dora`. This session is still there at 08:05 | Log and table `sessions` |
| September 15, 02:58:20 | `mauro` logs in again, from 203.0.113.77 | Log |
| 02:59:03 | `mauro` enters the profile of `raul` | Log |
| 03:00:41 | 250 points go from `raul` to `mauro` | Log and table `movements` |
| 03:11:27 | 900 points go from `otto` to `mauro`, with key 4 and without a session | Log and table `movements` |
| 07:55:00 | The alert | `alert.txt` |
| 08:05 | A person reads the alert, and copies the log and the data | Person on duty |
| 08:31 | The sessions and the keys of the five accounts end | Person on duty |
| 11:20 | The corrected version starts | Person on duty |

## What was reached

Proven:

- The account `mauro` entered the profiles of `celia`, `otto`, `dora` and `raul`, which are of other households.
- 1550 points left three of them: 400, 900 and 250.
- Key 4 was created in one of these visits, and later used from the address of the second login.

Probable:

- One person did all of it. The account is the same, and key 4 was shown only to who created it. Two addresses do not prove two people.
- The points and the name of `dora` were seen, because the page of the profile shows them.

What the log cannot say:

- Who the person is, and if `mauro` is a true name.
- What was read in each profile. Reading leaves no event.
- If this happened before September 14. The evidence has only two days.

Not part of the incident: `ines` sent 20 points from the account and the address that `ines` always uses, before the first change of profile. The alert counted this gift, so it says 1570 points and 4 members. `raul` had four refused logins at 19:18, all from the address of the login that was accepted after them. `nilo` and `bia` changed to profiles of their own households. The alert also did not know about `dora`, who lost no points.

## Cause

`POST /session/switch` looked only if the profile existed. The rule "only inside the household" was in the page, which shows the profiles of the house, and in no line of the service. No test tried a profile of another house. A second fact made it worse: a key that is created during a visit goes on working after the session ends.

## Containment

1. Copy of the log and of the database, with the hash of each file.
2. `python -m app.contain data celia otto dora raul mauro`: 5 sessions and 2 keys ended. The rows stay with the hour of the end.
3. The route of the change of profile was closed until the corrected version started. Without this, `mauro` could log in and begin again.
4. The gifts from the account `mauro` were stopped, so that the points do not go further.

The cost: `celia`, `dora` and `raul` had to log in again. The till of the corner café stopped for 40 minutes, because its key also belongs to `otto`, and nobody could prove at 08:31 that only key 4 was in the wrong hands. `otto` received a phone call before the café opened. The other members noticed only that the change of profile was closed for less than three hours.

## What helped and what delayed

Helped: each event has the account and the profile, so one search showed the four visits. The movements are never deleted, so each point can be given back. The alert existed.

Delayed: the alert looks at points and not at the changes of profile, so it came 10 hours and 51 minutes after the first visit. It gave a total with an honest gift inside, and it did not have the name of `dora`. There was no command to contain, and it was written during the incident.

## Actions

| Action | Owner | Date |
|---|---|---|
| Correct the rule of the household, with tests for another house and for members without a house | Development | September 15, done |
| Give the 1550 points back with new movements, and tell the four members what happened and what we do not know | Support | September 16 |
| Ask the lawyer if this has to be reported to the authority, because names and points were seen | Direction | September 15 |
| Read the logs of the last 90 days for changes between households | Operations | September 17 |
| Add an alert for each refused change of profile, and for a second household in one session | Operations | September 22 |
| Ask for the login again before a key is created, and show the keys in the profile | Development | September 30 |
| Practice the containment twice a year, with a copy of the data | Operations | October 15 |
