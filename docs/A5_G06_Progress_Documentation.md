# **Activity 5** 

# **Cover and Links** **Project:** Assigned projects from other groups **Group Members:**

* # Villareal, Mae – Project Manager

* # Barte, Roxanne – UI/UX

* # Royo, Jeana – Back-end

* # Remoquillo, Michelin – Front-end

* # Balansay, Bohdana – Quality Assurance

* # Gumahin, Jewey Kristine – Quality Assurance

# **Group Repository:** [https\://github.com/jeanaroyo/HabalGo](https://github.com/jeanaroyo/HabalGo)

# **Project Tracker:** [https\://docs.google.com/spreadsheets/d/15msFD5oWM6FzkEOyz3ayJP17TUayv2Qp/edit?gid=542211697\#gid=542211697](https://docs.google.com/spreadsheets/d/15msFD5oWM6FzkEOyz3ayJP17TUayv2Qp/edit?gid=542211697#gid=542211697)

# **Projects Monitored**

| Information | Details |
| :---- | :---- |
| Project name | To be identified from the class tracker |
| Project repository | Repository link of the assigned group |
| Database name | Actual database name |
| PostgreSQL version | Installed PostgreSQL version |
| Account used | Authorized Activity 4 login account |
| Application role | Runtime, read-only, or assigned role |

# 

# **Health and Activity Evidence**

# 

# **A. PostgreSQL Version**

```
SELECT version();
```

# This command identifies the installed PostgreSQL version.

# **B. Current Database**

```
SELECT current_database();
```

# This confirms the database being inspected.

# **C. Database Size**

```
SELECT pg_size_pretty(
    pg_database_size(current_database())
);
```

# This displays the database size in a readable format.

# **D. Database Connections**

```
SELECT datname, numbackends
FROM pg_stat_database
WHERE datname = current_database();
```

# This checks the number of current connections to the datbase.

# **E. Current Database Activity**

```
SELECT pid, usename, state,
       wait_event_type, wait_event,
       query_start, query
FROM pg_stat_activity
WHERE datname = current_database()
ORDER BY query_start NULLS LAST;
```

# This displays available information about database sessions, users, session states, and queries.

# **Interpretation:**

# The esults will help the group determine whether the database is accessible, identify active and idle sessions, and observe posible unusual database activity. Screenshots or command outputs will be collected as evidence.

# **Log Findings**

# The group will inspect the available PostgreSQL logs to identify errors, warnings, and other activities that may affect database reliability.

# The following conditions will be checked:

* # Failed database login or connection attempts.

* # SQL errors and application-generated database errors.

* # Long-running quries or blocked database activity.

* # Repeated warnings or errors.

* # Permission-denied errors related to the access-control configuration from Activity 4\.

# The findings will be documented using the following format:

| Possible Finding | Possible Explanation | Possible Impact | Recommended Action |
| ----- | ----- | ----- | ----- |
| Failed database connection | Incorrect credentials or database configuration | Application cannot connect to the database | Check the connection settings and login account |
| Permission denied | Missingor insufficient privileges | Some database operations may fail | Review the assigned roles and permissions |
| Long-running query | Query processes many records or may lack an appropriate index | Slower application response | Examine the query execution plan |
| Repeated SQL errors | Possible application or database configuration issue | May affect system reliability | Review the errors and correct their cause |

# Actual log findings will only be reported after the logs have been inspected. If no relevant issues are found, the group will document what was checked and any limitations in accessing the logs.

# **Maintenance Prformed**

# The group will perform appropriate routine maintenance operations to help maintain database reliability and update query-planner statistics.

# **A. Analyze Database Statistics**

```
ANALYZE;
```

# The ANALYZE command collects statistics about database tables. PostgreSQL uses these statistics to choose appropriate execution plans for queries.

# **B. Analyze a Specific Table**

```
ANALYZE public.example_table;
```

# This command updates statistics for a selected table. The table name must be replaced with an actual table from the assigned project's database.

# **C. Vacuum a Specific Table**

```
VACUUM (VERBOSE, ANALYZE) public.example_table;
```

# The VACUUM command processes dead tuples so that their occupied space can be reused. The ANALYZE option also refreshes table statistics.

# **Purpose of Maintenance:**

* # Keep database statistics updated.

* # Help PostgreSQL select efficient query execution plans.

* # Process dead tuples.

* # Maintain database performance and reliability.

# The group will record the commands executed, their outputs, and any errors encountered. VACUUM will be executed as a standalone command and not inside a transaction block. VACUUM FULL will not be used unless approved by the instructor.

# **Query Performance**

# The group will select one meaningful SELECT query from each assigned project and examine its execution plan using PostgreSQL's EXPLAIN command.

# **Example SQL Command:**

```
EXPLAIN
SELECT *
FROM public.example_table;
```

# This command displays the execution plan PostgreSQL intends to use when retrieving records from the selected table.

# The following information will be examined:

1. # **Scan Type:** Determine whether PostgreSQL uses a Sequential Scan or Index Scan.

2. # **Estimated Rows:** Check the estimated number of records returned.

3. # **Query Cost:** Review the estimated cost of executing the query.

4. # **Index Usage:** Determine whether an existing index is being used.

5. # **Possible Improvements:** Identify whether filtering, selecting fewer columns, or using an appropriate index could improve performance.

# For a safe SELECT query in the test environment, the group may also use:

```
EXPLAIN (ANALYZE, BUFFERS)
SELECT *
FROM public.example_table;
```

# This provides actual execution inforation, including execution time and buffer activity.

# **Performance Recommendation:**

# If a query frequently searches records using a particular column, an appropriate index may improve retrieval performance. However, the group will examine the actual execution plan before recommending any changes because indexes also require storage and may afect data modification operations.

# **Recommendations**

# The following recommendations will be considered based on the database monitoring and maintenance results.

# **Immedite Actions**

1. # Resolve database connection errors that prevent authorized applications from accessing their databases.

2. # Review missing or incorrect privileges that affect required application operations.

3. # Investigate repeated SQL errors and other serious issues found in the available logs.

# **Follow-up Actions**

1. # Perform ANALYZE and VACUM when appropriate.

2. # Monitor database connections and long-running queries.

3. # Review query execution plans to identify possible performance improvements.

4. # Check whether existing indexes support frequently executed queries.

5. # Continue reviewing database roles and permissions established during Activity 4\.

# **No Action Required**

# If the database is accessible, no significant issues are observed, maintenance completes successfully, and query performance is reasonable, continued monitoring may be sufficient.

# Recommendations will be prioritized based on the actual fndings for each assigned project.

# **Limitations and Permissions**

# The group will use authorized database accounts established during Activity 4\. Each account must be used according to its assigned responsibilities and privileges.

# Some monitoring information may be restricted depending on the connected account. For example, certain database session details and PostgreSQL server logs may require additional administrative permisions.

# The application runtime account is intended for application operations, while the read-only account is intended for retrieving and viewing records. These accounts should not automatically receive additional privileges just to perform maintenance.

# If an account cannot perform a required maintenance operation or access certain logs, the group will document the limitation and recommend an appropriate maintenance role. The group will not bypass the access restrictions or use a superuser account unnecessarily.

# **Feedback to Owners**

# After monitoring each assigned project, the group will provide feedback to its original project owners.

# The feedback will include:

1. # Observations about database health and activity.

2. # Errors or warnings identified in available logs.

3. # Maintenance operations performed and their results.

4. # Query performance observations.

5. # Recommended database improvements.

6. # Permission or configuration issues encountered.

# The group will communicate its findings and recommendations tothe project owners without directly modifying their repositories.

# **AI Usage Declaration**

# Artificial Intelligence was used as an assistance tool in preparing the Activity 5 documentation, explaining PostgreSQL monitoring commands, understanding routine maintenance operations, and identifying possible query performance concerns.

# The suggested SQL commands and explanations will be reviewed and validated by the group before implementation. Actual monitoring results, log findings, maintenance outcomes, execution plans, and screenshots must be collected from the authorized database environments.

# The group remains responsible for verifying the information, interpreting the results, and ensuring that all submitted findings are upported by actual evidence.

# 