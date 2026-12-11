# **HabalGo Database Documentation and Troubleshooting Guide**

HabalGo – Ride and Booking Management System \| PostgreSQL 15+ \| Schema `habalgo` \| Database `grp00_habalgodb`

Based on the repository files: `database/01–09`, `api.php`, `config.php`, `randomize_drivers.php`, `README.md` and `CHANGELOG.md`.

## **1\. Overview**

HabalGo is a three-tier ride-hailing and booking system: a browser front end (`index.html`, `js/app.js`), a PHP JSON API (`api.php`) and a PostgreSQL database. The database holds the business rules, so the data stays valid even if the app is bypassed.

| Item | Value |
| ----- | ----- |
| DBMS | PostgreSQL 15 or higher (psql 10+ required for the roles script) |
| Database | `grp00_habalgodb` |
| Schema | `habalgo` (the API runs `SET search_path TO habalgo`) |
| Tables | 8: customer, driver, vehicle, driver\_vehicle, location, booking, payment, rating\_feedback |
| App login | `habalgo_app_user` (full CRUD, member of `app_runtime_grp`) |
| Read-only login | `habalgo_readonly_user` (SELECT only, member of `app_readonly_grp`) |
| App stack | PHP 8.0+ with `pdo_pgsql`, Apache or PHP built-in server |

## **2\. Setup and Script Order**

Create the database as `postgres`, then run the scripts in this order.

1. `CREATE DATABASE grp00_habalgodb;`  
2. `01_schema.sql` creates the schema, tables, constraints, indexes, functions and triggers.  
3. `02_seed.sql` loads 10 sample drivers and 2 sample customers. It is safe to re-run (`ON CONFLICT DO NOTHING`).  
4. `03_roles_and_privileges.sql` creates roles and logins. Passwords are passed with `psql -v`, never stored in the file:

`psql -U postgres -d grp00_habalgodb -v app_password=YOUR_APP_PASSWORD -v readonly_password=YOUR_READONLY_PASSWORD -f database/03_roles_and_privileges.sql`

5. Copy `.env.example` to `.env` and set `DB_PASS` to the app password.  
6. Start the app with `php -S localhost:8000` (or place the folder in `xampp/htdocs`).

Verification queries:

* `\dt habalgo.*` lists 8 tables.  
* `\du habalgo*` shows the login roles.  
* `SELECT count(*) FROM habalgo.driver;` returns 10 on a fresh seed.

### **Scripts 04 to 09 (existing databases only)**

New installs already get all of these rules from `01_schema.sql`. Scripts 04 to 09 exist to upgrade a database that was built from an older schema. Each one first runs check queries that should return 0 rows, and only then adds the rule.

| Script | Adds |
| ----- | ----- |
| `04_payment_rules.sql` | `ck_payment_method`, `ck_payment_status`, `uq_payment_one_active` |
| `05_vehicle_rules.sql` | Plate and vehicle type checks, driver-vehicle uniqueness, deferred triggers |
| `06_booking_rules.sql` | `uq_booking_driver_active` |
| `07_payment_lock.sql` | `trg_payment_lock` |
| `08_booking_lock.sql` | `trg_booking_lock` |
| `09_phone_rules.sql` | `ck_customer_phone_format`, `ck_driver_phone_format` |

## **3\. Entity Relationships**

* A customer makes many bookings (`booking.customer_id`).  
* A driver is assigned to many bookings over time (`booking.driver_id`, nullable).  
* A booking has one pickup and one drop-off location (two foreign keys to `location`).  
* A booking can have many payments, but only one active payment at a time.  
* A booking can have one rating per customer.  
* `driver_vehicle` is the junction table that links drivers and vehicles and keeps assignment history (`assigned_from`, `assigned_to`). A row with `assigned_to IS NULL` is the current assignment.

## **4\. Data Dictionary**

### **customer**

| Column | Type | Rules |
| ----- | ----- | ----- |
| customer\_id | SERIAL | Primary key |
| name | VARCHAR(100) | Required |
| phone | VARCHAR(20) | Required, `ck_customer_phone_format`: `^09[0-9]{9}$` |
| email | VARCHAR(254) | Required, unique |

### **driver**

| Column | Type | Rules |
| ----- | ----- | ----- |
| driver\_id | SERIAL | Primary key |
| name | VARCHAR(100) | Required |
| phone | VARCHAR(20) | Required, `ck_driver_phone_format`: 11 digits starting with 09 |
| license\_no | VARCHAR(50) | Required, unique, `ck_driver_license_format`: `^[A-Z][0-9]{2}-[0-9]{2}-[0-9]{6}$` (example `N01-23-000001`) |

### **vehicle**

| Column | Type | Rules |
| ----- | ----- | ----- |
| vehicle\_id | SERIAL | Primary key |
| plate\_no | VARCHAR(20) | Required, unique, `ck_vehicle_plate_format`: 6 characters from A-Z and 0-9 with exactly 3 letters (ABC123, 534SDS, A1B2C3) |
| vehicle\_type | VARCHAR(50) | Required, one of Motorcycle, Tricycle, Car, Van (`ck_vehicle_type`) |
| model | VARCHAR(50) | Required |

### **driver\_vehicle**

| Column | Type | Rules |
| ----- | ----- | ----- |
| driver\_id | INT | FK to driver, ON DELETE RESTRICT, part of primary key |
| vehicle\_id | INT | FK to vehicle, ON DELETE RESTRICT, part of primary key |
| assigned\_from | TIMESTAMP | Required |
| assigned\_to | TIMESTAMP | Null means current. `ck_assignment_dates`: must be on or after assigned\_from |

Indexes `uq_vehicle_one_active_driver` and `uq_driver_one_active_vehicle` allow only one open assignment per vehicle and per driver.

### **location**

| Column | Type | Rules |
| ----- | ----- | ----- |
| location\_id | SERIAL | Primary key |
| address | VARCHAR(255) | Required |
| city | VARCHAR(100) | Required |

### **booking**

| Column | Type | Rules |
| ----- | ----- | ----- |
| booking\_id | SERIAL | Primary key |
| customer\_id | INT | Required, FK to customer, ON DELETE RESTRICT |
| driver\_id | INT | Nullable, FK to driver, ON DELETE SET NULL |
| pickup\_location\_id | INT | Required, FK to location, ON DELETE RESTRICT |
| dropoff\_location\_id | INT | Required, FK to location, ON DELETE RESTRICT |
| booking\_date | TIMESTAMP | Default CURRENT\_TIMESTAMP |
| booking\_status | VARCHAR(50) | Default Pending, one of Pending, Confirmed, In Progress, Completed, Cancelled (`ck_booking_status`) |

### **payment**

| Column | Type | Rules |
| ----- | ----- | ----- |
| payment\_id | SERIAL | Primary key |
| booking\_id | INT | Required, FK to booking, ON DELETE RESTRICT |
| amount | NUMERIC(10,2) | Required, greater than 0 |
| method | VARCHAR(50) | Required, one of Cash, GCash, Maya, Card (`ck_payment_method`) |
| status | VARCHAR(50) | Default Pending, one of Pending, Paid, Failed, Refunded (`ck_payment_status`) |

### **rating\_feedback**

| Column | Type | Rules |
| ----- | ----- | ----- |
| rating\_id | SERIAL | Primary key |
| booking\_id | INT | Required, FK to booking, ON DELETE RESTRICT |
| customer\_id | INT | Required, FK to customer, ON DELETE RESTRICT |
| rating | INT | Required, 1 to 5 |
| feedback | TEXT | Optional |

Unique constraint `uq_rating_booking_customer` allows one rating per booking per customer.

### **Secondary indexes**

`idx_booking_customer`, `idx_booking_driver`, `idx_booking_date`, `idx_payment_booking`, `idx_rating_booking`.

## **5\. Business Rules and How They Are Enforced**

| Rule | Database mechanism | Also checked in api.php |
| ----- | ----- | ----- |
| One active payment (Pending or Paid) per booking | Partial unique index `uq_payment_one_active` | Yes, with a clearer message |
| Cancelled bookings cannot be paid | None (app only) | Yes |
| Paid payment can only change to Refunded; Refunded is fully locked; neither can be deleted | Trigger `trg_payment_lock` | Yes |
| Completed bookings cannot be edited or deleted | Trigger `trg_booking_lock` | Yes |
| A driver can be on only one active ride (Pending, Confirmed, In Progress) | Partial unique index `uq_booking_driver_active` | Yes |
| Every vehicle must have a current driver | Deferred constraint triggers `trg_vehicle_requires_driver`, `trg_assignment_keeps_driver` (checked at COMMIT) | Yes (driver required in form and API) |
| One driver per vehicle and one vehicle per driver | Indexes `uq_vehicle_one_active_driver`, `uq_driver_one_active_vehicle` | Yes |
| Only completed bookings can be rated | None (app only) | Yes |
| Pickup and drop-off must differ | None (app only) | Yes |
| Phone numbers are 11 digits starting with 09 | Check constraints | Yes (also normalizes \+63 917... and 9171234567 to 09171234567\) |
| Plate numbers have no spaces or dashes | Check constraint | Yes (strips and uppercases before saving) |

Rules marked "None (app only)" are enforced only by `api.php`. Someone inserting rows directly with SQL could bypass them.

### **Automatic behavior in the API**

* A new booking always gets a random available driver: one with a current vehicle and no other active ride.  
* A booking with a driver and status Pending is automatically set to Confirmed.  
* Customers are created through a new booking. An existing name (case-insensitive) reuses that customer.  
* The Customers page lists only customers who have at least one booking.  
* Locations are looked up by address and city (case-insensitive) and created if missing.

## **6\. Security and Access Control**

| Role | Type | Permissions |
| ----- | ----- | ----- |
| `app_runtime_grp` | Group (NOLOGIN) | SELECT, INSERT, UPDATE, DELETE on all schema tables; USAGE and SELECT on sequences |
| `app_readonly_grp` | Group (NOLOGIN) | SELECT on all schema tables |
| `habalgo_app_user` | Login | Member of `app_runtime_grp`; used by the app |
| `habalgo_readonly_user` | Login | Member of `app_readonly_grp`; for auditors and reports |

Both groups also receive default privileges, so tables created later by `postgres` are covered automatically.

Points to be aware of:

* `config.php` has a hardcoded fallback password (`HabalGo2026`) used when `.env` and environment variables are both missing. For a real deployment, remove the fallback so a missing `.env` fails loudly.  
* `.env` is listed in `.gitignore`. Never commit it.  
* All API queries are prepared statements, which protects against SQL injection.  
* Known open issue (from CHANGELOG): the Activity 3 documentation plans four roles (`app_admin_grp`, `app_operations_grp`, `app_customer_grp`, `app_driver_grp`), but the script creates two (`app_runtime_grp`, `app_readonly_grp`). The group needs to decide which design is final and align the document and the script.

## **7\. Routine Maintenance**

### **Backup and restore**

```
pg_dump -U postgres -d grp00_habalgodb -n habalgo -F c -f habalgo_backup.dump
pg_restore -U postgres -d grp00_habalgodb --clean --if-exists habalgo_backup.dump
```

Roles are cluster-wide and are not inside a database dump. After restoring on a new server, re-run `03_roles_and_privileges.sql`.

### **Reset sample data**

To start clean during development, drop and recreate the schema, then re-run 01, 02 and 03:

```
DROP SCHEMA habalgo CASCADE;
```

This deletes all data. Use it only on a test database.

### **Generate test drivers**

`randomize_drivers.php` inserts 1 to 100 fictional drivers with valid phone and license formats. New drivers have no vehicle, so they are not picked for bookings until a vehicle is assigned to them.

### **Useful health-check queries**

```
-- Drivers who can currently take a booking
SELECT d.driver_id, d.name FROM habalgo.driver d
WHERE EXISTS (SELECT 1 FROM habalgo.driver_vehicle dv WHERE dv.driver_id = d.driver_id AND dv.assigned_to IS NULL)
  AND NOT EXISTS (SELECT 1 FROM habalgo.booking b WHERE b.driver_id = d.driver_id
                  AND b.booking_status IN ('Pending','Confirmed','In Progress'));

-- Vehicles without a current driver (should be 0 rows)
SELECT v.vehicle_id, v.plate_no FROM habalgo.vehicle v
WHERE NOT EXISTS (SELECT 1 FROM habalgo.driver_vehicle dv WHERE dv.vehicle_id = v.vehicle_id AND dv.assigned_to IS NULL);

-- Bookings with more than one active payment (should be 0 rows)
SELECT booking_id, count(*) FROM habalgo.payment
WHERE status IN ('Pending','Paid') GROUP BY booking_id HAVING count(*) > 1;

-- Revenue (matches the dashboard)
SELECT COALESCE(sum(amount),0) FROM habalgo.payment WHERE status = 'Paid';
```

## **8\. Troubleshooting Guide**

### **8.1 How the API reports errors**

The API wraps database errors into short messages. Knowing the mapping tells you where to look.

| SQLSTATE | Message shown | Meaning |
| ----- | ----- | ----- |
| 23503 | This record is linked to other records, so the change is not allowed. | Foreign key violation, usually a delete blocked by RESTRICT |
| 23505 | That value already exists. | Unique violation (email, license, plate, active payment, active driver) |
| 23514 | One of the values is not allowed. | CHECK constraint failed (format, status, amount) |
| 23502 | Please fill in all required fields. | NOT NULL violation |
| P0001 | The trigger's own message | Raised by a lock or vehicle-driver trigger |
| Any other | Database error (SQLSTATE xxxxx). | Look up the code in the PostgreSQL error code list |

For details, check the PostgreSQL server log, which shows the exact constraint name.

### **8.2 Connection and setup problems**

**"Database connection failed: ... could not find driver"**

* Cause: the `pdo_pgsql` extension is not enabled.  
* Fix: in `php.ini` remove the `;` before `extension=pdo_pgsql` and `extension=pgsql`, then restart Apache. Confirm with `php -m | grep pgsql`.

**"Database connection failed: ... password authentication failed for user habalgo\_app\_user"**

* Cause: `DB_PASS` in `.env` does not match the `app_password` used when running script 03\.  
* Fix: correct `.env`, or reset the password with `ALTER ROLE habalgo_app_user PASSWORD 'new_password';`.

**"Database connection failed: ... database "habalgo" does not exist" (or a wrong database name)**

* Cause: `.env` is missing or unreadable, so defaults apply, or `DB_NAME` is wrong.  
* Fix: confirm `.env` sits next to `config.php` and `DB_NAME=grp00_habalgodb`. Variable names must be exactly `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASS`. Note that `DB_PASSWORD` is not read.

**"Connection refused" or timeout**

* Cause: PostgreSQL is not running, or it is on a different port.  
* Fix: start the PostgreSQL service and check the port with `SHOW port;`. Match `DB_PORT`.

**"relation habalgo.customer does not exist"**

* Cause: script 01 was not run, or it ran against the wrong database.  
* Fix: connect to `grp00_habalgodb` and run `01_schema.sql`. Check with `\dt habalgo.*`.

**"permission denied for schema habalgo" or "permission denied for table ..."**

* Cause: script 03 was not run, or it was run before 01 so the grants did not cover the tables.  
* Fix: run `01_schema.sql`, then re-run script 03 (it is safe to re-run). Check with `\dp habalgo.*`.

**"permission denied for sequence ..." when adding a record**

* Cause: sequence privileges are missing.  
* Fix: `GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA habalgo TO app_runtime_grp;`

**Script 03 prints "Missing \-v app\_password=..." and quits**

* Cause: a password variable was not passed.  
* Fix: pass both `-v app_password=...` and `-v readonly_password=...`. If the `\if` lines fail with a syntax error, your psql is older than version 10\.

**Blank page or "Unknown resource." (404)**

* Cause: wrong API path or resource name.  
* Fix: valid `t` values are `dashboard`, `options`, `customers`, `vehicles`, `bookings`, `payments`, `ratings`. Run the PHP server from the project root.

### **8.3 Errors while using the app**

**"No drivers are available right now. Every driver with a vehicle is already on an active ride."**

* Cause: no driver has both a current vehicle and no active booking. Drivers added without a vehicle do not count.  
* Fix: complete or cancel an active booking, or assign a vehicle to a driver. Use the "drivers who can currently take a booking" query in section 7 to confirm.

**"That driver is already on active booking \#N."** or duplicate key on `uq_booking_driver_active`

* Cause: one driver cannot have two active rides.  
* Fix: pick another driver, choose "Random driver", or finish or cancel booking \#N first.

**"Booking \#N already has a Pending/Paid payment. Mark it Failed or Refunded before adding another."**

* Cause: `uq_payment_one_active`.  
* Fix: if the payment failed, set it to Failed. If it was Paid and the money is returned, use Refund. Then add the new payment.

**"This booking was cancelled, so it cannot be paid."**

* Fix: payments are only for non-cancelled bookings. Create a new booking if the ride is still wanted.

**"This payment is already Paid, so it cannot be edited or deleted. Use Refund instead."** and **"This payment was refunded and is locked."**

* Cause: `trg_payment_lock` and the matching API check protect payment records.  
* Fix: Paid rows can only be refunded. Refunded rows cannot change. To correct a mistake, add a new payment after the refund (allowed because the Refunded row is no longer active).

**"This booking is Completed and locked. It can no longer be edited or deleted."**

* Cause: `trg_booking_lock`.  
* Fix: this is by design. If a test record must be removed during development, see 8.5.

**"Only completed bookings can be rated."**, or the review dropdown is empty

* Cause: the booking is not Completed, or it was already reviewed (`uq_rating_booking_customer`).  
* Fix: set the booking to Completed first. Each booking can be reviewed once per customer.

**"Phone number must be 11 digits starting with 09."**

* Fix: use a format like `09171234567`. The app also accepts `+63 917 123 4567` and `9171234567`. Inserts made directly in SQL must already use the 09 format.

**"Enter a valid email address..."** or "That value already exists." on a customer

* Cause: invalid format, or the email is already used by another customer (email is unique).  
* Fix: correct the email or use a different one.

**"Plate number must have exactly 3 letters and 3 numbers..."**

* Fix: use 6 characters with exactly 3 letters, for example `ABC123` or `534SDS`. Spaces and dashes are removed automatically.

**"Assigned driver is required."** or "That driver already has vehicle XXX123. One driver, one vehicle."\*\*

* Cause: every vehicle needs a driver, and a driver can hold only one vehicle.  
* Fix: choose a driver from the list (it shows only drivers without a vehicle, plus the vehicle's own driver when editing).

**"Vehicle XXX123 must have an assigned driver."** (raised at commit)

* Cause: a deferred trigger found a vehicle with no open assignment. This only happens when the vehicle is saved without its driver\_vehicle row in the same transaction.  
* Fix: in manual SQL, insert the vehicle and its assignment inside one `BEGIN ... COMMIT`.

**"Customers are added through New booking."**

* Cause: by design, the API refuses a direct customer POST.  
* Fix: use New booking and enter the customer's name, phone and email.

**"Phone and email are required when creating a new customer."**

* Cause: the name entered in New booking did not match an existing customer, so the app tried to create one.  
* Fix: fill in phone and email, or correct the spelling of an existing customer's name.

### **8.4 Data that looks wrong**

**A customer exists in the database but is not on the Customers page**

* Cause: the page lists only customers with at least one booking. The 2 seeded customers have no bookings, so they do not show.  
* Fix: create a booking for them, or query `habalgo.customer` directly.

**Two people with the same name got merged into one customer**

* Cause: New booking matches customers by name only (case-insensitive).  
* Fix: use a distinguishing name (for example a middle initial). Consider matching on email in a future version.

**Totals are concatenated (500 \+ 150 shows 500,150)**

* Cause: numbers were joined as text. This was fixed in the cleanup release. If you see it again, an old copy of `app.js` or `api.php` is being used. Clear the browser cache.

**Dashboard revenue differs from your own calculation**

* Cause: revenue counts only payments with status Paid. Pending, Failed and Refunded are excluded.

**A booking shows no driver**

* Cause: `driver_id` is nullable and uses ON DELETE SET NULL, so it is empty if the driver was removed or never assigned.  
* Fix: edit the booking and choose "Random driver".

**Seed script shows no new rows**

* Cause: `ON CONFLICT DO NOTHING` skips rows whose email or license number already exist. This is normal for re-runs.

### **8.5 Foreign key and locking issues when deleting**

**Delete fails with "linked to other records" (23503)**

* Cause: foreign keys use ON DELETE RESTRICT. A customer with bookings, a location in use, a booking with payments or ratings, or a driver or vehicle with assignment rows cannot be deleted.  
* Fix: delete in child-to-parent order: ratings, payments, bookings, then customers or locations. Remove or end driver\_vehicle rows before deleting a driver. Deleting a vehicle in the app removes its assignment rows automatically.

**Deleting a driver fails with "Booking N is Completed and locked."**

* Cause: `booking.driver_id` is ON DELETE SET NULL, and that action performs an UPDATE on the driver's bookings. Completed bookings are locked by `trg_booking_lock`, so the update, and therefore the driver delete, is rejected.  
* Fix: this follows from the design (completed rides are permanent history), so keep the driver record. If a driver must be removed from a test database, temporarily disable the trigger and re-enable it right after:

```
ALTER TABLE habalgo.booking DISABLE TRIGGER trg_booking_lock;
-- remove the test data
ALTER TABLE habalgo.booking ENABLE TRIGGER trg_booking_lock;
```

Only do this on development data, and only as the table owner or superuser. The same method works for `trg_payment_lock`.

### **8.6 Problems when running upgrade scripts 04 to 09**

**The script stops with a duplicate or check-violation error**

* Cause: existing rows break the new rule. Each script has "Step 1" queries that list the offending rows.  
* Fix: run the Step 1 queries, correct or remove the listed rows (examples are in the script comments), then re-run Step 2\. The scripts use transactions where noted, so a failed run changes nothing.

**"constraint ... already exists" or "relation ... already exists"**

* Cause: the rule is already present, for example because the database was built from the current `01_schema.sql`.  
* Fix: no action needed. Confirm with `\d habalgo.<table>`.

**Phone rules (09) fail on existing data**

* Cause: old rows use formats such as `+63917...`.  
* Fix: update them first, for example `UPDATE habalgo.customer SET phone = '0' || right(regexp_replace(phone,'[^0-9]','','g'), 10) WHERE phone !~ '^09[0-9]{9}$';` and review the result before adding the constraint.

### **8.7 Quick diagnostic checklist**

1. Is PostgreSQL running and reachable on the configured port?  
2. Does `.env` exist next to `config.php`, with the five exact variable names?  
3. Does `psql -U habalgo_app_user -d grp00_habalgodb -h localhost` connect with that password?  
4. Does `\dt habalgo.*` show 8 tables?  
5. Does `\dp habalgo.*` show privileges for `app_runtime_grp`?  
6. Is `pdo_pgsql` loaded (`php -m`)?  
7. What does the exact constraint or trigger name in the PostgreSQL log say? Map it to section 5\.

## **9\. Known Limitations and Suggestions**

* Role design mismatch with the Activity 3 document (see section 6).  
* Several rules are enforced only in `api.php` (cancelled-payment check, rated-bookings-must-be-completed, different pickup and drop-off). Adding database triggers or CHECK logic would make them bypass-proof.  
* Customers are matched by name only, so duplicates by name merge.  
* `config.php` contains a fallback password that should be removed outside classroom use.  
* Payment amounts are not tied to a fare calculation; the amount is entered manually.

