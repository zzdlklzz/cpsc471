-- Install in the selected EvacBridge database after schema-v2.sql.
-- Read-only single-statement procedures; no table or data changes.
DROP PROCEDURE IF EXISTS eb_eligible_shelters;
CREATE PROCEDURE eb_eligible_shelters(IN p_group_size INT, IN p_exclude_shelter_id INT)
SQL SECURITY INVOKER
READS SQL DATA
SELECT s.shelter_id,s.name,s.address,s.capacity,s.operating_status,
            COALESCE(c.reserved_count,0),COALESCE(c.occupied_count,0)
            FROM SHELTER s LEFT JOIN (
                SELECT p.shelter_id,
                    SUM(p.status='Reserved') AS reserved_count,
                    SUM(p.status='Arrived') AS occupied_count
                FROM PLACEMENT p JOIN REGISTRATION_MEMBER rm
                    ON rm.registration_id=p.registration_id
                WHERE p.status IN ('Reserved','Arrived') GROUP BY p.shelter_id
            ) c ON c.shelter_id=s.shelter_id
WHERE p_group_size > 0 AND s.operating_status='Open'
  AND EXISTS (SELECT 1 FROM MANAGES m WHERE m.shelter_id=s.shelter_id)
  AND (p_exclude_shelter_id IS NULL OR s.shelter_id<>p_exclude_shelter_id)
  AND s.capacity-COALESCE(c.reserved_count,0)-COALESCE(c.occupied_count,0)>=p_group_size
ORDER BY s.name,s.shelter_id;

DROP PROCEDURE IF EXISTS eb_registrations;
CREATE PROCEDURE eb_registrations(IN p_household_id INT, IN p_event_id INT, IN p_registration_id INT)
SQL SECURITY INVOKER
READS SQL DATA
SELECT r.registration_id, r.status, r.submitted_at,
            h.household_id, h.street, h.city, h.province, h.postal_code, h.zone_id,
            e.event_id, e.name, e.event_type, e.status, e.start_date, e.end_date,
            a.member_id, m.first_name, m.last_name, m.phone_number, a.login_email
            FROM REGISTRATION r JOIN HOUSEHOLD h ON h.household_id=r.household_id
            JOIN EMERGENCY_EVENT e ON e.event_id=r.event_id
            LEFT JOIN ACCOUNT_HOLDER a ON a.member_id=r.submitter_id
            LEFT JOIN HOUSEHOLD_MEMBER m ON m.member_id=a.member_id
WHERE (p_household_id IS NULL OR r.household_id=p_household_id)
  AND (p_event_id IS NULL OR r.event_id=p_event_id)
  AND (p_registration_id IS NULL OR r.registration_id=p_registration_id)
ORDER BY r.submitted_at DESC,r.registration_id DESC;

DROP PROCEDURE IF EXISTS eb_current_occupants;
CREATE PROCEDURE eb_current_occupants(IN p_shelter_id INT, IN p_event_id INT)
SQL SECURITY INVOKER
READS SQL DATA
SELECT p.registration_id,p.placement_no,m.member_id,m.first_name,m.last_name
FROM PLACEMENT p JOIN REGISTRATION r ON r.registration_id=p.registration_id
JOIN REGISTRATION_MEMBER rm ON rm.registration_id=r.registration_id
JOIN HOUSEHOLD_MEMBER m ON m.member_id=rm.member_id
WHERE p.shelter_id=p_shelter_id AND p.status='Arrived' AND r.status='Active'
  AND (p_event_id IS NULL OR r.event_id=p_event_id)
  AND p.placement_no=(SELECT MAX(latest.placement_no) FROM PLACEMENT latest
                     WHERE latest.registration_id=p.registration_id)
ORDER BY p.registration_id,p.placement_no,m.member_id;
