SET search_path TO fitsync, public;
SELECT 'member' AS table_name, COUNT(*) AS rows FROM member
UNION ALL SELECT 'staff', COUNT(*) FROM staff
UNION ALL SELECT 'room', COUNT(*) FROM room
UNION ALL SELECT 'service', COUNT(*) FROM service
UNION ALL SELECT 'booking', COUNT(*) FROM booking
UNION ALL SELECT 'class_session', COUNT(*) FROM class_session;

SELECT s.service_name, cs.session_date, cs.start_time,
       r.room_name, r.capacity, COUNT(b.member_id) FILTER (WHERE b.status <> 'Cancelled') AS enrolled
FROM class_session cs
JOIN service s ON s.service_id = cs.service_id
JOIN room r ON r.room_id = cs.room_id
LEFT JOIN booking b ON b.service_id = cs.service_id AND b.room_id = cs.room_id
 AND b.booking_date = cs.session_date AND b.booking_time = cs.start_time
GROUP BY s.service_name, cs.session_date, cs.start_time, r.room_name, r.capacity
ORDER BY cs.session_date DESC, cs.start_time;

SELECT intensity, COUNT(*) AS services FROM service GROUP BY intensity ORDER BY intensity;
