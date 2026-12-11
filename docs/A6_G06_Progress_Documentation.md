# **Activity 6** 

# **Course:** COMP 018 – Database Administration **Group:** Group 6

# **Group Members:**

* # Villareal, Mae – Project Manager

* # Barte, Roxanne – UI/UX

* # Royo, Jeana – Back-end Developer

* # Remoquillo, Michelin – Front-end Developer

* # Balansay, Bohdana – Quality Assurance

* # Gumahin, Jewey Kristine – Quality Assurance

# **Cover and Links**

# **Project Repository:** [HabalGo – GitHub](https://github.com/jeanaroyo/HabalGo)

# **Project Tracker:** [Class Google Sheets Tracker](https://docs.google.com/spreadsheets/d/15msFD5oWM6FzkEOyz3ayJP17TUayv2Qp/edit?gid=542211697#gid=542211697)

# **Purpose of the Activity:**

# This activity focuses on preparing for possible database data loss through backup, restoration, and recovery. The group will create PostgreSQL database backups, rstore them into separate test databases, verify the restored data and database objects, and perform a controlled recovery simulation using disposable test records.

# The original databases must remain unchanged throughout the activity.

# **Projects Covered**

# The group is required to work with the other groups' Activity 3 projects that were set up during Activity 4\. The assigned projects and their database information will be identified using the class Google Sheets tracker.

# The following information must be recorded for every assigned project:

| Information | Details |
| ----- | ----- |
| Project group | To be identified from the tracker |
| Project name | To be collected from the tracker |
| Project repository | Repository link from the tracker |
| Database name | To be confirmed during setup |
| Backup account | Authorized account for backup operations |
| Restore account | Authorized account with appropriate restore privileges |
| Test database | Separate database created for restoration |

# Each project's backup and recovery process will be documented separately.

# **Important:** HabalGo is Group 6's own project. It is not included as an assigned target unless the intructor specifically instructs the group to use it.

# **Backup Plan**

# The group will use PostgreSQL's logical backup method through `pg_dump` with the custom archive format. This method is appropriate because it creates a database backup that can be inspected and restored using `pg_restore`.

# **A. Database and Objects to Be Backed Up**

# The backup will include the dataase structure and data, including:

* # Tables and their records.

* # Primary keys and foreign keys.

* # Constraints.

* # Indexes.

* # Views and other database objects included in the dump.

* # Functions and other supported database objects.

# Database roles and memberships must also be documented separately because PostgreSQL roles are cluster-wide and are not contained in an individual database dump.

# **B. Backup Method**

# The selected method is PostgreSQL `pg_dump` using the custom archive format (`-Fc`).

# This method allows the group to inspect the archive contents and restore the database using `pg_restore`.

# **C. Backup Storage and Access**

# Backup files will be stored in a protected local folder accessible only to authorized group members.

# The backup files must not be committed to GitHub or included in the public repository because they may contain actual database records.

# Only backup scripts, documentation, file names, file sizes, and checksums will be stored in the group's repository.

# **D. Backup Verification**

# The group will verify each backup by:

1. # Checking that the backup file was successfully created.

2. # Recording its file size and SHA-256 checksum.

3. # Inspecting the archive using `pg_restore --list`.

4. # Restoring it into a separate test database.

5. # Checking the restored tables, records, constraints, and representative queries.

# **E. Proposed Backup Schedule and Retention**

# For a possible real deployment, the group proposes the following schedule:

| Backup Type | Proposed Schedule |
| ----- | ----- |
| Full logical backup | Once every day |
| Additional backup | Before major database changes or updates |
| Retention | Keep daily backups for 7 days |
| Weekly backup | Keep for 4 weeks |
| Monthly backup | Keep for 3 months |

# Backup copies should be stored securely, with access limited to authorized database administrators. At least one protected copy should be kept separately from the main database server.

# **F. Recovery Objectives**

# The group proposes the following recovery objectives for a small application:

| Recovery Objective | Proposed Target | Explanation |
| ----- | ----- | ----- |
| RPO (Recovery Point Objective) | 24 hours | The maximum acceptable amount of data loss is one day's worth of changes. |
| RTO (Recovery Time Objective) | 4 hours | The target time to restore the database and make the service available again is four hours. |

# These are proposed classroom planning targets. Actual requirements may change depending on the application's importance, transaction volume, and business needs.

# **G. Recreating Roles and Privileges**

# After restoring a database, the group will review the Activity 4 access-control scripts and recreate the required roles, memberships, and privileges if necessary.

# The group will not assume that the database dump automatically contains all cluster-wide roles.

# Only the privileges required by each account will be granted. The application runtime account will not be used as the main backup or restore account.

# **Backup Creation and Inspection**

# The group will create a logical backup for every assigned project using PostgreSQL's `pg_dump` command.

# **A. Create the Backup**

# Command template:

```
pg_dump -U <username> -h localhost -p 5432 -Fc -d <database_name> -f <database_name>_activity6.dump
```

# The placeholders must be replaced with the actual database username and database name.

# **B. Inspect the Backup Archive**

# After creating the backu, the group will inspect its contents using:

```
pg_restore --list <database_name>_activity6.dump
```

# This command displays the objects included in the backup archive, such as tables, data, indexes, constraints, and other database objects.

# The archive listing helps confirm that the backup contains database objects, but it does not prove that the database can be successfully restored. A separate restoration test is still necessary.

# **C. Record Backup Information**

# The following information will be recorded for every project:

| Information | Recorded Details |
| ----- | ----- |
| Backup file name | To be recorded after creation |
| File size | To be recorded after creation |
| SHA-256 checksum | To be generated after creation |
| Date and time | Actual backup date and time |
| Command used | Actual command executed |
| Archive inspection | Successful, with issues, or failed |
| Errors encountered | Actual errors, if any |

# Example commands for recording file information:

```
ls -lh <database_name>_activity6.dump
sha256sum <database_name>_activity6.dump
```

# The actual command output and screenshots will serve as evidence of backup creation and inspection.

# **5\. Restoration and Verification**

# After creating and inspecting the backup, the group will restore it into a separate test database.

# The original database must not be overwritten or modified.

# **A. Create a Separate Test Database**

# Command template:

```
createdb -U <admin_username> -h localhost -p 5432 <restore_test_database>
```

# The test database must have a different name from the original database.

# **B. Restore the Backup**

# Command template:

```
pg_restore -U <admin_username> -h localhost -p 5432 -d <restore_test_database> <database_name>_activity6.dump
```

# The group will review any warnings or errors during restoration. If ownership or privilege settings do not match the test environment, an instructor-approved restoration approach will be used and documented.

# **C. Verify Restored Database Objects**

# The group will check whether the expected tables exist.

```
SELECT table_schema, table_name
FROM information_schema.tables
WHERE table_type = 'BASE TABLE'
AND table_schema NOT IN ('pg_catalog', 'information_schema')
ORDER BY table_schema, table_name;
```

# **D. Verify Sample Records**

# The group will select important tables and check whether their expected records are present.

# Example:

```
SELECT *
FROM <schema_name>.<table_name>
LIMIT 10;
```

# The actual table and schema names must be based on the assigned project.

# **E. Verify Constraints**

# The group will check whether primary keys and foreign keys are present.

```
SELECT
    tc.table_name,
    tc.constraint_name,
    tc.constraint_type
FROM information_schema.table_constraints AS tc
WHERE tc.constraint_schema NOT IN ('pg_catalog', 'information_schema')
ORDER BY tc.table_name;
```

# **F. Verify Representative Queries**

# The group will execute a SELECT query from the restored database to confirm that the expected records can be retrieved.

```
SELECT *
FROM <schema_name>.<table_name>;
```

# **G. Verify Application Access**

# If possible, the group will test whether the application can connect to the restored database using the appropriate application account.

# The group will alsodocument any missing objects, permission differences, or restoration problems.

# **Access Control**

# After restoration, the group will verify whether the Activity 4 roles, memberships, and privileges are properly configured.

# Since PostgreSQL roles are cluster-wide, the group will review the original Activity 4 role scripts and recreate the necessary roles in the test environment when required.

# The following checks will be performed:

1. # Confirm that the required database accounts exist.

2. # Confirm that the correct roles and memberships are assigned.

3. # Verify that the authorized application account can perform its permitted operations.

4. # Verify that an account without the required privileges is denied access to a restricted operation.

5. # Confirm that accounts do not have unnecessary administrative privileges.

# Example command for checking role information:

```
SELECT rolname, rolsuper, rolcanlogin
FROM pg_roles
ORDER BY rolname;
```

# Example command for checking database privileges:

```
SELECT grantee, privilege_type
FROM information_schema.role_table_grants
WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
ORDER BY grantee, privilege_type;
```

# The group will record the acual results of the permitted and denied operations.

# **Recovery Simulation**

# The group will perform a controlled recovery simulation using only disposable test data in a restored test database.

# The purpose is to demonstrate how a deleted record can be recovered without affecting the original database.

# **A. Prepare Test Data**

# The group will select a suitable table in the restored test database and create or identify a clearly marked disposable test record.

# The original state of the record will be recorded before the simulation.

# **B. Simulate Data Loss**

# The group will simulate an accidental deletion by deleting only the disposable test record.

# Example:

```
DELETE FROM <schema_name>.<table_name>
WHERE <primary_key_column> = <test_record_id>;
```

# The group will verify that the selected test record is no longer present.

# **C. Recover the Data**

# The recommended recovery method is to restore the original backup into a second, fresh recovery database.

# Example:

```
createdb -U <admin_username> -h localhost -p 5432 <recovery_database>
```

# 

```
pg_restore -U <admin_username> -h localhost -p 5432 -d <recovery_database> <database_name>_activity6.dump
```

# The group will then locate the disposable test record in the recovery database and compare it with the recorded original state.

# **D. Compare the Results**

# The group will document:

| Stage | Expected Observation |
| ----- | ----- |
| Before incident | Disposable test record exists. |
| After simulated deletion | Disposable test record is no longer present in the affected test database. |
| After recovery | The record is present in the fresh recovery database if it was included in the backup. |

# **E. Recovery Evaluation**

# The group will determine whether the record was successfully recovered and whether its values match the original recorded state.

# If the incident happened after the most recent backup, any changes made after that backup might not be included in the recovered database. This demonstrates why backup frequency and RPO are important.

# The original database and initial backup will remain unchanged throughout the simulation.

# **Evalution and Recommendations**

# The group will evaluate whether the selected backup and restoration method is appropriate for the assigned projects.

# **Evaluation:**

# The `pg_dump` custom archive format is suitable for this classroom activity because it supports archive inspection and restoration through `pg_restore`.

# However, a backup file alone does not guarantee successful recovery. A restoration test is necessary to confirm that the database structure, records, constraints, and access permissions can be recovered.

# The proposed daily backup schedule and 24-hour RPO may be sufficient for a small application with limited changes. However, applications that process frequent transactions may require more frequent backups to reduce possible data loss.

# **Recommendations:**

1. # Perform regular database backups.

2. # Keep backup files in protected storage.

3. # Maintain separate copies of important backups.

4. # Test restoration regularly instead of relying only on successful backup creation.

5. # Keep database roles and privilege scripts updated.

6. # Monitor backup file sizes and checksums.

7. # Document all backup and recovery activities.

8. # Review RPO and RTO according to the application's actual needs.

9. # Never perform recovery simulations on production databases or another group's only copy.

# **Limitations and Errors**

# The group may encounter limitations during backup, restoration, and recovery operations.

# Possible limitations include:

| Possible Issue | Explanation | Recommended Action |
| ----- | ----- | ----- |
| Permission denied | The selected account does not have sufficient privileges. | Use an authorized account with the appropriate backup or restore privileges. |
| Database connection failed | The database server may not be running or the connection settings may be incorrect. | Check the PostgreSQL service, host, port, and database name. |
| Backup creation failed | The account may lack access or the backup location may not be writable. | Check the account permissions and storage location. |
| Restore errors | The test environment may have different roles, ownership, or privileges. | Review the errors and use an instructor-approved restoration approach. |
| Missing roles | Database roles are not automatically included in an individual database dump. | Recreate the required roles using the Activity 4 scripts. |
| Missing records | The backup may not contain records added after it was created. | Check the backup date and explain the possible data loss. |

# Actual errrs and limitations will be recorded based on the group's experience.

# The group will not hide restoration errors or use options that suppress errors without understanding their effects.

# **Feedback to Owners**

# After completing the backup and recovery process for each assigned project, the group will provide feedback to the original project owners.

# The feedback will include:

1. # Whether the database backup was successfully created.

2. # Whether the archive contents were inspected.

3. # Whether the backup was successfully restored into a separate test database.

4. # Whether the restored tables, records, and constraints were verified.

5. # Whether the Activity 4 roles and privileges were recreated and tested.

6. # Whether the recovery simulation successfully recovered the disposable test data.

7. # Any errors, limitations, or permission problems encountered.

8. # Recommendations for improving the project's backup and recovery process.

# The feedback will be communicated to the project owners without modifying their repositories.

# **11\. AI Usage Declaration**

# Artificial Intelligence was used as an assistance tool in preparing the Activity 6 documentation, explaining PostgreSQL backup and restoration commands, understanding database recovery procedures, and organizing the backup planand verification steps.

# AI assistance was also used to explain the purpose of `pg_dump`, `pg_restore`, database role recreation, and the recovery objectives (RPO and RTO).

# All suggested commands must be reviewed and tested by the group in an authorized test environment before execution. Atual backup files, checksums, restoration results, screenshots, access-control tests, and recovery outcomes will be collected and verified by the group.

# The group remains responsible for understanding the commands, checking their effects, and ensuring that all reported results are supported by actual evidence.

# 