# EvacBridge presenter run sheet

Use the website live, with the database client ready beside it. The final demonstration is **not a slide presentation** (Project Specification, p. 2). The older progress-presentation instructions suggested ten minutes and optional slides; that was a different checkpoint. Each presenter demonstrates on their own laptop and local database. Follow the independent sections below so every teammate operates the website, explains their work and answers questions. No live data is shared between laptops.

## Prepare the seeded starting state
This resets EvacBridge to the original Report 3 sample records. It deletes all current application data, including previous rehearsal changes; back up anything you need first. Every presenter performs this preparation on their own laptop before rehearsal and again before the assessed demonstration. These are preparation instructions, not commands already run for you. Do not reset during the demonstration.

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

## Three laptops: independent examples, one explanation

All three laptops run the same code, schema, seeds and routines, but their data changes independently. Identical IDs in the original seeds identify local copies, not shared records. Do not copy databases, reconnect to another laptop or wait for another presenter to create anything during the session.

At the opening say: “We are demonstrating on three independent local installations. Each section uses its own example of the same household and staff workflows; changes on one laptop do not appear on the others.” At each screen switch, identify the local account and starting record. Share the screen of the laptop actually being operated, including its local SQL client.

| Presenter | Live responsibilities | Independent starting point |
| --- | --- | --- |
| 1 | Scenario/design, signup, household/member management, staff event and notice writes, event closure | Clean seeds; creates a new household and Presentation Wildfire live |
| 2 | Notices, new reservation, duplicate feedback, participants, household cancellation/reactivation, history; eligible-shelter and registration procedures | Clean seeds plus one household prepared through signup below; no reservation yet |
| 3 | Shelter creation/settings/staffing, staff search/reads/cancellation, arrival, capacity failure, transfer, departure, household history; occupant procedure | Clean seeds; Sophie/Lucas registration 3 is Reserved at Lakeview |

Presenter numbers are speaking assignments, not restrictions based on original code ownership. Assign actual names before rehearsal. Presenter 1 takes event/notice writes and Presenter 2 takes two procedures to spread the work beyond the staff lifecycle. Rehearse and agree the duration with the TA; the final specification does not impose the older progress presentation's ten-minute limit. Keep explanations brief and prepare text to paste, while performing the actions live. Do not omit whole feature groups to meet an assumed time limit.

Have the final submitted report with its EER/RM, the final HIPO, [user guide](USER_GUIDE.md), [routines.sql](../backend/sql/routines.sql) and the local SQL client ready. Use the final submitted diagrams for the main explanation; original designs remain historical references.

### Presenter-specific preparation after resetting

- **Presenter 1:** Leave the database at the clean seeded state, logged out. Reserve `presenter1@household.example` and `presenter1.member@household.example` for live account creation. The event name **Presentation Wildfire** must not already exist locally.
- **Presenter 2:** Before the session, sign up through the website with `presenter2@household.example`, a chosen password, and any street in **Fort McMurray, Alberta, T9H 1A1**. Use your own fictional first member details and add a second member through My Household. Do not make any reservation or change seeded shelters/events. Verify My Shelter says no registrations, then log out. This is a local prerequisite; Presenter 1 demonstrates signup live on their laptop. Record your chosen password privately.
- **Presenter 3:** Leave registration 3 untouched: Sophie and Lucas, event 1, placement 1 Reserved at Lakeview. Registration 4 must also remain Reserved for the separate staff-cancellation example. **Destination Demo** must not already exist. Start logged out.

All live role switches use **Log out** and the appropriate login tab. Browser tabs on the same browser profile share a session: use a second tab only for same-role staff edits, not simultaneous household and staff sessions. Each laptop may use its own prepared passwords. Never assume another presenter's chosen password works locally.

## Presenter 1 — design, accounts and evacuation information

Start with your clean local seeds. No later presenter relies on records created here.

| Step | Actions to perform live | What to explain / expected result |
| --- | --- | --- |
| 1. Scenario and users | Open the landing page and About. Introduce the two user roles and React/TypeScript, Django and MySQL. | Households need relevant notices and space for selected members; staff coordinate limited capacity and changing stays. Notices do not book accommodation automatically. |
| 2. Database design | Show EER, RM and briefly HIPO. Point out ACCOUNT_HOLDER specialization, REGISTRATION_MEMBER / NOTICE_ZONE / MANAGES bridges, UNIQUE household/event, and PLACEMENT's composite key. | Identify at least eight entities, ten relationships, two end-user types and the weak Placement entity in the diagrams. Explain permanent members versus event participants, whole-group stays, and stored/recalculated available_spaces versus its conceptual derived value. |
| 3. Signup and zone | Sign up with `presenter1@household.example`, fictional personal details, a chosen password and Fort McMurray, Alberta, T9H 1A1. | Household/member/login are created together; zone is assigned automatically. Show the demo-address guidance and explain unsupported addresses are rejected. |
| 4. Household/member writes | Edit the household address to T9K 3C3 (same city/province) and save; show Zone B. Add a second member, edit their phone, then Enable login using `presenter1.member@household.example` and a chosen password. Add and remove a separate unused temporary member, confirming removal. | Demonstrates household update, member create/edit/delete and another account holder. Explain that participants, recorded submitters, the last account holder and the signed-in member are protected from deletion. |
| 5. Household login and session | Refresh to show session restoration. Log out and log back in with the second member's new login; show the same household. Log out. | Account holders share their own household, not other households' data. Household and staff login tabs use separate role checks; logout clears the session. |
| 6. Staff events/notices | Staff Login as `maria.chen@evacbridge.example` using this laptop's prepared password. Create an Active wildfire named **Presentation Wildfire** with a valid start date. Publish a notice targeting Zone B and another zone. Edit the event start date to the preceding day, keeping its name/status, and edit the notice message while keeping Zone B among its targets. Show All/Active/Closed event filtering. | Demonstrates event create/edit and notice publish/edit with multiple zones. Publisher/event/publication time are preserved on notice edits; end date cannot precede start. |
| 7. Household view and closure | Log out; log in as your new household account. Open the targeted notice and show its message/zones and Register for Shelter while active; do not book. Switch to staff, close **Presentation Wildfire**, then switch back to the household and reopen the notice. Show booking is unavailable. Log out. | Shows the effect of staff writes in the household interface on this same laptop. Closure stops new booking/reactivation; explain that existing stays can continue. |

Handoff: “That completes account management and evacuation information on my database. Presenter 2 will use a different local household and the seeded active event to demonstrate accommodation booking.”

## Presenter 2 — household booking and two operational procedures

Use your prepared `presenter2@household.example` account, with two members, Zone A and no registrations. Use the seeded **Foothills Wildfire 2026** (event 1) and **Northside Recreation Centre** (shelter 1). Do not search for Presenter 1's event or household; they are absent locally.

| Step | Actions to perform live | What to explain / expected result |
| --- | --- | --- |
| 1. Notices and selection | Household Login. Show Notices for my zone, switch briefly to All notices and event/zone filters, then open **Evacuation Order: Riverside and Hillcrest**. Click Register for Shelter. | Notice targeting and detail; event 1 is preselected, and a notice alone has reserved nothing. |
| 2. New reservation | Select both members, Find shelters, choose Northside and Confirm Reservation. Open My Shelter → View details. | New Active registration, placement 1 Reserved and both participants. Northside availability falls from 116 to 114; do not claim the original shelter was empty. Note the generated registration ID. |
| 3. Procedure structure/results | Run the Presenter 2 SQL below in your local client. Show both SHOW CREATE definitions and CALL results, relating joins/filters to the website. | Eligible shelters require Open, assigned staff and live capacity for the whole group; registration retrieval returns this household's event/contact record. Parameters support reuse; the application binds household identity for access control. |
| 4. Duplicate feedback | Return through the same notice, select both members/Northside and attempt another reservation. Show existing-registration feedback, then return to My Shelter. | One registration per household/event; an active duplicate does not silently replace the record. |
| 5. Participant changes | Update Participants to one member and save, then restore both and save. | Northside availability changes 114 → 115 → 114. At least one own-household member must remain selected; extra people require enough space. |
| 6. Household cancellation | Cancel Reservation and confirm. Show Cancelled registration/placement and retained history. | Northside returns to 116. Household cancellation is allowed only before the first check-in. |
| 7. Explicit reactivation | Return through the same notice, choose both members/Northside, Confirm Reservation and confirm the reactivation prompt. Open details/history. | Same registration ID, Cancelled placement 1 and new Reserved placement 2. Northside returns to 114. Reactivation requires an active event. |
| 8. Usability and finish | Refresh while logged in, narrow the browser to show responsive navigation/table access, then log out. | Selections, validation, confirmations, history and session restoration support usability. No changes here will appear on Presenter 3's laptop. |

Northside's available-space sequence on this laptop is **116 → 114 → 115 → 114 → 116 → 114**. To show the totals, use the SQL below or shelter search; participants consume space before arrival.

Handoff: “My local example ends with a reactivated reservation. Presenter 3 will start with the separate seeded Sophie/Lucas reservation on their laptop to demonstrate staff operations.”

### SQL to keep ready

Presenter 2 shows the first two procedures here; Presenter 3 has a separate SQL block below for the occupant procedure and lifecycle checks.

Run after the new reservation in step 2, in the SQL client connected to the same local server/database as Django. All looked-up IDs should be non-NULL; if not, check the local account and reservation before proceeding. These queries do not create records.

```sql
USE EvacBridge;
SET @household_id = (
    SELECT hm.household_id
    FROM ACCOUNT_HOLDER ah
    JOIN HOUSEHOLD_MEMBER hm ON hm.member_id = ah.member_id
    WHERE ah.login_email = 'presenter2@household.example'
);
SET @event_id = 1;
SET @registration_id = (
    SELECT registration_id FROM REGISTRATION
    WHERE household_id = @household_id AND event_id = @event_id
);
SELECT @household_id, @event_id, @registration_id;
SHOW CREATE PROCEDURE eb_eligible_shelters;
CALL eb_eligible_shelters(2, NULL);
SHOW CREATE PROCEDURE eb_registrations;
CALL eb_registrations(@household_id, @event_id, @registration_id);
SELECT shelter_id, name, capacity, available_spaces
FROM SHELTER WHERE shelter_id = 1;
```

Repeat the last SELECT after participant changes/cancellation/reactivation as needed. Re-run the registration CALL after reactivation to show that its identity is retained. The registration procedure supplies headers/contact; participant and placement-history reads supplement it in the application.

## Presenter 3 — staff shelter management and placement lifecycle

Use Staff Login as Maria on your own clean seeded database. The main group is **registration 3**, Sophie and Lucas (two people), event 1, Reserved at **Lakeview Community Hall**, shelter 3. Use **registration 4** only for the independent cancellation example. Presenter 2's household/reservation is not present here.

| Step | Actions to perform live | What to explain / expected result |
| --- | --- | --- |
| 1. Shelter create/edit/staffing | In Shelters show separate Reserved/Occupied/Available counts. Create **Destination Demo**, address `1 Demo Road`, capacity 4, Open, assigning Maria. Edit its address and replace Maria with Omar, save, then restore Maria. While empty, save it as Closed and then Open again. | Shelter creation, settings and actual staff-assignment replacement. Existing staff accounts are selected, not created here. Destination starts empty with four spaces. Old Arena demonstrates a Closed/unavailable shelter. |
| 2. Staff browsing | In Accommodation filter event 1, Active and Reserved; change sorting and use Registration ID 3. Open Sophie/Lucas; show household contact, two participants, current placement and history. Open Lakeview from its shelter link, switch Reservations/Occupants/History, then return to registration 3. | Staff can search across households. Lakeview initially has two reserved people, zero occupants and 58 available. Occupants exclude reservations. |
| 3. Occupant procedure before arrival | Show SHOW CREATE for eb_current_occupants and run its source CALL below. | Explain latest-placement, Active-registration and Arrived filters. Result is empty at Lakeview despite its reservation. |
| 4. Arrival and settings guards | Check in registration 3. Run the source CALL again and show the website's Occupants view. In Shelters attempt to reduce Lakeview capacity to 1, close it, or remove its final staff assignment; show at least one actual rejected save and explain the other guards. | Exactly Sophie and Lucas are occupants. Lakeview remains 58 available: check-in does not deduct twice. Failed settings changes preserve the existing stay/settings. |
| 5. Failed transfer capacity check | Open registration 3 → Transfer group and select Destination Demo. In another same-role staff tab reduce the still-empty Destination Demo capacity to 1 and save. Return to the original transfer form and Confirm transfer without refreshing it. | The server rejects the stale selection; source remains Arrived, no destination placement is created and the original history is preserved. Keep this as a required failure demonstration. |
| 6. Successful transfer | Restore Destination Demo capacity to 4 in the other tab. In the transfer form Refresh destinations, choose it again and confirm. Show history and source/destination counts. | Old Lakeview placement becomes Transferred with departure time; next placement is Reserved at Destination Demo with no arrival. Lakeview has 60 available and destination has 2. Run source/destination occupant CALLs: both empty. |
| 7. Destination arrival/departure | Check in at Destination Demo separately; show its two occupants in SQL and the website. Check out and confirm; show no current placement, timestamps/history and the now-empty occupant CALL. | Destination availability is 2 on arrival and 4 after checkout. Registration remains Active while the stay has ended. |
| 8. Staff cancellation | Return to the registration search, change Registration ID from 3 to 4 and clear any conflicting current-placement filter. Find registration 4 (Daniel/Rosa, Reserved at Hillcrest), Cancel reservation and Confirm cancellation. Show Cancelled/history and Hillcrest totals. | Staff cancellation is also demonstrated live, separately from Presenter 2's household cancellation. Hillcrest availability rises 74 → 76; its other groups remain. Do not use registration 3 for pre-arrival cancellation after its stay. |
| 9. Household reconciliation and finish | Log out; Household Login as `sophie.tremblay@household.example` with the locally prepared password. Open My Shelter → registration 3 details/history, refresh, and show Transferred/Departed history with no current placement. Log out. Point to user guide/final report and invite questions from all members. | Staff changes are visible to the owning household on this same laptop. History survives transfer/departure. All three presenters participate in questions. |

Available spaces for the main journey: Lakeview **58 → 58 → 60** (before arrival, arrival, transfer); Destination Demo **4 → 2 → 2 → 4** (before transfer, transfer, arrival, departure). The deliberate failed transfer temporarily changes the empty destination capacity/availability to 1; restore both to 4 through the settings form before succeeding. Lakeview returns to its full 60 because registration 3 is its only seeded active group. Other shelters retain their other seeded groups.

### Presenter 3 SQL — third procedure and lifecycle evidence

Use one local SQL-client connection throughout, or rerun these SET statements after reconnecting. Look up Destination Demo after creating it; its ID should be non-NULL. Never borrow generated IDs from another laptop.

```sql
USE EvacBridge;
SET @event_id = 1;
SET @registration_id = 3;
SET @source_shelter_id = 3;
SET @destination_shelter_id = (
    SELECT shelter_id FROM SHELTER WHERE name = 'Destination Demo'
);
SELECT @event_id, @registration_id,
       @source_shelter_id, @destination_shelter_id;
SHOW CREATE PROCEDURE eb_current_occupants;
CALL eb_current_occupants(@source_shelter_id, @event_id);
CALL eb_current_occupants(@destination_shelter_id, @event_id);
SELECT registration_id, placement_no, shelter_id, status,
       arrival_time, departure_time
FROM PLACEMENT WHERE registration_id = @registration_id
ORDER BY placement_no;
SELECT shelter_id, name, capacity, available_spaces
FROM SHELTER
WHERE shelter_id IN (2, @source_shelter_id, @destination_shelter_id)
ORDER BY shelter_id;
```

Repeat the CALLs/history/count SELECTs at the points above. Source occupants: **empty → two → empty** across reservation/arrival/transfer. Destination occupants: **empty → two → empty** across transfer/arrival/departure. After the rejected transfer, the history SELECT still shows only the original Arrived placement. The procedures are operational reads used by the application, not standalone sample queries added only for the demonstration.

## Coverage and rehearsal checklist

The final specification assesses the scenario/system explanation, design/basic requirements, user-friendly interface, stored-procedure structure/results, and every member's participation. It calls for all functionalities to be shown live, not slides. The split above preserves the application feature groups; switching laptops changes only which local example supplies the records.

| Required evidence / application feature | Live owner and location |
| --- | --- |
| Scenario, system stack, two user types; at least 8 entities, 10 relationships and a weak entity | Presenter 1 steps 1–2, using actual EER/RM/HIPO |
| Signup, automatic zone, household address and member add/edit/remove/enable login | Presenter 1 steps 3–5 |
| Household/staff login, logout, session restoration | Presenter 1 role switches; Presenter 2 step 8; Presenter 3 step 9 |
| Event create/edit/close, notice publish/edit/targeting and event filters | Presenter 1 steps 6–7 |
| Household notice scope/event/zone filters/detail and active/closed booking behavior | Presenter 2 step 1; Presenter 1 step 7 |
| New booking, selected participants, eligible shelter search, duplicate feedback | Presenter 2 steps 2 and 4 |
| Participant replacement, household cancel, explicit reactivation and history | Presenter 2 steps 5–7 |
| Shelter create/edit/capacity/status/staffing and Reserved versus Occupied counts | Presenter 3 steps 1 and 4 |
| Staff event/status/current-placement/ID filters, sorting, contact/participants and shelter views | Presenter 3 step 2 |
| Staff cancel/check-in/check-out/transfer and separate destination arrival | Presenter 3 steps 4–8 |
| Capacity conflict, failed write leaves original stay intact, timestamps and final household history | Presenter 3 steps 5–9 |
| Structure and real results of all three stored procedures | Presenter 2 step 3; Presenter 3 steps 3–7 |
| Selection-based controls, confirmations/errors and narrow layout | Throughout; Presenter 2 step 8 explicitly narrows the browser |
| User guide/report available, everyone attends/operates/answers questions | All presenters; Presenter 3 closing |

Before the assessed session, rehearse each laptop's entire section from its own stated starting state. Check the expected counts and procedure results, record the actual duration, then reset and repeat only its preparation. Do not leave rehearsal mutations in place. Verify all three machines can run offline against their local MySQL, and keep the commands/credentials ready privately. If a laptop is replaced by a backup, that backup must be prepared for that presenter's section; it will not inherit live changes from the failed laptop.

This revision was checked against the current code, seeds, routine definitions and project specification. The revised three-laptop choreography still needs team rehearsal; no live database reset, password provisioning or browser journey was performed merely to edit this guide.

## Source references

- [Submitted proposal](../project-files/CPSC471%20Project%20Proposal.pdf), §§3.2–3.3 and 4.3.
- [Report 1](../project-files/EERD/CPSC471%20Project%20Progress%20Report%201%20-%20EERD.pdf) and [original EER](../project-files/EERD/cpsc471final.drawio.pdf).
- [Report 2](../project-files/Relational%20Model/CPSC471%20Project%20Progress%20Report%202%20-%20RM.pdf), assumptions 1–7, 9–11; [RM source](../project-files/Relational%20Model/Final_RM.drawio.xml).
- [Report 3](../project-files/hipo/EvacBridge_Progress_Report_3.docx), end-user functions and IPO tables; [HIPO](../project-files/hipo/EvacBridge_HIPO_Final.jpg).
- [Project specification](../project-files/Project%20Specification%20CPSC%20471-.pdf), pp. 2–3; [historical progress-presentation instructions](../project-files/CSPC%20471%20W26%20Project%20Progress%20Presentation%20Script-2.pdf).
