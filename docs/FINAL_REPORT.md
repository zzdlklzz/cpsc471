# EvacBridge final implementation report

CPSC 471 · Group 29 · Daniel Loo Kang Le, James Romar Tuling, Ross Mackinnon

4 December 2026. Final local demonstration, design reconciliation and user guide.

## Abstract

EvacBridge connects evacuation notices, household participation and shelter accommodation in a local web application. Households maintain member rosters, receive zone-specific notices and reserve spaces for selected participants. Staff manage events, notices, shelters, arrivals, transfers and departures. MySQL separates reusable household records from event-specific registrations and ordered placement histories. Reservations and arrivals both consume capacity without double deduction. Three parameterized procedures support shelter search, registration retrieval and current occupant lists. React/TypeScript supplies the interface; Django enforces authentication, ownership, validation and atomic updates. The confirmed schema and exact Report 3 sample data are preserved. This is a proof of concept, not an operational emergency service.

## 1. Problem and implemented solution

The submitted proposal (§§1–3) describes households needing relevant evacuation instructions and accommodation for selected members, while staff coordinate limited capacity and changing stays. Separate records for notices, permanent household membership, emergency participation and placement history make these operations traceable. The implemented application supports two users: household account holders and staff. A notice informs a household but never books accommodation automatically.

The proof of concept uses React/TypeScript with Vite, Django and MySQL 8. The frontend forwards /api requests to Django. Application tables are created from SQL, not Django migrations. Authentication uses salted Django password hashes and signed-cookie sessions, shared logout/session restoration and CSRF protection. Role-specific login endpoints query only their own account tables. Passwords, session credentials and personal records are not returned in public reads.

## 2. Users and design

Household account holders share access to their own address and roster, can give another member a login, and select a subset of their own members for an event. They can browse their registrations and placement histories. Only an active event permits a new booking or explicit reactivation. Participant changes and cancellation are allowed before the first arrival, while staff handle subsequent stays.

Staff create/edit/close events, publish/edit targeted notices, create/edit shelters and replace assignments from the existing staff roster. They browse registrations with event/status/current-placement filters and sorting, inspect household contact/participants, distinguish reservations from occupants, and check in, cancel eligible reservations, transfer or check out whole groups. Staff account creation is a setup activity, not an extra administration module.

The original EER is preserved in [the existing EER document](../project-files/EERD/cpsc471final.drawio.pdf). Include a legible EER in the final submission. The Report 2 RM and final HIPO remain the historical design references. ACCOUNT_HOLDER is a partial specialization of HOUSEHOLD_MEMBER sharing member_id. PLACEMENT is weak relative to REGISTRATION: its identity is (registration_id, placement_no). Bridges realize the many-to-many notice/zone, registration/member and staff/shelter relationships. A unique (household_id, event_id) pair prevents duplicate registration rows. A foreign key alone does not establish participant ownership or one current placement; application rules enforce those conditions.

## 3. Relational model and implementation decisions

The final submission must include a complete relational model diagram aligned with schema-v2, using the existing Report 2 model as the design reference. Each entity maps to a relation, specialization uses a shared primary/foreign key, weak placement includes its owner's key, and many-to-many relationships map to composite-key bridge relations. The original 15-table definitions and sample rows are preserved, including tables outside the demonstrated application scope; no new feature is implied by retaining them.

The complete authoritative definitions, types, nullability, keys, checks and referential actions are in backend/sql/schema-v2.sql. The schema defines 15 relations; the demonstrated workflows use 13 of them. The original EER/RM are retained rather than silently redrawn to imply that their historical assumptions matched every implementation detail.

### Capacity and lifecycle

Report 1 modeled availability as derived and the Report 2 RM omitted a stored availability column. Report 3/v2 deliberately stores SHELTER.available_spaces. The application reads live participant counts and recalculates the stored value in each capacity-changing transaction: capacity minus Reserved participants minus Arrived participants across all events. Check-in changes Reserved to Arrived without a second deduction. A failed multi-table operation rolls back its registration/participant/placement/capacity writes together.

Registration status is Active or Cancelled. Placement status is Reserved, Arrived, Departed, Transferred or Cancelled. Current placement means the latest placement of an Active registration whose status is Reserved or Arrived. Departure ends the placement, not the registration row. A transfer changes the old Arrived placement to Transferred, records departure and creates the next numbered Reserved placement at the destination. Destination arrival is a separate action. Cancellation is pre-first-arrival only; explicit reactivation reuses the same registration and appends a placement. Recorded submitter identifies the latest household updater; staff actions preserve it.

### Reconciliation with Reports 1–3

| Historical plan or report wording | Delivered behavior / rationale |
| --- | --- |
| Proposal duplicate submission offers replacement; Report 2 requires explicit update | Active duplicates return feedback pointing to the existing record. Update Participants is explicit. A cancelled registration can be explicitly reactivated with new participants/shelter; history remains. No silent replacement. |
| Automatic residential zone assignment | Full demo postal-code dictionary for Fort McMurray, Alberta. Merged address changes are resolved server-side; unsupported addresses rejected. No guessed prefixes/geocoding. |
| Report 3 deletion SQL can cascade participant removal | App rejects removal of participants, recorded submitters, last account holder and signed-in member. It preserves the history being demonstrated. |
| Report 3 says Open requires assigned staff | Empty shelters may be Open without staff, but are excluded from booking/transfer eligibility. Active placements block closure and removal of the final staff assignment. |
| Report 3 event closure supplies an end date | End date is optional; if supplied it cannot precede start. Closing blocks new bookings/reactivation, while existing stays can continue through transfer/departure. |
| Report 3 timestamp inputs | Arrival/departure times come from the database server when the action succeeds. They are not editable form values. |
| Report 3 planned history/read coverage | 2.3.5 history and participant SQL, current placement/contact and Arrived-only occupant reads already exist. Operational routines now implement selected reads; do not claim these report sections were absent. |

The Report 3 SQL copies and DOCX appendix are unchanged and remain historical demonstration SQL. Their destructive script and lowercase database name are not the application setup instructions. The final setup uses EvacBridge, schema-v2, exact seed-data and a separate non-destructive routine installer.

## 4. Operational SQL and transactions

Three read-only stored procedures are installed from backend/sql/routines.sql. They use parameters, return records without modification and preserve access checks in Django:

- eb_eligible_shelters(group_size, exclude_shelter_id): open shelters with at least one staff assignment and live space for the whole group. EXISTS prevents staff assignment multiplicity from inflating counts.
- eb_registrations(household_id, event_id, registration_id): registration/event/household/current-contact headers with optional filters. Household callers always bind the authenticated household; only staff calls use an unrestricted household filter.
- eb_current_occupants(shelter_id, event_id): participants in the latest Arrived placement of an Active registration. Reserved groups do not appear.

The [presenter guide](PRESENTER_GUIDE.md#sql-to-keep-ready) includes the procedure commands and expected demonstration results.

The lifecycle SQL remains in small shared application functions: registrations.capacity, registrations.cancellation and staff.placements. Writes preserve ownership, at least one participant, eligibility, latest-placement identity and all-or-nothing updates. No triggers, scheduled expiry, automated allocation or additional concurrency infrastructure was added for this single-user demo. Existing transaction/locking behavior is retained.

## 5. Endpoint inventory

All paths below begin with /api and omit trailing slashes. Requests/responses use JSON. Writes use the shared CSRF token. Authentication errors use 401/403, invalid input 400, missing records 404, and lifecycle/capacity conflicts 409 as appropriate.

| Method and path | Purpose and access |
| --- | --- |
| GET /health | Basic service health |
| GET /auth/csrf; GET /auth/me; POST /auth/logout | CSRF bootstrap, identity restoration and shared logout |
| POST /auth/signup; POST /auth/login | Household creation and household-only login |
| POST /staff/auth/login | Staff-only login |
| GET /zones | Zone options for supported forms/notice targets |
| GET/PATCH /household | Own household address, zone and roster / merged address update |
| POST /household/members | Add own household member |
| PATCH/DELETE /household/members/{member_id} | Edit / conservatively remove own member |
| POST /household/members/{member_id}/account | Enable login for own member |
| GET /events | Authenticated event selection |
| GET /notices; GET /notices/{notice_id} | Authenticated notice list/detail, mine/all and event/zone filters |
| GET /shelters?group_size=N | Household eligible shelter search |
| GET /registrations; GET /registrations/{registration_id} | Own registration list/detail/history |
| POST /registrations/create | New household booking or explicit reactivation |
| PATCH /registrations/{registration_id}/participants | Pre-first-arrival participant replacement |
| POST /registrations/{registration_id}/cancel | Household pre-first-arrival cancellation |
| GET/POST /staff/events; PATCH /staff/events/{event_id} | Staff event overview/create/edit/close |
| POST /staff/notices; PATCH /staff/notices/{notice_id} | Staff notice publication/correction with zone targets |
| GET/POST /staff/shelters; PATCH /staff/shelters/{shelter_id} | Staff overview/create/settings/assignment replacement; transfer_registration_id gives candidates |
| GET /staff/registrations; GET /staff/registrations/{registration_id} | Staff list/detail; event_id/registration_id filters |
| GET /staff/shelters/{shelter_id}/placements | Staff reservations/occupants/history, optional event_id |
| POST /staff/registrations/{registration_id}/placements/{placement_no}/check-in | Current Reserved to Arrived |
| POST /staff/registrations/{registration_id}/placements/{placement_no}/cancel | Staff pre-first-arrival cancellation |
| POST /staff/registrations/{registration_id}/placements/{placement_no}/transfer | Current Arrived to Transferred; new destination Reserved |
| POST /staff/registrations/{registration_id}/placements/{placement_no}/check-out | Current Arrived to Departed |

The complete source routes are config/urls.py, accounts/urls.py, notices/urls.py, registrations/urls.py and staff/urls.py. The default Django admin route is not part of the demonstrated application.

## 6. Interface and quick user guide

The shared shell shows role-appropriate navigation and highlights only the current section. Separate login tabs use the same session infrastructure. Named dropdowns, member checkboxes, shelter radios and inline confirmations reduce typed input. Filters and sorting support staff lookup. Action failures preserve useful context; successful writes reload authoritative state. Staff pending controls prevent duplicate submission. Responsive navigation wraps and narrow tables scroll horizontally instead of squeezing text into single-character columns. Household pages add a few aids for that audience. Sign-up is split into numbered steps and previews the assigned zone from the same demo postal-code map the server uses; the server still decides. Passwords can be shown, and a length hint appears before submission. My Household shows member, login and zone totals, formatted birth dates with ages, and a confirmation after each save, and on phones its member table becomes labelled cards. Notices show event status and zone chips and highlight notices for the household's zone.

The complete short household/staff instructions are in [USER_GUIDE.md](USER_GUIDE.md); include them in the final submission PDF. PRESENTER_GUIDE.md gives the chronological demonstration, expected capacity changes, original-intention mapping and real procedure CALL instructions. These complement the final report rather than replace any application feature.

## 7. Setup and submission

Use the root README and backend/sql/README.md for normal startup versus deliberately destructive fresh setup. Exact Report 3 seed hashes are placeholders and cannot authenticate. Deliberate set_demo_passwords provisioning changes every current account password; existing databases should not run it casually. Routine installation alone preserves table contents.

Export the completed report, including the required diagrams and user guide, as a single PDF and submit it together with source and database SQL: schema-v2.sql, seed-data.sql and routines.sql, plus their setup instructions. The original report demonstration SQL remains separate. Exclude local .env, passwords, virtual environments, node_modules and disposable test databases. The repository includes the required source/database deliverables; uploading them to D2L and the team’s live attendance remain presenter actions.

## 8. References and design sources

1. EvacBridge Project Proposal, 21 September 2026, §§3.2–3.3 and 4.3; project-files/CPSC471 Project Proposal.pdf.
2. EvacBridge Progress Report 1 and final EER; project-files/EERD/.
3. EvacBridge Progress Report 2 and Final_RM.drawio.xml; project-files/Relational Model/.
4. EvacBridge Progress Report 3, functional tables/SQL appendix, and EvacBridge_HIPO_Final.jpg; project-files/hipo/.
5. CPSC 471 Group Project Specification, pp. 2–3, final demonstration and report requirements; project-files/Project Specification CPSC 471-.pdf.
6. Historical progress-presentation instructions; project-files/CSPC 471 W26 Project Progress Presentation Script-2.pdf. Its slides/time guidance is not the final-demo protocol.
7. Implementation evidence: backend/sql/schema-v2.sql, seed-data.sql, routines.sql; backend accounts/notices/registrations/staff source; frontend/src pages/components.

No submitted report or sample record was rewritten to manufacture agreement. This final report is the explicit reconciliation record for the implemented scope.
