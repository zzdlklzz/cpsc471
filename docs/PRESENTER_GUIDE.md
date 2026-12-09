# EvacBridge presenter run sheet

Use the website live, with the database client ready beside it. The final demonstration is **not a slide presentation** (Project Specification, p. 2). The older progress-presentation instructions suggested ten minutes and optional slides; that was a different checkpoint. Rehearse this order and divide the three roles below so every teammate speaks and answers questions.

## Prepare the seeded starting state
This resets EvacBridge to the original Report 3 sample records. It deletes all current application data, including previous rehearsal changes; back up anything you need first. These are preparation instructions, not commands already run for you.

1. Log out of the website and stop Django before resetting. Start MySQL. Open a terminal at the repository root. The backend environment and frontend dependencies should already be installed as described in the [root README](../README.md).
2. In your local `backend/.env`, set `DB_NAME=EvacBridge`, the MySQL connection settings (`DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`), and `DEMO_PASSWORD` to a password the presenters know. The commands below use local MySQL as `root`; substitute your setup account if different, using the same server as Django.
3. Run these commands in order. Continue only if each succeeds. Load the schema and seeds once per reset:

```bash
mysql -u root -p < backend/sql/reset-database.sql
mysql -u root -p EvacBridge < backend/sql/schema-v2.sql
mysql -u root -p EvacBridge < backend/sql/seed-data.sql
mysql -u root -p EvacBridge < backend/sql/routines.sql
backend/.venv/bin/python backend/manage.py set_demo_passwords
backend/.venv/bin/python backend/manage.py check_schema
```

The first command deletes the old database. The next three restore tables, sample records and the procedures the app needs. `set_demo_passwords` replaces placeholder hashes for all **11 seeded accounts** (four staff and seven household accounts); use the password you put in `DEMO_PASSWORD`. It does not change the seed file.

4. Start Django and Vite in separate terminals, from the repository root:

```bash
backend/.venv/bin/python backend/manage.py runserver
```

```bash
npm --prefix frontend run dev
```

5. Open http://localhost:5173. The public landing page appears; select **Log in**, then use Staff Login with `maria.chen@evacbridge.example` and your prepared password. Confirm the starting shelter overview below, then log out. A seeded household login is `sophie.tremblay@household.example`, using the same prepared password. Log out again before starting the presentation.

| Seeded record | Starting state |
| --- | --- |
| Event 1: Foothills Wildfire 2026 | Active |
| Event 2: Spring River Flood 2026 | Closed |
| Shelter 1: Northside Recreation Centre | Open, staffed; 116 available, 4 occupied |
| Shelter 2: Hillcrest High School Gym | Open, staffed; 74 available, 3 reserved, 3 occupied |
| Shelter 3: Lakeview Community Hall | Open, staffed; 58 available, 2 reserved |
| Shelter 4: Old Arena | Closed, unstaffed; 100 available |
| Registration 3: Sophie and Lucas, household 3 | Two-person Reserved group at Lakeview; no previous arrival |

## How the live demonstration builds on the seeds

The seed data is the starting point, not the completed demonstration. The steps below intentionally create a household, two shelters and an event so you can show those creation features. They then follow that new household through its whole stay, leaving seeded groups available for browsing/filter examples. No extra demo records need to be prepared beforehand.

Use household email **presentation@household.example**, event name **Presentation Wildfire**, and shelters **Source Demo** / **Destination Demo** consistently below. Signup uses a password you choose during the demo. On a clean seed these names/email do not exist; reset before repeating the sequence. The new group has two members and the new shelters have capacities 10/4, so the capacity examples below do not refer to the larger seeded shelters.

The SQL section looks up the new records by these names instead of asking you to guess their generated IDs. Seeded records keep their existing IDs. All role changes use **Log out**: tabs in the same browser share the session.

Have [the final report](FINAL_REPORT.md), original EER, Report 2 RM, final HIPO and [routines.sql](../backend/sql/routines.sql) open.

## Chronological demonstration

| Step / speaker | Actions and what to show | Original intention demonstrated |
| --- | --- | --- |
| 1. Introduction / all | Start on the landing page and briefly open **About**. Explain: “EvacBridge connects evacuation instructions to capacity-aware shelter reservations and records the group's stay.” Name household account holders and staff, and React/TypeScript, Django and MySQL. | Proposal §§1.2–1.3, 3.1 and 4.3: connected household and staff workflow. |
| 2. Design / presenter 1 | Show EER then RM/HIPO. Point to ACCOUNT_HOLDER specialization, REGISTRATION_MEMBER and MANAGES bridges, UNIQUE household/event, and PLACEMENT's composite key. Explain stored available_spaces as the documented change from the derived EER value/omitted RM column. | Reports 1–2 assumptions 1–7 and 9–11: identity, participation, whole-group accommodation and weak placement history. |
| 3. Household / presenter 1 | Sign up using **presentation@household.example**, your chosen demo password and a Fort McMurray, Alberta address with T9H 1A1. In My Household add a second member; edit its phone. Add/remove an unused temporary member. Show Enable login (optionally prepare a second account before the session). Explain automatic zone assignment and household-only access. | Proposal §3.3 household profiles; HIPO 1.1, 1.2, 2.1.1–2.1.2. The permanent roster is separate from event participation. |
| 4. Staff preparation / presenter 3 | Log out; Staff Login. In Shelters create Source Demo and Destination Demo, assign the existing staff member, set Open and capacities 10/4. Show edit/assignment controls and separate Reserved/occupied/available counts. | HIPO 1.3, 3.3.1–3.3.2; Report 2 assumption 6: only open, staffed shelters accept groups. |
| 5. Event and notice / presenter 3 | Create an Active wildfire event named **Presentation Wildfire**, publish a notice targeting Zone A and another zone. Show Edit event/notice for corrections. | HIPO 3.1.1, 3.2.1; Report 2 assumption 7: one notice can target several zones. |
| 6. Notice to reservation / presenter 2 | Log out; Household Login. Notices for my zone shows the notice. Briefly switch to All notices and its event/zone filters, open the notice, Register for Shelter. Select the two members, Find shelters, choose Source Demo, Confirm Reservation. | HIPO 2.2.1–2.2.2, 2.3.1–2.3.3; proposal §3.3: notice does not automatically book; selected people determine capacity. |
| 7. Reads and duplicates / presenter 2 | My Shelter → View details shows Reserved. Revisit the notice's registration flow and attempt the same active booking: show the existing-registration feedback, then return to My Shelter. Run all three CALLs below, showing the empty occupants result before arrival. | One registration per household/event, explicit changes rather than silent replacement; real stored procedures from proposal §3.3. |
| 8. Pre-arrival changes / presenter 2 | Update Participants: temporarily choose one member and save, then restore both. Cancel Reservation and confirm. Return through the notice, choose both and Source Demo, explicitly confirm reactivation. Show the same registration with Cancelled history and a new Reserved placement. | HIPO 2.3.4–2.3.5: capacity follows participants; cancellation preserves history. Explicit reactivation is the later agreed lifecycle refinement. |
| 9. Staff lookup and arrival / presenter 3 | Staff Login → Accommodation. Filter by the named event, Active registration and Reserved current placement; choose a sorting order. Open the group and show contact, two participants and history. Check in. Shelter Reserved changes to occupied, while available remains 8 for a fresh Source Demo. | HIPO 3.4.1–3.4.2: arrival is distinct from reservation; capacity is not deducted twice. |
| 10. Procedure structure/results / presenter 3 | Show all three SHOW CREATE PROCEDURE definitions and their CALL results using the lookups below. Source occupants now returns exactly two people; before arrival it returned none. Show the website's shelter Occupants view matches. | Proposal §3.3 and final-demo assessment: present structure **and results** of operational stored procedures. |
| 11. Failed capacity check / presenter 3 | In another staff tab edit empty Destination Demo capacity to 1. Refresh transfer candidates: it is excluded. Restore 4. Optionally select it first, reduce it in the second tab and confirm transfer to show the stale-capacity error preserves the original stay; restore and refresh candidates. | Proposal §2.3/§3.3: no oversubscription; basic all-or-nothing write behavior. |
| 12. Transfer / presenter 3 | Transfer group → Destination Demo → Confirm transfer. Source becomes Transferred; destination is Reserved with no arrival. Source frees two spaces, destination reserves two. Refresh household details after switching roles to show matching history; switch back to staff. | HIPO 3.4.4 and 2.3.5; Report 2 assumption 5: preserve weak-entity history and only one current placement. |
| 13. Destination arrival and departure / presenter 3 | Check in separately at Destination Demo, then Check out and confirm. Source/destination are fully available again for this fresh demo. Show no current placement and retained timestamps/history. | HIPO 3.4.2–3.4.3: actual occupants versus reservations; departure releases capacity without deleting history. |
| 14. Closure and finish / all | Edit the event to Closed (optionally add its end date); show new household booking is unavailable. Show a narrow browser layout, refresh/session restoration, and Log out. Point to the simple user guide and final report; invite questions. | HIPO 3.1.2; proposal deliverables 2–4: usable mobile-friendly interface, documentation and completed demonstration. |

The fresh two-person sequence is Source available **10 → 8 → 9 → 8 → 10 → 8 → 8 → 10**, covering reservation, participant changes, cancellation, reactivation, arrival and transfer. Destination is **4 → 2 → 2 → 4** for transfer, arrival and departure. If other groups exist, narrate changes of two rather than these absolute totals.

## SQL to keep ready

The three procedures are used by the application, not only by this demonstration:

- `eb_eligible_shelters`: open, staffed shelters with enough live capacity for the group; an optional shelter ID excludes the transfer source.
- `eb_registrations`: registration, household, event and contact information; optional IDs filter the results. Household requests are restricted to the signed-in household.
- `eb_current_occupants`: one row per participant in a current Arrived placement; Reserved groups are excluded.

After step 6, run the following in MySQL Workbench. The lookups select the records created during this presentation. Each variable should have one non-NULL ID; if not, check that you completed the steps using the exact names above.

```sql
USE EvacBridge;
SET @household_id = (
    SELECT hm.household_id
    FROM ACCOUNT_HOLDER ah
    JOIN HOUSEHOLD_MEMBER hm ON hm.member_id = ah.member_id
    WHERE ah.login_email = 'presentation@household.example'
);
SET @event_id = (
    SELECT event_id FROM EMERGENCY_EVENT WHERE name = 'Presentation Wildfire'
);
SET @source_shelter_id = (
    SELECT shelter_id FROM SHELTER WHERE name = 'Source Demo'
);
SET @registration_id = (
    SELECT registration_id FROM REGISTRATION
    WHERE household_id = @household_id AND event_id = @event_id
);
SELECT @household_id, @event_id, @source_shelter_id, @registration_id;
SHOW CREATE PROCEDURE eb_eligible_shelters;
SHOW CREATE PROCEDURE eb_registrations;
SHOW CREATE PROCEDURE eb_current_occupants;
CALL eb_eligible_shelters(2, NULL);
CALL eb_registrations(@household_id, @event_id, @registration_id);
CALL eb_current_occupants(@source_shelter_id, @event_id);
```

Run occupants before arrival (empty), after arrival (two rows), and after transfer (empty at source). Run eligible shelters again after departure. These calls read existing records; they are not setup/reset commands.

## Source references

- [Submitted proposal](../project-files/CPSC471%20Project%20Proposal.pdf), §§3.2–3.3 and 4.3.
- [Report 1](../project-files/EERD/CPSC471%20Project%20Progress%20Report%201%20-%20EERD.pdf) and [final EER](../project-files/EERD/cpsc471final.drawio.pdf).
- [Report 2](../project-files/Relational%20Model/CPSC471%20Project%20Progress%20Report%202%20-%20RM.pdf), assumptions 1–7, 9–11; [RM source](../project-files/Relational%20Model/Final_RM.drawio.xml).
- [Report 3](../project-files/hipo/EvacBridge_Progress_Report_3.docx), end-user functions and IPO tables; [HIPO](../project-files/hipo/EvacBridge_HIPO_Final.jpg).
- [Project specification](../project-files/Project%20Specification%20CPSC%20471-.pdf), pp. 2–3; [historical progress-presentation instructions](../project-files/CSPC%20471%20W26%20Project%20Progress%20Presentation%20Script-2.pdf).
