# Database Security and Access Management with PostgreSQL

### A Hands-On Instructional Module

---

## Learning Objectives

By the end of this module, learners will be able to:

1. Explain authentication and authorization mechanisms in database systems.
2. Create and manage database users, roles, and privileges.
3. Apply the principle of least privilege.
4. Identify common database security threats and implement appropriate access controls.

## Topics Covered

- Authentication and authorization
- Users and roles
- Ownership and privileges
- `GRANT` and `REVOKE`
- Role hierarchy
- Principle of least privilege
- Database security principles
- SQL injection
- Password security
- Encryption, SSL/TLS
- Auditing and logging

## Tools Required

- PostgreSQL (version 13+) installed locally or accessible remotely
- pgAdmin 4 (GUI) — optional but recommended for visual confirmation
- `psql` command-line client
- A superuser account (typically `postgres`) for the initial setup steps

---

## Part 1 — Concepts

### 1.1 Authentication vs. Authorization

| Concept | Question it answers | PostgreSQL mechanism |
| --- | --- | --- |
| **Authentication** | "Who are you?" | Login roles + password/identity verification, controlled by `pg_hba.conf` |
| **Authorization** | "What are you allowed to do?" | Privileges granted to roles via `GRANT`/`REVOKE`, ownership, role membership |

PostgreSQL does not separate "users" and "roles" internally — a **role** is the single underlying object. A role becomes a "user" in the conventional sense when it is created `WITH LOGIN`. A role without login rights behaves like a **group** used to bundle privileges.

Authentication in PostgreSQL is governed by the `pg_hba.conf` file, which maps connection type, database, user, and source address to an authentication method — common methods are `trust`, `password`, `md5`, `scram-sha-256`, `peer`, and `cert`. Authorization, by contrast, happens entirely inside the database via the privilege system once a connection is authenticated.

### 1.2 Users, Roles, and Ownership

- Every object (table, schema, database, function) has an **owner**, normally the role that created it.
- The owner implicitly holds all privileges on that object and can grant or revoke privileges to other roles.
- Roles can be members of other roles (**role hierarchy**), inheriting their privileges unless `NOINHERIT` is specified.

### 1.3 The Principle of Least Privilege (PoLP)

Each role should be granted **only the minimum privileges necessary** to perform its function — nothing more. In practice this means:

- Avoid granting superuser status except to database administrators.
- Grant privileges on specific objects/columns rather than `ALL`.
- Prefer role-based grouping over granting privileges to individual users directly.
- Revoke default public privileges (`PUBLIC` role) that PostgreSQL grants by default on new schemas/databases.

### 1.4 Common Database Security Threats

| Threat | Description | Primary Control |
| --- | --- | --- |
| SQL Injection | Malicious input alters query logic | Parameterized queries, input validation, least-privilege accounts |
| Credential theft / weak passwords | Brute force or leaked credentials | `scram-sha-256`, strong password policy, `pgcrypto` |
| Privilege escalation | Over-permissioned accounts misused | Least privilege, role hierarchy review |
| Data interception | Unencrypted network traffic | SSL/TLS |
| Unauthorized access from network | Open listen addresses | `pg_hba.conf` restrictions, firewalls |
| Lack of accountability | No record of who did what | Auditing and logging (`pgAudit`, `log_statement`) |

### 1.5 Password Security

- Use `scram-sha-256` (PostgreSQL's modern password hashing) instead of the deprecated `md5`.
- Enforce complexity/rotation via OS-level policy or extensions (e.g., `passwordcheck`).
- Never store plaintext credentials in application code — use environment variables or secret managers.

### 1.6 Encryption and SSL/TLS

- **In transit:** enable SSL in `postgresql.conf` (`ssl = on`) and require it per-connection in `pg_hba.conf` (`hostssl`).
- **At rest:** use filesystem/volume encryption, or column-level encryption via the `pgcrypto` extension for highly sensitive fields (e.g., SSNs).

### 1.7 Auditing and Logging

- `log_connections`, `log_disconnections`, `log_statement = 'ddl'` (or `'all'` for full auditing) in `postgresql.conf`.
- The `pgAudit` extension provides detailed, session/object-level audit logging for compliance requirements.

---

## Part 2 — Hands-On Lab: Simulating Authentication, Authorization, Users, Privileges, GRANT and REVOKE

This lab is broken into three stages, moving from simplest to most realistic:

- **Stage 0** — pure user management in isolation (no roles, no privileges yet).
- **Stage 1** — granting privileges directly to a single user.
- **Stage 2** — introducing group roles, role hierarchy, and a full three-role enterprise scenario (`loan_admin`, `loan_officer`, `auditor`).

> Run these steps in `psql` or pgAdmin's Query Tool, connected as a superuser (e.g., `postgres`).

### Stage 0 — Pure User Management (No Roles or Privileges Yet)

Before touching roles or privileges, get comfortable with users on their own. In PostgreSQL, a "user" is simply a role created `WITH LOGIN` — `CREATE USER` is shorthand for `CREATE ROLE ... WITH LOGIN`.

**0.1 — Create a simple user**

```sql
CREATE USER bob WITH PASSWORD 'Str0ng!Pass_B';
```

**0.2 — List existing users/roles**

```sql
\du
```

*pgAdmin equivalent:* expand **Login/Group Roles** under your server — `bob` appears with a "Can login?" checkmark.

**0.3 — Connect as that user to confirm authentication works**

Open a *new* terminal/connection:

```bash
psql -h localhost -U bob -d loan_system_demo
```

You'll be prompted for the password. At this point `bob` can log in but has **no privileges**. Try:

```sql
SELECT * FROM lending.customers;
-- ERROR: permission denied for schema lending
```

This error is expected and instructive: authentication succeeded (you got in), but authorization hasn't been configured (you can't do anything yet). It's the clearest way to see the authentication/authorization split in practice.

**0.4 — Modify the user**

```sql
ALTER USER bob WITH PASSWORD 'NewPass_2026!';
ALTER USER bob VALID UNTIL '2027-01-01';
ALTER USER bob WITH NOLOGIN;   -- temporarily disable login
ALTER USER bob WITH LOGIN;     -- re-enable
```

**0.5 — Drop the user (cleanup before moving on)**

```sql
DROP USER bob;
```

### Stage 1 — Privileges on a Single User (No Groups Yet)

Recreate `bob`, then grant privileges **directly** to him — no group roles involved — so the effect of `GRANT`/`REVOKE` is easy to isolate.

```sql
CREATE USER bob WITH PASSWORD 'Str0ng!Pass_B';
GRANT CONNECT ON DATABASE loan_system_demo TO bob;
GRANT USAGE ON SCHEMA lending TO bob;
GRANT SELECT ON lending.customers TO bob;
```

Reconnect as `bob` and re-run the earlier query:

```sql
SELECT * FROM lending.customers;   -- now succeeds
SELECT * FROM lending.loans;       -- still denied — no privilege granted on this table yet
```

Try revoking what you just granted, and confirm access disappears again:

```sql
REVOKE SELECT ON lending.customers FROM bob;
```

```sql
SELECT * FROM lending.customers;   -- denied again
```

This is the whole `GRANT`/`REVOKE` mechanic in its simplest form: one user, one table, one privilege. Once this feels intuitive, group roles (Stage 2) are just a way to apply the same mechanic to *many* users at once instead of repeating it per user.

Drop `bob` again before moving to Stage 2 so the full scenario below starts clean:

```sql
DROP USER bob;
```

### Stage 2 — Group Roles, Role Hierarchy, and the Full Scenario

This stage simulates a small **enterprise loan management system** scenario (matching a realistic domain) with three role types: `loan_admin`, `loan_officer`, and `auditor`.

### Step 1 — Create a Practice Database

```sql
CREATE DATABASE loan_system_demo;
\c loan_system_demo
```

*pgAdmin equivalent:* right-click **Databases → Create → Database**, name it `loan_system_demo`.

### Step 2 — Create Sample Tables

```sql
CREATE SCHEMA lending;

CREATE TABLE lending.customers (
    customer_id SERIAL PRIMARY KEY,
    full_name   VARCHAR(100) NOT NULL,
    national_id VARCHAR(20) NOT NULL
);

CREATE TABLE lending.loans (
    loan_id     SERIAL PRIMARY KEY,
    customer_id INT REFERENCES lending.customers(customer_id),
    amount      NUMERIC(12,2) NOT NULL,
    status      VARCHAR(20) DEFAULT 'pending'
);

INSERT INTO lending.customers (full_name, national_id)
VALUES ('Juan Dela Cruz', 'PH-0001'), ('Maria Santos', 'PH-0002');

INSERT INTO lending.loans (customer_id, amount, status)
VALUES (1, 50000.00, 'approved'), (2, 20000.00, 'pending');
```

### Step 3 — Revoke Default Public Access (Least Privilege Baseline)

By default, PostgreSQL grants `CONNECT` on databases and (in older versions) `CREATE` on the `public` schema to the `PUBLIC` pseudo-role. Lock this down first.

```sql
REVOKE ALL ON DATABASE loan_system_demo FROM PUBLIC;
REVOKE ALL ON SCHEMA lending FROM PUBLIC;
```

### Step 4 — Create Roles (Simulating Authentication Setup)

```sql
-- Group roles (no login) — used to bundle privileges
CREATE ROLE loan_admin_grp;
CREATE ROLE loan_officer_grp;
CREATE ROLE auditor_grp;

-- Login roles (actual "users")
CREATE ROLE alice WITH LOGIN PASSWORD 'Str0ng!Pass_A' VALID UNTIL '2027-01-01';
CREATE ROLE bob   WITH LOGIN PASSWORD 'Str0ng!Pass_B';
CREATE ROLE carla WITH LOGIN PASSWORD 'Str0ng!Pass_C';

-- Assign users to group roles (role hierarchy / membership)
GRANT loan_admin_grp   TO alice;
GRANT loan_officer_grp TO bob;
GRANT auditor_grp      TO carla;
```

> `alice` is a database administrator, `bob` is a loan officer who processes applications, `carla` is a read-only auditor.

### Step 5 — Grant Privileges by Role (Applying Least Privilege)

```sql
-- Admin group: full control over the lending schema
GRANT ALL PRIVILEGES ON SCHEMA lending TO loan_admin_grp;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA lending TO loan_admin_grp;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA lending TO loan_admin_grp;

-- Officer group: can read customers, and read/insert/update loans, but cannot delete
GRANT USAGE ON SCHEMA lending TO loan_officer_grp;
GRANT SELECT ON lending.customers TO loan_officer_grp;
GRANT SELECT, INSERT, UPDATE ON lending.loans TO loan_officer_grp;
GRANT USAGE ON SEQUENCE lending.loans_loan_id_seq TO loan_officer_grp;

-- Auditor group: strictly read-only, no write access anywhere
GRANT USAGE ON SCHEMA lending TO auditor_grp;
GRANT SELECT ON ALL TABLES IN SCHEMA lending TO auditor_grp;
```

Grant `CONNECT` explicitly to each group since we revoked `PUBLIC` access:

```sql
GRANT CONNECT ON DATABASE loan_system_demo TO loan_admin_grp, loan_officer_grp, auditor_grp;
```

### Step 6 — Simulate Authentication as Each User

Open a **new connection** as each role to simulate real login/authentication (rather than switching roles within one session), e.g. from a terminal:

```bash
psql -h localhost -U bob -d loan_system_demo
```

You will be prompted for `bob`'s password — this is PostgreSQL's authentication step in action (governed by `pg_hba.conf`). In pgAdmin, this is equivalent to registering a new server connection using `bob`'s credentials.

### Step 7 — Test Authorization Boundaries

As **bob** (loan_officer_grp), test allowed and disallowed actions:

```sql
-- Allowed: reading customers, inserting a loan
SELECT * FROM lending.customers;
INSERT INTO lending.loans (customer_id, amount, status) VALUES (2, 15000, 'pending');

-- Disallowed: deleting a loan should fail (no DELETE privilege granted)
DELETE FROM lending.loans WHERE loan_id = 1;
-- Expect: ERROR: permission denied for table loans
```

As **carla** (auditor_grp), confirm read-only enforcement:

```sql
SELECT * FROM lending.loans;          -- Allowed
INSERT INTO lending.loans (customer_id, amount) VALUES (1, 999); -- Denied
```

This demonstrates authorization enforcement independent of authentication — all three users authenticate successfully, but the database limits *what* each is authorized to do.

### Step 8 — Revoke a Privilege (Responding to a Changed Requirement)

Suppose loan officers should no longer be able to update loan status directly (e.g., that becomes an admin-only action after a policy change):

```sql
REVOKE UPDATE ON lending.loans FROM loan_officer_grp;
```

Re-test as `bob`:

```sql
UPDATE lending.loans SET status = 'approved' WHERE loan_id = 2;
-- Expect: ERROR: permission denied for table loans
```

### Step 9 — Role Hierarchy Example

Create a `senior_officer` role that inherits everything from `loan_officer_grp` plus extra rights:

```sql
CREATE ROLE senior_officer_grp;
GRANT loan_officer_grp TO senior_officer_grp;
GRANT UPDATE ON lending.loans TO senior_officer_grp;

GRANT senior_officer_grp TO bob;   -- bob is promoted
```

`bob` now inherits both sets of privileges through role membership — this is PostgreSQL's **role hierarchy** in practice.

### Step 10 — Column-Level Privilege (Fine-Grained Least Privilege)

Restrict the auditor to viewing loan data but **not** sensitive national ID numbers:

```sql
REVOKE SELECT ON lending.customers FROM auditor_grp;
GRANT SELECT (customer_id, full_name) ON lending.customers TO auditor_grp;
```

As `carla`:

```sql
SELECT customer_id, full_name FROM lending.customers;      -- Allowed
SELECT national_id FROM lending.customers;                 -- Denied
```

### Step 11 — Enforce SCRAM Authentication (Password Security)

Check/set the password encryption method:

```sql
SHOW password_encryption;          -- should return scram-sha-256 (PG 14+ default)
SET password_encryption = 'scram-sha-256';
ALTER ROLE bob WITH PASSWORD 'NewStr0ng!Pass_B';
```

In `pg_hba.conf`, ensure entries use `scram-sha-256` rather than `md5` or `trust`:

```
# TYPE  DATABASE        USER            ADDRESS                 METHOD
host    loan_system_demo alice,bob,carla 127.0.0.1/32            scram-sha-256
```

Reload configuration after editing:

```sql
SELECT pg_reload_conf();
```

### Step 12 — Basic Auditing Setup

```sql
ALTER SYSTEM SET log_connections = 'on';
ALTER SYSTEM SET log_disconnections = 'on';
ALTER SYSTEM SET log_statement = 'ddl';
SELECT pg_reload_conf();
```

Review who did what:

```sql
SELECT usename, datname, query, query_start
FROM pg_stat_activity
WHERE datname = 'loan_system_demo';
```

### Step 13 — Cleanup / Reset (Optional)

```sql
REVOKE ALL PRIVILEGES ON ALL TABLES IN SCHEMA lending FROM loan_admin_grp, loan_officer_grp, auditor_grp, senior_officer_grp;
DROP ROLE bob, alice, carla;
DROP ROLE loan_admin_grp, loan_officer_grp, auditor_grp, senior_officer_grp;
DROP SCHEMA lending CASCADE;
```

---

## Part 3 — SQL Injection Demonstration (Conceptual)

Illustrate to learners why least privilege matters as a *defense-in-depth* layer even when input isn't sanitized:

```sql
-- Vulnerable pattern (application-level, illustrative only — do not execute as-is)
-- query = "SELECT * FROM lending.customers WHERE full_name = '" + userInput + "'"
-- If userInput = "' OR '1'='1", the WHERE clause becomes always-true
```

Mitigations to discuss:

1. Always use **parameterized queries** / prepared statements (`$1`, `$2` placeholders in PostgreSQL drivers).
2. Run application connections under a **least-privilege role** (e.g., `loan_officer_grp`) — never the superuser — so that even a successful injection is bounded by that role's grants.
3. Validate and sanitize input at the application layer as a first line of defense.

---

## Assessment / Discussion Questions

1. Explain the difference between authentication and authorization using the `pg_hba.conf` file and the `GRANT` system as examples.
2. Why are `loan_admin_grp`, `loan_officer_grp`, and `auditor_grp` created as roles without `LOGIN`, while `alice`, `bob`, and `carla` are created `WITH LOGIN`?
3. Describe two ways this lab enforced the principle of least privilege.
4. If `bob`'s database credentials were leaked, what is the maximum damage possible given the privileges granted in Step 5, before Step 8's revoke? After it?
5. Why does restricting the database role used by an application (Part 3) reduce the impact of a SQL injection vulnerability even if the injection itself isn't prevented?

---

## Summary Cheat Sheet

| Task | Command |
| --- | --- |
| Create login role | `CREATE ROLE name WITH LOGIN PASSWORD '...';` |
| Create group role | `CREATE ROLE name;` |
| Add user to group | `GRANT group_role TO user_role;` |
| Grant table privilege | `GRANT SELECT, INSERT ON table TO role;` |
| Grant column privilege | `GRANT SELECT (col1, col2) ON table TO role;` |
| Revoke privilege | `REVOKE privilege ON object FROM role;` |
| Remove default public access | `REVOKE ALL ON DATABASE/SCHEMA FROM PUBLIC;` |
| Check current grants | `\dp table_name` (psql) or Properties → Security tab (pgAdmin) |
| Enforce SCRAM | `SET password_encryption = 'scram-sha-256';` |
| Reload config | `SELECT pg_reload_conf();` |