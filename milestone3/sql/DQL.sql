SELECT m.member_name, s.service_name, st.staff_name, b.booking_date, b.booking_time, b.status
FROM booking b
JOIN member m ON b.member_id = m.member_id
JOIN service s ON b.service_id = s.service_id
JOIN staff st ON s.staff_id = st.staff_id
WHERE s.category = 'Fitness'
AND st.staff_name = 'Sarah Jenkins'
AND b.status <> 'Cancelled'
ORDER BY b.booking_date, b.booking_time;

SELECT s.service_name, r.room_name, b.booking_date, b.booking_time, COUNT(*) AS members_booked, r.capacity
FROM booking b
JOIN service s ON b.service_id = s.service_id
JOIN room r ON b.room_id = r.room_id
WHERE b.status <> 'Cancelled'
GROUP BY s.service_name, r.room_name, b.booking_date, b.booking_time, r.capacity
ORDER BY members_booked DESC;
