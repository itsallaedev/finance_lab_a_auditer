## Summary

This PR fixes all 9 security vulnerabilities identified during the audit of the Finance Lab API, covering authentication, access control, SQL injection, XSS, secret management, and error handling. See `AUDIT_REPORT.md` for the full findings and their OWASP classification.

## Changes

- **Authentication (`auth.py`, new file):** JWT-based login with a 30-minute token expiry; passwords hashed with bcrypt, never stored or returned in plain text.
- **Access control (`main.py`):** every route except `/login` and `/inscription` now requires a valid token; role-based dependency (`exiger_role`) enforces the three access levels (`lecteur`, `gestionnaire`, `admin`) and returns `403` on insufficient rights.
- **Privilege escalation fix (`main.py`):** the client-supplied `role` field is ignored on signup; new accounts are always created as `lecteur`.
- **SQL injection fix (`depot.py`):** all queries rewritten to use parameterized placeholders instead of string interpolation.
- **XSS fix (`main.py`):** client data returned by `/clients/{id}/fiche` is HTML-escaped.
- **Least-privilege database access (`db.py`, `config.py`):** the app now connects with one of three dedicated MariaDB accounts (reader / manager / admin), each scoped to the minimum required grants, instead of a single over-privileged account.
- **Secret management (`config.py`, `.env`, `.gitignore`):** all credentials and the JWT signing key moved out of source code into environment variables.
- **Error handling (`main.py`):** generic error messages returned to clients; full tracebacks are logged server-side only.
- **Input validation (`main.py`):** Pydantic models validate type, length, format and bounds on every endpoint.
- **Password migration (`migrer_mdp.py`):** one-off script to hash the existing plaintext seed passwords with bcrypt.

## Testing

A Postman collection (`finance_lab_audit.postman_collection.json`) exercises both the fixed vulnerabilities (expected to fail/be denied) and legitimate use cases (expected to succeed) for each of the three roles. All 26 tests pass.

## Notes

- `JWT_EXPIRE_MINUTES` is currently set to 30; adjust in `.env` if a different session length is required.
- The `/clients/{id}/fiche` endpoint now returns JSON instead of an HTML page, to make output escaping straightforward to verify.
