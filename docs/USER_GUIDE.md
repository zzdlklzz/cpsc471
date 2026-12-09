# EvacBridge quick user guide

Open the local website (normally http://localhost:5173). Visitors who are not logged in see the landing page; **About** explains the platform, and **Log in** / **Sign up** lead to the forms. The organiser must first complete [database setup](../backend/sql/README.md). Use a real account password; sample SQL password strings cannot be used to log in.

## Household

1. **Create account**: enter your details, login and address. For this demonstration use Fort McMurray, Alberta and one of the postal codes below; clicking a demo postal-code button fills the city, province and code. The form previews the zone you will be assigned before you submit.
2. **My Household**: edit the address; add or edit members; use **Enable login** to give another member an account. Remove only unused members. Members referenced by registrations, the last account holder and the signed-in member cannot be removed.
3. **Notices**: view notices for your zone, or browse all notices and filter by event/zone. Open a notice to read its message and select **Register for Shelter** for an active event.
4. Select the participating members, click **Find shelters**, choose a shelter and **Confirm Reservation**. Only open, staffed shelters with space for the whole group appear. A notice does not reserve spaces automatically.
5. **My Shelter**: open a registration to see participants, current placement and history. Before the first arrival, use **Update Participants** to change the group or **Cancel Reservation** to release spaces. Existing active registrations are not silently replaced: open the existing record to edit it. After cancellation, submit through the active event again and explicitly confirm reactivation; the same registration keeps its history.
6. Staff record arrival, transfer and departure. Refresh your registration to see changes. A transferred destination is **Reserved** until staff check you in there. Participant editing and cancellation stop after the first arrival.
7. Use **Log out** when finished. Refreshing the page while logged in keeps your session.

| Demo postal code | Zone |
| --- | --- |
| T9H 1A1 or T9H 2B2 | A (1) |
| T9K 3C3 | B (2) |
| T9J 4D4 | C (3) |
| T9K 5E5 | D (4) |
| T9H 6F6 | E (5) |

Unsupported addresses are rejected; this is a small demonstration dictionary, not a geographic lookup service.

## Staff

1. Select the **Staff Login** tab and sign in with a provisioned staff account.
2. **Events & Notices**: create an event, edit its details or close it. Publish/edit a notice and select one or more target zones. Closing an event stops new bookings and reactivation; it does not end existing stays.
3. **Shelters**: create/edit a shelter, set capacity and Open/Closed status, and select assigned staff. Reservations and people already present both use capacity. The page shows these counts separately. An unstaffed shelter is unavailable for booking even when marked Open. Capacity cannot fall below committed spaces; an occupied/reserved shelter cannot be closed or lose its last staff member.
4. **Accommodation**: browse registrations using the named event, registration status, current placement and sorting controls. Open a registration for contact details, participants and history. Shelter views distinguish reservations, current occupants and history.
5. For a current **Reserved** placement, **Check in** records arrival without deducting capacity again. **Cancel reservation** is available only before any arrival; confirm to release the spaces.
6. For a current **Arrived** placement, choose **Transfer group**, select an eligible destination and **Confirm transfer**. The old placement becomes Transferred and the new one Reserved. Check in separately at the destination. Alternatively **Check out**, then confirm, to release spaces and record departure.
7. If availability or placement state changed, read the error and refresh details/destinations. Failed actions leave the saved record unchanged. Log out when finished.

