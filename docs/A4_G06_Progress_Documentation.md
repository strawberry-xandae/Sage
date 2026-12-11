**HABALGO SYSTEM PROGRESS DOCUMENTATION**

**Group No. 6**

| Members | Roles |
| :---- | :---- |
| Villareal, Mae | Project Manager |
| Barte, Roxanne | UI/UX |
| Royo, Jeana | Back-end |
| Remoquillo, Michelin | front-end |
| Balansay, Bohdana | Quality Assurance |
| Gumahin, Jewey Kristine | Quality Assurance |

**Project Repository:** [https\://github.com/jeanaroyo/HabalGo](https://github.com/jeanaroyo/HabalGo)

**Project Tracker:** [https\://docs.google.com/spreadsheets/d/15msFD5oWM6FzkEOyz3ayJP17TUayv2Qp/edit?gid=542211697\#gid=542211697](https://docs.google.com/spreadsheets/d/15msFD5oWM6FzkEOyz3ayJP17TUayv2Qp/edit?gid=542211697#gid=542211697)

# Project set up 

The project reviewed for this documentation is HabalGo, a ride-hailing and booking management system developed using PHP and PostgreSQL.

The database manages customer information, driver details, vehicles, bookings, locations, payments, and customer ratings.

The database contains the following tables:

1. customer  
2. driver  
3. vehicle  
4. driver\_vehicle  
5. location  
6. booking  
7. payment  
8. rating\_feedback

The project includes SQL scripts for database creation, sample data, and database role and privilege configuration.

# Access-control plan 

| Login Account | Group Role | Responsibility | Required Privileges |
| :---- | :---- | :---- | :---- |
|  |  |  |  |
| habalgo\_app\_user | app\_runtime\_grp | Application database access | SELECT, INSERT, UPDATE, DELETE |
| habalgo\_readonly\_user | app\_readonly\_grp | Viewing database records | SELECT only |

# responsibility, and required privileges.

**Application Runtime User**

The `habalgo_app_user` account is responsible for allowing the HabalGo application to communicate with the database. It needs permission to retrieve, add, modify, and delete records required by the application's functions.

Required privileges:

* CONNECT to the HabalGo database.  
* USAGE on the habalgo schema.  
* SELECT, INSERT, UPDATE, and DELETE on authorized tables.  
* USAGE and SELECT on sequences.

**Read-Only User**

The user account called habalgo\_readonly\_user is used for looking at and getting database records. This account is meant for people who want to check information. Not make any changes. 

Required privileges:

* CONNECT to the HabalGo database.  
* USAGE on the habalgo schema.  
* SELECT on authorized tables.

The read-only account must not be allowed to insert, update, or delete records.

# SQL scripts summary 

The project includes the SQL script `database/03_roles_and_privileges.sql`, which defines the database roles, login accounts, and their privileges.

The script performs the following operations:

1. Creates the `app_runtime_grp` group role.  
2. Creates the `app_readonly_grp` group role.  
3. Creates the `habalgo_app_user` login account.  
4. Creates the `habalgo_readonly_user` login account.  
5. Assigns each login account to its corresponding group role.  
6. Grants database connection and schema access.  
7. Grants CRUD permissions to the application runtime role.  
8. Grants SELECT permission to the read-only role.  
9. Configures default privileges for future tables and sequences.

The script uses placeholder passwords. Actual passwords should be configured securely and must not be committed to the repository.

# 

# Verification results 

The following table presents the expected results based on the privileges defined in the SQL script.

| Account | Operation | Expected Result |
| :---- | :---- | :---- |
| habalgo\_app\_user | SELECT records | Allowed |
| habalgo\_app\_user | INSERT records | Allowed |
| habalgo\_app\_user | UPDATE records | Allowed |
| habalgo\_app\_user | DELETE records | Allowed |
| habalgo\_readonly\_user | SELECT records | Allowed |
| habalgo\_readonly\_user | INSERT records | Denied |
| habalgo\_readonly\_user | UPDATE records | Denied |
| habalgo\_readonly\_user | DELETE records | Denied |

# The access-control configuration is designed to ensure that each account can only perform operations permitted by its assigned role.

# **Note:** These are expected results based on the SQL permissions. Actual execution and screenshots are required to confirm the results.

# 

# Issues and fixes 

The README and `.env.example` refer to the database name `grp00_habalgodb`, while `config.php` uses `habalgo` as its default database name.

There is also a difference in the database password environment variable. The example environment file uses `DB_PASSWORD`, while the PHP configuration reads `DB_PASS`.

**Recommended fixes:**

* Use one database name throughout all the project files.  
* Make sure the environment variable names are the same  
* Store database passwords, in environment settings of putting them in SQL files or the repository.  
* Check that the login accounts have the right permissions before linking the application.

# 

# Feedback to owners 

The HabalGo project already has a database role and privilege configuration script, which's a good practice for controlling access to the database.

The following recommendations can further improve the project's database security:

1. Make sure the database name matches the environment names to avoid confusion.  
2. Use the read- account, for anyone who only needs to view data not modify it.  
3. Don't give permissions than needed to regular application accounts.  
4. Check database permissions regularly to catch any issues before unauthorized access happens.

# AI usage declaration

Artificial Intelligence was used as an assistance tool in reviewing the project files, understanding the database structure and explaining PostgreSQL roles and privileges.

The generated information and SQL explanations should be. Verified by the group before submission. The group remains responsible for the accuracy of the documentation and the actual implementation of the database access-control configuration.

