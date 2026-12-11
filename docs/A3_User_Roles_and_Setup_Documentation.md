**User Roles and Setup Documentation (**docs/user-roles-and-setup.md**)**

## **1\. Environment & Prerequisites**

Before deploying the database or running the application, ensure the following environment components are installed and configured:

* **Database Engine:** PostgreSQL 18.6 (Default Port: 5432)  
* **Web Server & Runtime:** PHP 8.x (via XAMPP or PHP Built-in Server) with PostgreSQL extensions enabled  
* **Target Database & Schema:** Database grp00\_habalgodb with schema habalgo

### **Enabling PHP PostgreSQL Extensions (XAMPP)**

1. Open the **XAMPP Control Panel** and click **Config** next to Apache $\rightarrow$ php.ini.  
2. Locate and uncomment (remove the leading ;) the following extensions:  
3. Ini, TOML

```

extension=pdo_pgsql
extension=pgsql

```

6.   
7. Save php.ini and restart Apache.

## **2\. Application & Database Setup**

### **Step 1: Clone the Repository**

Bash

```

git clone https://github.com/jeanaroyo/HabalGo.git
cd HabalGo

```

### **Step 2: Configure Environment Variables**

Copy .env.example to .env and set your PostgreSQL connection parameters  
:

Bash

```

cp .env.example .env

```

Update .env with matching credentials (ensuring variable names align with config.php)  
:

Code snippet

```

DB_HOST=localhost
DB_PORT=5432
DB_NAME=grp00_habalgodb
DB_SCHEMA=habalgo
DB_USER=habalgo_app_user
DB_PASS=your_secure_password

```

### **Step 3: Initialize the Database & Run SQL Scripts**

Execute the SQL scripts inside database/ in exact sequential order using psql  
:

Bash

```

# 1. Create the database
psql -U postgres -c "CREATE DATABASE grp00_habalgodb;"

# 2. Run schema, seed data, roles, and business rule scripts in order
psql -U postgres -d grp00_habalgodb -f database/01_schema.sql
psql -U postgres -d grp00_habalgodb -f database/02_seed.sql
psql -U postgres -d grp00_habalgodb -f database/03_roles_and_privileges.sql
psql -U postgres -d grp00_habalgodb -f database/04_payment_rules.sql
psql -U postgres -d grp00_habalgodb -f database/05_vehicle_rules.sql
psql -U postgres -d grp00_habalgodb -f database/06_booking_rules.sql
psql -U postgres -d grp00_habalgodb -f database/07_payment_lock.sql
psql -U postgres -d grp00_habalgodb -f database/08_booking_lock.sql
psql -U postgres -d grp00_habalgodb -f database/09_phone_rules.sql

```

### **Step 4: Launch the Application**

* **Option A (PHP Built-in Server):** Run php \-S localhost:8000 in the project root and open http\://localhost:8000.  
* **Option B (XAMPP):** Place HabalGo inside xampp/htdocs/, start Apache, and open http\://localhost/HabalGo.

## **3\. Database-Level Roles & Privileges (**03\_roles\_and\_privileges.sql**)**

To enforce the **Principle of Least Privilege**, database/03\_roles\_and\_privileges.sql separates runtime application access from read-only inspection using group roles and login accounts  
:

| Login Account | Assigned Group Role | Responsibility | Granted Privileges |
| :---- | :---- | :---- | :---- |
| habalgo\_app\_user | app\_runtime\_grp | Handles live backend CRUD operations from api.php and config.php  | CONNECT on grp00\_habalgodb; USAGE on schema habalgo; SELECT, INSERT, UPDATE, DELETE on all tables; USAGE, SELECT on sequences (plus ALTER DEFAULT PRIVILEGES for future objects) |
| habalgo\_readonly\_user | app\_readonly\_grp | Used for auditing, QA checks, and reporting without risk of data mutation | CONNECT on grp00\_habalgodb; USAGE on schema habalgo; SELECT only on all tables (INSERT, UPDATE, and DELETE are denied) |

### **Post-Setup Password Rotation**

Replace placeholder passwords from 03\_roles\_and\_privileges.sql immediately after setup and keep real credentials strictly in .env (never committed to Git):

SQL

```

ALTER USER habalgo_app_user WITH PASSWORD 'your_strong_runtime_password';
ALTER USER habalgo_readonly_user WITH PASSWORD 'your_strong_readonly_password';

```

## **4\. Application-Level User Roles Matrix**

Within the HabalGo system, functional access is structured across four application roles:

| Application Role | Intended Group Role | Operational Responsibilities | Table Access Scope |
| :---- | :---- | :---- | :---- |
| **System Administrator** | app\_admin\_grp | Manages master registries, system health, and full database oversight | Full CRUD (SELECT, INSERT, UPDATE, DELETE) across all 8 tables (customer, driver, vehicle, driver\_vehicle, location, booking, payment, rating\_feedback) |
| **Operations Staff** | app\_operations\_grp | Oversees daily dispatching, vehicle pairing, and ride/delivery support | Create, Read, Update on driver\_vehicle and booking; Read on customer, driver, vehicle, location, payment, and rating\_feedback |
| **Passenger / Customer** | app\_customer\_grp | Registers profile, books rides/deliveries, pays fares, and rates trips | Create, Read, Update on own customer profile; Create & Read on booking and payment; Create & Read on rating\_feedback; Read on location |
| **Driver** | app\_driver\_grp | Manages active motorcycle pairing, accepts/updates rides, and views feedback | Read & Update on own driver profile, driver\_vehicle, and assigned booking records; Read on vehicle, location, payment, and rating\_feedback |

## **5\. Access-Control Verification Matrix**

Run these test operations after executing 03\_roles\_and\_privileges.sql to verify privilege boundaries:

| Login Account | SQL Operation | Target Object | Expected Result |
| :---- | :---- | :---- | :---- |
| habalgo\_app\_user | SELECT | habalgo.booking | **Allowed** |
| habalgo\_app\_user | INSERT / UPDATE / DELETE | habalgo.booking (unlocked) | **Allowed** (unless restricted by 07\_payment\_lock.sql or 08\_booking\_lock.sql) |
| habalgo\_readonly\_user | SELECT | habalgo.booking | **Allowed** |
| habalgo\_readonly\_user | INSERT / UPDATE / DELETE | habalgo.booking | **Denied** (ERROR: permission denied for table booking) |

