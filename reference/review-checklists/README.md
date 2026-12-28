# Review Checklists

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Short lists of yes or no questions, one for each kind of change. A "no" is a finding or a decision with a reason.

## New Route Checklist

For a change that adds an address, a page or a function that receives requests.

**Form**

```text
[ ] Does the policy have a rule for this address?
[ ] Does the table of roles in the tests have it, with every role?
[ ] Is each record compared with the person of the session?
[ ] Does each input have a type, limits and a length?
[ ] Do the values go to the database as parameters?
[ ] Does the answer show only columns that were listed?
[ ] Does GET change nothing?
```

**Example**

```text
GET /staff/people
[x] Rule:    "GET /staff/people": STAFF, in app/policy.py
[x] Roles:   nobody 401, supplier 403, staff 200, in tests/test_access.py
[x] Columns: name, company, role, phone. No password
```

**Caution:** A test with the right person proves little. Ask for the test with the wrong role and the one with the record of someone else.

**Learn:** [Reviewing Access Control](../../modules/m04/reviewing-access-control/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## New Form Checklist

For a change that adds a form, or a field to a form that exists.

**Form**

```text
[ ] Is it sent by POST?
[ ] Does it have the token, and does the server refuse it without one?
[ ] Is a form of another site refused?
[ ] Is an extra field, such as role, ignored?
[ ] Is each text escaped where a page shows it?
[ ] Is the action refused when the state is wrong?
```

**Example**

```text
POST /orders/{order_id}/approval
[x] Token: checked by check_form, for the whole application
[x] State: only an open order, and only with the price that the person saw
[x] Role:  STAFF, and the button is not the protection
```

**Caution:** A field with `type="hidden"` or a limit in the HTML protects nothing: the visitor writes the request. Repeat the check on the server.

**Learn:** [Forms from Another Site](../../modules/m05/forms-from-another-site/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## New File Upload Checklist

For a change that receives a file from outside, or shows one to another person.

**Form**

```text
[ ] Are the size and the number limited, before the whole file is read?
[ ] Do the content and the end of the name decide the type?
[ ] Is the name on the disk made by the server?
[ ] Is the file sent as an attachment, with nosniff?
[ ] Does the reader need permission for the record of the file?
[ ] Is it written what this check does not solve?
```

**Example**

```text
POST /orders/{order_id}/documents
[x] Size:       5 MB, and 20 documents for each order
[x] Type:       PDF, PNG and JPEG, by kind_of
[x] Name:       secrets.token_hex(16)
[ ] Not solved: a harmful PDF for who opens it. There is no scanner
```

**Caution:** The type that the browser sends and the name of the file are texts of the visitor. A list that trusts one of them has a hole.

**Learn:** [Receiving Files](../../modules/m07/receiving-files/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)

## New Integration Checklist

For a change that calls another system, or lets another system call yours.

**Form**

```text
[ ] Is the new partner in the threat model?
[ ] Is its address in the settings, and not in the request?
[ ] Is the certificate checked, and are redirects refused?
[ ] Is there a limit of time, size and calls at once?
[ ] Is what arrives signed, recent and new?
[ ] Is the key outside the code, and can it change without a stop?
[ ] Without the setting, does the system refuse?
```

**Example**

```text
the tracking page of the carrier
[x] Address: STOCKGATE_CARRIERS. Without it, the portal calls nobody
[x] Limits:  5 seconds, 20 kB and 4 calls at once
[x] Answer:  shown as text, and never as a page
```

**Caution:** A partner that you trust can also be attacked. Check what arrives with the same care as the text of a visitor.

**Learn:** [A Safe Outgoing Client](../../modules/m07/a-safe-outgoing-client/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)

## Login Change Checklist

For a change in the login, the password, the reset, the second factor or the session.

**Form**

```text
[ ] Is there one answer for every mistake?
[ ] Is each try counted before the check?
[ ] Is the session identifier new after the login?
[ ] Does the cookie have HttpOnly, Secure over HTTPS, and SameSite?
[ ] Does the logout end the session on the server?
[ ] Does a new password end the other sessions?
[ ] Is there no password, code or token in the log?
```

**Example**

```text
POST /reset
[x] Code:     random, stored as a hash, 15 minutes, used once
[x] Sessions: sessions.end_all, after the new password
[x] Warning:  a letter tells the person
[x] Login:    the person still has to log in, with the second factor
```

**Caution:** Look at every door that leads inside, and not only at the one that changed. A strong login does not help beside a weak reset.

**Learn:** [Safe Password Reset](../../modules/m03/safe-password-reset/README.md) · [Documentation](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)

## New Package Checklist

For a change that adds a dependency or moves one to another version.

**Form**

```text
[ ] Is it needed, or does the standard library do it?
[ ] Is the name exactly the one of the official project?
[ ] Is someone still taking care of it?
[ ] Did somebody read what changed between the versions?
[ ] Are the version and the hash in the lock file?
[ ] Is it without known flaws today, with the date written?
[ ] Does the list of components have it?
```

**Example**

```text
python-multipart==0.0.37
[x] Needed:   FastAPI reads forms with it
[x] Locked:   requirements/runtime.txt, with hashes
[ ] Audited:  write the date and the result of pip-audit
```

**Caution:** One package brings others. Read the difference of the lock file, and not only the line that you added.

**Learn:** [Packages You Depend On](../../modules/m08/packages-you-depend-on/README.md) · [Documentation](https://best.openssf.org/Concise-Guide-for-Evaluating-Open-Source-Software)

## Release Checklist

For the moment before a new version goes to the people who use it.

**Form**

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

**Example**

```bash
python -m pytest -q
bandit -q -r app
pip-audit --require-hashes --disable-pip -r requirements/runtime.txt
cyclonedx-py requirements requirements/runtime.txt --output-reproducible -o sbom.json
```

**Caution:** Green checks say that known problems are absent. They do not say that the version is safe, so keep the log, the alerts and the plan ready.

**Learn:** [Security Checks in the Pipeline](../../modules/m08/security-checks-in-the-pipeline/README.md) · [Documentation](https://csrc.nist.gov/pubs/sp/800/218/final)

## Incident Checklist

For the first hours after someone sees that an attack may have worked.

**Form**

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

**Example**

```bash
python -m app.alerts data/events/2026-12-28.jsonl
```

**Caution:** Read the list on a calm day, with the names and the phones already written. In an incident, nobody has time to discuss who decides.

**Learn:** [Responding to an Incident](../../modules/m08/responding-to-an-incident/README.md) · [Documentation](https://csrc.nist.gov/pubs/sp/800/61/r3/final)

---

[Guide](../../README.md) · [Reference](../README.md) · [Previous: Logs and Incidents](../logs-and-incidents/README.md)
