SET search_path TO fitsync, public;

SELECT m.member_name, s.service_name, s.intensity, st.staff_name,
       b.booking_date, b.booking_time, b.status
FROM booking b
JOIN member m ON b.member_id = m.member_id
JOIN service s ON b.service_id = s.service_id
JOIN staff st ON s.staff_id = st.staff_id
WHERE s.intensity = 'High'
  AND st.staff_name = 'Sarah Jenkins'
  AND b.status <> 'Cancelled'
ORDER BY b.booking_date, b.booking_time;

SELECT s.service_name, s.intensity, r.room_name, cs.session_date,
       cs.start_time, r.capacity,
       COUNT(b.member_id) FILTER (WHERE b.status <> 'Cancelled') AS members_booked
FROM class_session cs
JOIN service s ON s.service_id = cs.service_id
JOIN room r ON r.room_id = cs.room_id
LEFT JOIN booking b ON b.service_id = cs.service_id
  AND b.room_id = cs.room_id AND b.booking_date = cs.session_date
  AND b.booking_time = cs.start_time
GROUP BY s.service_name, s.intensity, r.room_name, cs.session_date,
         cs.start_time, r.capacity
ORDER BY members_booked DESC, cs.session_date DESC;

SELECT r.room_name, COUNT(DISTINCT cs.id) AS sessions_scheduled,
       COUNT(b.member_id) FILTER (WHERE b.status <> 'Cancelled') AS active_bookings,
       COALESCE((SELECT SUM(s2.duration_min) FROM class_session cs2
                 JOIN service s2 ON s2.service_id = cs2.service_id
                 WHERE cs2.room_id = r.room_id), 0) AS scheduled_minutes
FROM room r
LEFT JOIN class_session cs ON cs.room_id = r.room_id
LEFT JOIN service s ON s.service_id = cs.service_id
LEFT JOIN booking b ON b.room_id = cs.room_id
  AND b.service_id = cs.service_id
  AND b.booking_date = cs.session_date AND b.booking_time = cs.start_time
GROUP BY r.room_id, r.room_name
HAVING COUNT(DISTINCT cs.id) >= 2
ORDER BY active_bookings DESC, r.room_name;
