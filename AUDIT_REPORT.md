# Security Audit Report — Finance Lab API

## Methodology

This API (FastAPI + MariaDB) was audited as an outsider would: every endpoint was tested through Postman and the `/docs` page, without prior trust in the existing code. For each finding, the affected route, the exploit, and the matching OWASP Top 10 (2021) category are listed below. All findings have been fixed and are proven by the accompanying Postman collection (`finance_lab_audit.postman_collection.json`).

Findings are ordered from most to least severe.

---

## 1. Critical — Broken Access Control (OWASP A01:2021)

**Routes affected:** all routes except `/login`.

**Finding:** None of the endpoints required authentication. Any anonymous client could read every client, account and transaction, create or delete clients, and transfer money between accounts.

**Fix:** Added JWT-based authentication (`auth.py`) and a `exiger_role()` dependency enforcing three access levels (`lecteur`, `gestionnaire`, `admin`) on every route except `/login` and `/inscription`.

**Proof:** Postman collection, folder *"2. Broken Access Control"* — requests without a token return `401`; requests with insufficient role return `403`.

---

## 2. Critical — Privilege Escalation (OWASP A01:2021)

**Route affected:** `POST /inscription`.

**Finding:** The signup endpoint accepted a client-supplied `role` field with no restriction, allowing anyone to self-register as `admin`.

**Fix:** The server now ignores any `role` sent by the client and always assigns `lecteur` on signup.

**Proof:** Postman collection, folder *"3. Privilege Escalation"* — a signup request with `"role":"admin"` succeeds, but the resulting JWT always carries `role: lecteur`.

---

## 3. Critical — SQL Injection (OWASP A03:2021)

**Routes affected:** `/login`, `/clients`, `/clients/{id}`, `/comptes/{id}`, `/transactions`, `/virements`, and all write operations in `depot.py`.

**Finding:** Every SQL query was built by string interpolation (f-strings), directly embedding user input into the query text (e.g. `WHERE login = '{login}'`). This allowed authentication bypass and arbitrary data manipulation through crafted input.

**Fix:** All queries were rewritten to use parameterized placeholders (`%s`) passed through PyMySQL's own parameter binding, never string concatenation.

**Proof:** Postman collection, folder *"4. Injection"* — a classic `' OR '1'='1` payload and a `login' -- ` comment-injection attempt both fail to bypass authentication or leak data.

---

## 4. High — Cryptographic Failures: Plaintext Passwords (OWASP A02:2021)

**Finding:** Passwords were stored in plain text in the `utilisateurs` table and returned in full in the `/login` response body, exposing them to anyone intercepting the response or reading the database.

**Fix:** Passwords are now hashed with bcrypt before storage (`auth.hacher_mot_de_passe`), verified with `bcrypt.checkpw`, and never included in any API response (`lister_utilisateurs` excludes the password column entirely; `/login` returns only a JWT).

**Proof:** `SELECT mot_de_passe FROM utilisateurs` shows bcrypt hashes (`$2b$...`); Postman test on `/utilisateurs` asserts no response object contains a `mot_de_passe` field.

---

## 5. High — Stored Cross-Site Scripting (OWASP A03:2021)

**Route affected:** `GET /clients/{id}/fiche`.

**Finding:** Client-provided fields (`nom`, `prenom`, `email`, `telephone`) were inserted directly into an HTML response without escaping, allowing a stored XSS payload (e.g. `<script>alert(1)</script>` in the `nom` field) to execute in any browser viewing that page.

**Fix:** All fields are now escaped (`html.escape()`) before being returned.

**Proof:** Postman collection, folder *"5. XSS / Output Sanitization"* — a client created with a `<script>` tag in its name is returned with the tag escaped, not executable.

---

## 6. Medium — Security Misconfiguration: Hardcoded Secrets (OWASP A05:2021)

**Finding:** `config.py` contained the database host, user and password in plain text, committed to the Git repository. The application also connected to MariaDB with a single, broadly privileged account for all operations.

**Fix:** All secrets (DB credentials, JWT signing key) were moved to a `.env` file, excluded from version control via `.gitignore`, and loaded through environment variables. Three separate MariaDB accounts were created (`finance_lecteur`, `finance_gestionnaire`, `finance_admin`), each granted only the privileges required for its role (`SELECT` only for the reader account, `SELECT/INSERT/UPDATE` for the manager account, full privileges for admin-only operations).

**Proof:** `config.py` contains no literal credentials; `SHOW GRANTS` for each MariaDB account confirms least-privilege access.

---

## 7. Medium — Security Misconfiguration: Verbose Error Responses (OWASP A05:2021)

**Finding:** The global exception handler returned the raw exception message, its type, and the full Python traceback (file paths, line numbers, library internals) to the client on any unhandled error. `DEBUG` was also set to `True`.

**Fix:** The global exception handler now logs the full traceback server-side only (via Python's `logging` module) and returns a generic `{"message": "Erreur interne du serveur"}` to the client. `DEBUG` is set to `False`. Validation errors return a generic `{"message": "Données invalides"}` instead of exposing field-level internals.

**Proof:** Postman collection, folder *"6. Error Handling"* — an empty login request returns `422` with only a generic message, no traceback, file path, or SQL fragment.

---

## 8. Low — Overly Permissive CORS (OWASP A05:2021)

**Finding:** CORS was configured with `allow_origins=["*"]` combined with `allow_credentials=True`, a dangerous combination that can allow any website to make authenticated requests to the API on behalf of a logged-in user.

**Fix:** `allow_origins` was restricted to an explicit list of trusted origins; `allow_methods` and `allow_headers` were scoped to only what the API actually needs.

---

## 9. Low — Insecure Design: Missing Input Validation (OWASP A04:2021)

**Finding:** All request bodies were typed as raw `dict`, with no validation of type, length, format or allowed values. Malformed input (missing fields, wrong types, invalid emails) triggered unhandled exceptions and 500 errors instead of clean validation failures.

**Fix:** Pydantic models (`Connexion`, `Inscription`, `ClientEntree`, `VirementEntree`) now validate every incoming field: string length bounds, email format (`EmailStr`), allowed character patterns for logins, and strictly positive amounts for transfers.

**Proof:** Postman collection — requests with malformed bodies return `422` with a generic validation error, never a 500.

---

## Summary Table

| # | Finding | Severity | OWASP Category |
|---|---|---|---|
| 1 | No authentication on any route | Critical | A01 |
| 2 | Privilege escalation via signup role | Critical | A01 |
| 3 | SQL injection (string-built queries) | Critical | A03 |
| 4 | Plaintext passwords stored and returned | High | A02 |
| 5 | Stored XSS on client detail page | High | A03 |
| 6 | Hardcoded DB secrets, single over-privileged account | Medium | A05 |
| 7 | Verbose error responses (stack traces) | Medium | A05 |
| 8 | Overly permissive CORS | Low | A05 |
| 9 | Missing input validation | Low | A04 |

All nine findings have been remediated and are demonstrated by passing/failing requests in the accompanying Postman collection (26/26 tests passing).
