# Listas de conferência para revisão

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Listas curtas de perguntas de sim ou não, uma para cada tipo de mudança. Um "não" é um achado ou uma decisão com motivo.

## New Route Checklist

Para uma mudança que acrescenta um endereço, uma página ou uma função que recebe requisições.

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

**Exemplo**

```text
GET /staff/people
[x] Rule:    "GET /staff/people": STAFF, in app/policy.py
[x] Roles:   nobody 401, supplier 403, staff 200, in tests/test_access.py
[x] Columns: name, company, role, phone. No password
```

**Cuidado:** Um teste com a pessoa certa prova pouco. Peça o teste com o papel errado e o teste com o registro de outra pessoa.

**Aprenda:** [Revisar o controle de acesso](../../modules/m04/reviewing-access-control/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)

## New Form Checklist

Para uma mudança que acrescenta um formulário, ou um campo a um formulário que existe.

**Forma**

```text
[ ] Is it sent by POST?
[ ] Does it have the token, and does the server refuse it without one?
[ ] Is a form of another site refused?
[ ] Is an extra field, such as role, ignored?
[ ] Is each text escaped where a page shows it?
[ ] Is the action refused when the state is wrong?
```

**Exemplo**

```text
POST /orders/{order_id}/approval
[x] Token: checked by check_form, for the whole application
[x] State: only an open order, and only with the price that the person saw
[x] Role:  STAFF, and the button is not the protection
```

**Cuidado:** Um campo com `type="hidden"` ou um limite no HTML não protege nada: o visitante escreve a requisição. Repita a conferência no servidor.

**Aprenda:** [Formulários de outro site](../../modules/m05/forms-from-another-site/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)

## New File Upload Checklist

Para uma mudança que recebe um arquivo de fora, ou mostra um a outra pessoa.

**Forma**

```text
[ ] Are the size and the number limited, before the whole file is read?
[ ] Do the content and the end of the name decide the type?
[ ] Is the name on the disk made by the server?
[ ] Is the file sent as an attachment, with nosniff?
[ ] Does the reader need permission for the record of the file?
[ ] Is it written what this check does not solve?
```

**Exemplo**

```text
POST /orders/{order_id}/documents
[x] Size:       5 MB, and 20 documents for each order
[x] Type:       PDF, PNG and JPEG, by kind_of
[x] Name:       secrets.token_hex(16)
[ ] Not solved: a harmful PDF for who opens it. There is no scanner
```

**Cuidado:** O tipo que o navegador envia e o nome do arquivo são textos do visitante. Uma lista que confia em um deles tem um buraco.

**Aprenda:** [Receber arquivos](../../modules/m07/receiving-files/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)

## New Integration Checklist

Para uma mudança que chama outro sistema, ou deixa outro sistema chamar o seu.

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

**Exemplo**

```text
the tracking page of the carrier
[x] Address: STOCKGATE_CARRIERS. Without it, the portal calls nobody
[x] Limits:  5 seconds, 20 kB and 4 calls at once
[x] Answer:  shown as text, and never as a page
```

**Cuidado:** Um parceiro em que você confia também pode ser atacado. Confira o que chega com o mesmo cuidado que o texto de um visitante.

**Aprenda:** [Um cliente externo seguro](../../modules/m07/a-safe-outgoing-client/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)

## Login Change Checklist

Para uma mudança no login, na senha, na recuperação, no segundo fator ou na sessão.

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

**Exemplo**

```text
POST /reset
[x] Code:     random, stored as a hash, 15 minutes, used once
[x] Sessions: sessions.end_all, after the new password
[x] Warning:  a letter tells the person
[x] Login:    the person still has to log in, with the second factor
```

**Cuidado:** Olhe toda porta que leva para dentro, e não só a que mudou. Um login forte não ajuda ao lado de uma recuperação fraca.

**Aprenda:** [Recuperação de senha segura](../../modules/m03/safe-password-reset/README.pt-BR.md) · [Documentação](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)

## New Package Checklist

Para uma mudança que acrescenta uma dependência ou passa uma para outra versão.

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

**Exemplo**

```text
python-multipart==0.0.37
[x] Needed:   FastAPI reads forms with it
[x] Locked:   requirements/runtime.txt, with hashes
[ ] Audited:  write the date and the result of pip-audit
```

**Cuidado:** Um pacote traz outros. Leia a diferença do arquivo de trava, e não só a linha que você acrescentou.

**Aprenda:** [Pacotes de que você depende](../../modules/m08/packages-you-depend-on/README.pt-BR.md) · [Documentação](https://best.openssf.org/Concise-Guide-for-Evaluating-Open-Source-Software)

## Release Checklist

Para o momento antes de uma versão nova chegar às pessoas que a usam.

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

**Exemplo**

```bash
python -m pytest -q
bandit -q -r app
pip-audit --require-hashes --disable-pip -r requirements/runtime.txt
cyclonedx-py requirements requirements/runtime.txt --output-reproducible -o sbom.json
```

**Cuidado:** Verificações verdes dizem que problemas conhecidos estão ausentes. Elas não dizem que a versão é segura, então mantenha prontos o log, os alertas e o plano.

**Aprenda:** [Verificações de segurança no pipeline](../../modules/m08/security-checks-in-the-pipeline/README.pt-BR.md) · [Documentação](https://csrc.nist.gov/pubs/sp/800/218/final)

## Incident Checklist

Para as primeiras horas depois que alguém percebe que um ataque pode ter funcionado.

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

**Exemplo**

```bash
python -m app.alerts data/events/2026-12-28.jsonl
```

**Cuidado:** Leia a lista em um dia calmo, com os nomes e os telefones já escritos. Em um incidente, ninguém tem tempo de discutir quem decide.

**Aprenda:** [Responder a um incidente](../../modules/m08/responding-to-an-incident/README.pt-BR.md) · [Documentação](https://csrc.nist.gov/pubs/sp/800/61/r3/final)

---

[Guia](../../docs/localized/README.pt-BR.md) · [Referência](../README.pt-BR.md) · [Anterior: Logs e incidentes](../logs-and-incidents/README.pt-BR.md)
