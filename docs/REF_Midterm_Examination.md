**COMP 018 – MIDTERM ASSESSMENT**

# **Integrated Database** **Administration Challenge**

*Review, Design, Investigate, Troubleshoot, and Defend*

| Course | COMP 018 – Database Administration | Assessment Type | Group-based integrated practical challenge |
| :---- | :---- | :---- | :---- |
| **Database Platform** | PostgreSQL | **Total Score** | 100 points |
| **Project Basis** | The class’s projects from Activities 3 to 6, found in the tracker | **Format** | Flaw review, incident design, investigation, PDF report, and technical defense |

# **Assessment Overview**

This midterm assessment evaluates how well each group can apply database administration principles to realistic incidents. Instead of repeating the previous activities, the class uses its own work: each group reviews another group’s submission, designs incidents from the flaws it finds, and then investigates the incidents that another group designed for its own project.

Every group therefore plays two roles. As the designer group, it reviews one other project, records that project’s flaws, and designs five incident scenarios. As the owner group, it investigates and troubleshoots the five incidents designed for its own project. The pairing is one designer group per project: every project receives exactly one set of incidents, every group designs exactly one set, and no group reviews its own project.

The midterm builds on the system proposal from Activity 2, the repositories, testing logs, and user roles documentation from Activity 3, the access-control plans from Activity 4, the monitoring and maintenance records from Activity 5, and the backup and recovery procedures from Activity 6\. All results are recorded in the class Google Sheets tracker, kept in the group’s own repository, and summarized in a PDF report.

# **I. Learning Outcomes**

1. Explain the responsibilities of a database administrator and distinguish them from application-development responsibilities.  
2. Evaluate another group’s submission and identify evidence-based flaws in its setup, schema, access control, maintenance, and recoverability.  
3. Design safe, realistic, and solvable incident scenarios from verified flaws.  
4. Use database activity, logs, query plans, roles and privileges, and backups to investigate an incident.  
5. Plan a troubleshooting approach, apply a proportionate corrective action, and verify that it worked.  
6. Communicate findings, decisions, limitations, and preventive recommendations professionally.  
7. Keep the work in the group’s own repository, record it in the class Google Sheets tracker, and submit a PDF report.

# **II. How the Midterm Works**

The pairing is published by the instructor in the Midterm Assignments tab of the tracker. For example, with N groups, group 1 reviews the project of group 2, group 2 reviews group 3, and so on, and group N reviews the project of group 1\.

| Phase | Role | What happens | Output |
| :---- | :---- | :---- | :---- |
| **1\. Flaw review** | Designer | Review the assigned project and record its flaws (Part A). | Flaw Register entries |
| **2\. Incident design** | Designer | Design five incident scenarios from the flaws and submit the private pack to the instructor (Part B). | Incident design sheets, fault and reset scripts, answer key |
| **3\. Approval and release** | Instructor | Check safety, solvability, coverage, and balance; then release the briefs and fault scripts to the owner group. | Incident Register entries |
| **4\. Investigation** | Owner | Investigate and troubleshoot the five incidents on a disposable copy (Parts C and D). | Evidence log, plans, fixes, verification |
| **5\. Review and defense** | Both | Designer reviews the owner’s results, then both roles are defended (Parts E and F). | Designer review, defense |
| **6\. Wrap-up** | Both | Publish answer keys and scripts after the defense and finish the PDF report (Part G). | PDF report, tracker rows |

# **III. Required Tasks and Deliverables**

## **Part A – Flaw Review (Designer Group)**

Review the project assigned to your group and record its flaws in the Flaw Register tab of the tracker. Use what you already know about the project: its Activity 3 testing results and feedback, README and database documentation, user roles documentation, and any observations from your Activity 4 to 6 work on it.

* Record each flaw with an ID, the affected area and activity, a description, evidence (command output, screenshot, or log), a severity, and a recommended fix.  
* Cover the areas where flaws are likely: setup and documentation gaps, schema or constraint differences from the approved design, excessive privileges or roles that do not match the user roles documentation, missing indexes or stale statistics, and backup or recovery weaknesses.  
* Flaws must be real and reproducible. Reproduce them on your own local copy and do not invent problems. If fewer than five real flaws exist, record realistic weaknesses and label them as risks.  
* Send the flaws to the owning group as feedback. Do not modify the owner’s repository or its original database.

## **Part B – Incident Scenario Design (Designer Group)**

Design exactly five incident scenarios for the assigned project, each based on a flaw or risk from the Flaw Register.

* Each scenario links to a flaw ID so that it is traceable to real evidence.  
* The five scenarios must include at least one privilege problem (Activity 4), one missing or incorrect object or configuration or connection problem (Activities 3 to 5), one performance or maintenance problem (Activity 5), and one backup or recovery problem (Activity 6). The fifth scenario is a free choice.  
* Each scenario is safe: it runs only on a disposable copy of the project’s database, never on the owner’s original, and can be undone with a reset script.  
* Each scenario can be solved from the available evidence and the project’s baseline documentation.  
* Difficulty is balanced: two easy, two medium, and one hard scenario, with an estimated time for each.  
* Test every fault script and reset script on your own disposable copy before submitting.

Use one design sheet per scenario. The public rows are shared in the tracker after approval. The private rows go only to the instructor and stay hidden from the owner group until the defense is complete.

| Design sheet element | Contents |
| :---- | :---- |
| **Incident ID and flaw ID** | For example G03-INC1, linked to the flaw it is based on. (Public) |
| **Variant and activity area** | Privileges, objects or configuration, performance, maintenance, backup and recovery, or connection issues, and the related activity. (Public) |
| **Incident brief** | Symptoms only, as users or staff would report them. Do not reveal the cause. (Public) |
| **Evidence available** | Logs, outputs, or database state the investigators can inspect. (Public) |
| **Difficulty and time** | Easy, medium, or hard, with an estimated investigation time. (Public) |
| **Fault and reset scripts** | Scripts that create and undo the incident on the disposable copy. (Private) |
| **Expected root cause** | The cause the designers intend, with the evidence that shows it. (Private) |
| **Expected corrective action** | The safest fix and why it is preferred. (Private) |
| **Expected verification** | Tests that prove the fix, including tests that should still fail. (Private) |

## **Part C – Incident Investigation (Owner Group)**

Investigate each of the five incidents released for your project. Follow and document a disciplined troubleshooting process for every incident.

Do not immediately restart services, grant broad privileges, delete objects, or restore over the original database. Apply fault scripts only to a disposable copy, such as a restore-test database like the one from Activity 6\.

1. Observe: Record the symptoms and the exact incident brief.  
2. Verify: Inspect database status, objects, roles and grants, available logs, relevant queries, or backup artifacts as appropriate.  
3. Hypothesize: List the likely causes and connect each one to evidence.  
4. Test: Run safe, targeted checks that help distinguish between the causes.  
5. Act: Apply the smallest justified corrective action on the disposable copy.  
6. Verify again: Repeat the relevant checks and confirm that the result was achieved without creating a new problem.  
7. Document: Record commands, evidence, changes, outcomes, and remaining limitations.  
8. Prevent: Recommend monitoring, access-control, maintenance, documentation, or backup improvements.

* Use your own documentation from Activities 3 to 6 as the baseline, and list every deviation between the baseline and the current state.  
* Use the account from your Activity 4 plan that fits each task, and do not switch to a superuser merely to make a fix work.  
* Separate confirmed facts from assumptions, and identify the responsible area (DBA, application developer, system administrator, or network support) where appropriate.

## **Part D – Troubleshooting Plan and Corrective Action (Owner Group)**

* Before acting on each incident, write a short troubleshooting plan: the ordered checks, the hypotheses, the evidence expected, the risks, and the rollback or recovery option.  
* State the best-supported root cause for each incident and show how the evidence supports it. Identify at least one alternative explanation and how it was ruled out.  
* Implement the smallest justified corrective action on the disposable copy and record the commands or steps used.  
* Verify each fix, including that data integrity, application behavior, and the documented user roles and Activity 4 privileges remain appropriate.  
* Provide at least one preventive recommendation per incident and at least three practical recommendations overall.  
* Identify any incident that remains unresolved or needs escalation, and explain why the evidence did not justify a riskier change.

## **Part E – Designer Review (Designer Group)**

After the owner group has submitted its results, compare them with your answer key and post a short designer review.

* State for each incident whether it was solved as intended, solved by a different valid cause, or not solved.  
* Note any scenario that was unclear, too easy, too hard, or not solvable from the evidence, and what you would change.  
* Record any additional flaws noticed, and send them to the owners as feedback.  
* After the defense, publish the answer key and scripts in your own repository. The instructor makes the final judgment on the owner group’s results.

## **Part F – Technical Defense**

Each group presents and defends its work in both roles. As the designer group, explain why the flaws were real and why the five scenarios were chosen. As the owner group, explain the investigation, the troubleshooting plans, and the fixes. The instructor may ask any member to explain a command, interpret a query plan or log entry, justify a privilege, describe a recovery step, or explain how a fix was verified. Reading a prepared report is not sufficient.

## **Part G – Repository, Tracker, and Progress Documentation**

As in Activities 3 to 6, there is no centralized repository. Each group keeps its midterm work in its own project repository and records its status in the class Google Sheets tracker. The group then submits a PDF report that documents all of its progress.

### **Step 1 – Keep your work in your own repository**

1. Create a midterm/ folder in your group’s own repository with two subfolders: one for your designer work and one for your owner investigation. The designer folder holds only the public design sheets until the defense is complete.  
2. Use meaningful commits that show how the work progressed. Every member should contribute.  
3. Do not commit passwords, secrets, backup files that contain data, or the private answer key before the defense.  
4. Do not change another group’s repository or its original database. Send findings as feedback instead.

### **Step 2 – Update the Google Sheets tracker**

Add two tabs to the tracker, Flaw Register and Incident Register, and use the instructor’s Midterm Assignments tab to find your pairing. Edit only your own group’s rows.

| Flaw Register column | What to enter |
| :---- | :---- |
| **Flaw ID and project** | For example G03-F1, with the owning group number and project name. |
| **Reported by** | The designer group number. |
| **Area and activity** | The area (setup, schema, privileges, maintenance, backup) and the related activity. |
| **Description and evidence** | What the flaw is and a link to the evidence in the designer group’s repository. |
| **Severity** | Low, Medium, or High, or Risk if it is a weakness and not a confirmed flaw. |
| **Owner status** | Open, Acknowledged, or Fixed, updated by the owning group. |

| Incident Register column | What to enter |
| :---- | :---- |
| **Incident ID and flaw ID** | For example G03-INC1, with the linked flaw ID. |
| **Project and designer group** | The owning group’s project and the designer group. |
| **Variant and activity area** | The variant and related activity. |
| **Incident brief and difficulty** | The symptoms-only brief and the difficulty rating. |
| **Status** | Designed, Approved, Released, Investigated, or Reviewed. |
| **Owner’s root cause and result** | Entered by the owner group: the root cause found and Resolved, Partly resolved, or Escalated. |
| **Report link** | Link to the owner group’s PDF report. |

### **Step 3 – Submit the PDF report**

Submit one PDF report with the sections below, together with the link to your repository. It may continue the PDF progress document from Activities 3 to 6 or be a separate file.

| Section | Contents |
| :---- | :---- |
| **Executive summary and links** | A short summary of both roles and the outcome, with repository and tracker links. |
| **Flaw review** | The flaws recorded for the assigned project, with evidence. |
| **Incident designs** | The public parts of the five design sheets and the reasons for the choices. |
| **Investigation per incident** | Symptoms, evidence log, baseline comparison, hypotheses, and root cause for each of the five incidents. |
| **Troubleshooting plans and fixes** | The plan, the corrective action, the account used, and the rollback option for each incident. |
| **Verification** | Tests that succeeded and tests expected to fail, including roles and privileges. |
| **Prevention and escalation** | Prioritized recommendations and any unresolved issue. |
| **Designer review** | The comparison with the answer key and what the group would improve in its scenarios. |
| **Feedback to owners** | Findings sent to the project owners. |
| **Contribution record** | Each member’s responsibilities in both roles. |
| **AI usage declaration** | What was generated or suggested and how it was validated. |

The PDF must not contain real passwords or other secrets. Check screenshots and logs to confirm that no credentials are visible.

# **IV. Required Submission**

* **Flaw Register entries —** Evidence-based flaws for the assigned project, entered in the tracker.  
* **Incident design sheets —** Five sheets per designer group. The public rows go in the tracker after approval, and the private rows go only to the instructor.  
* **Fault and reset scripts and answer key —** Submitted privately to the instructor and published in the group’s repository after the defense.  
* **Incident investigation report (PDF) —** The evidence log, root-cause analysis, troubleshooting plans, corrective actions, verification, and prevention for the five incidents, submitted with the link to the group’s own repository.  
* **Scripts and procedure notes —** The commands or procedures used during the investigation, stored in the midterm/ folder of the group’s repository.  
* **Designer review —** The comparison of the owner group’s results with the answer key.  
* **Contribution record —** Each member’s responsibilities in both roles.  
* **Tracker entries —** The group’s Flaw Register and Incident Register rows, kept up to date.  
* **AI usage declaration —** What was generated or suggested and how the group validated it.

Do not submit real passwords, access tokens, or other secrets. Do not alter or destroy any original project repository or database, and do not modify another group’s repository. Keep all risky tests on the disposable copy designated for the assessment.

# **V. Assessment Rubric**

| Criteria | What is assessed | Points |
| :---- | :---- | :---: |
| **Flaw identification (designer)** | Real, reproducible, evidence-based flaws recorded clearly in the Flaw Register. | 10 |
| **Incident scenario design (designer)** | Scenarios that are traceable to flaws, safe, solvable, balanced, and covered by a correct answer key. | 15 |
| **Evidence collection and baseline comparison (owner)** | Relevant checks, accurate observations, and use of the baseline from Activities 3 to 6\. | 10 |
| **Root-cause reasoning (owner)** | Evidence-based explanations, hypotheses, and consideration of alternatives for the five incidents. | 15 |
| **Troubleshooting plan, corrective action, and verification (owner)** | A sound plan before acting, a safe and proportionate fix, and clear tests including roles and privileges. | 20 |
| **Prevention and DBA judgment** | Practical, prioritized recommendations and risk awareness. | 5 |
| **Report, repository, and tracker** | PDF report quality, the group’s own repository history, and up-to-date tracker rows. | 10 |
| **Technical defense and individual understanding** | Ability of each member to explain the group’s work in both roles. | 10 |
| **AI transparency and validation** | Disclosure of AI use and independent validation of suggestions. | 5 |
| **TOTAL** |  | **100** |

Owner groups are not penalized when a scenario turns out to be unclear or unsolvable because of a design problem. The designer group is assessed on that. Credit depends on evidence and repository history, not on how quickly an issue was fixed.

# **VI. Instructor Preparation Notes**

* Publish the pairing in a Midterm Assignments tab: one designer group per project, no group assigned its own project, and every group in both roles.  
* Set up the Flaw Register and Incident Register tabs, and protect them so that each group edits only its own rows. Collect fault scripts and answer keys privately and keep them hidden from owner groups until the defense is complete.  
* Set deadlines for the flaw register, the design pack, instructor approval, the investigation, the designer review, and the defense.  
* Review each design pack for safety, solvability, coverage of the required areas, and balanced difficulty. Run a sample of fault scripts on a disposable copy. Reject or revise scenarios that destroy original data, require misuse of a superuser, or cannot be solved from the evidence.  
* Confirm that every group has completed its Activity 3 to 6 tracker rows so that each project has a usable baseline. If a project cannot run, let the owners fix it before the incidents are released.  
* Define the permitted tools, time limits, submission method, and defense duration in advance.  
* During the defense, ask at least one question of each member in each role to check individual understanding.

# **VII. Student Submission Checklist**

**☐**  We reviewed the assigned project and recorded evidence-based flaws in the Flaw Register.

**☐**  We designed five scenarios tied to flaws and covering the required areas.

**☐**  Our fault and reset scripts work on a disposable copy, and our answer key went privately to the instructor.

**☐**  We investigated all five incidents designed for our project and followed the workflow.

**☐**  We wrote a troubleshooting plan before acting and verified each fix.

**☐**  We worked only on disposable copies and preserved every original database and repository.

**☐**  Our scripts and evidence are in our own repository, and our tracker rows are updated.

**☐**  Our PDF report is complete and contains no secrets.

**☐**  We posted our designer review after the owner group finished.

**☐**  Every group member can explain both roles.

**☐**  We declared AI usage and validated any AI-generated suggestions.

# **Important Assessment Principle**

The goal is not to fix an issue as quickly as possible at any cost. A strong DBA response is evidence-based, proportionate, secure, recoverable, verified, and documented. A strong incident designer finds real flaws and builds fair, safe scenarios. Groups receive credit for sound reasoning and safe escalation when the evidence does not justify a risky change.