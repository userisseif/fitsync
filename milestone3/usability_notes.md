# FitSync - Usability and Functional Test Notes

## Project and scope
Group project: Seif Khalil and Mohammed El Hakim.
Notes recorded on 6 December 2026. These notes distinguish observed automated testing from human usability testing. They do not assert tests were performed when they were not.

## Tests actually completed
- The Django 5.2.20 system check reported no issues on a Windows computer using Python 3.13.
- The project's two built-in structural test groups passed with UTF-8 encoding enabled.
- A Django test-client smoke test ran against **temporary local SQLite sample data**, not the production Supabase database.
- The Home, Timetable, Class Detail, manager Create, Analytics and Booking Records pages returned HTTP 200.
- A logged-out request to the manager Analytics page redirected to login (HTTP 302).
- Test booking of one member succeeded. A second booking for the same member was prevented.
- Booking a second member into a one-person-capacity session was prevented.
- A booked member could be cancelled and the enrolled count returned to zero.
- A manager could create an additional class session.
- The local Django web server served the homepage, timetable, CSS and JavaScript successfully over HTTP.
- Live Supabase was checked independently, reporting 70 bookings, 34 scheduled class sessions, 12 services, an enabled booking-capacity trigger and no recorded overbooked sessions.

## Live Django-Supabase verification completed on 6 December 2026
- The Django application was connected from Windows to the Supabase session pooler using the private local .env file.
- Django successfully read 34 class sessions, 70 bookings, 12 services, and 3 HIIT class sessions from the live PostgreSQL database.
- Django system checks passed with no issues. The standard Django authentication and session migrations applied successfully to the PostgreSQL database.
- The live website returned HTTP 200 for the homepage, timetable, and login page. The timetable displayed HIIT, Yoga and Strength classes.
- Unauthenticated requests to manager pages redirected to the login page (HTTP 302).

## What has NOT been verified yet
- The test-client booking, cancellation and manager class-creation tests were performed against temporary SQLite data. These write actions have not been repeated on the live PostgreSQL database.
- A manager account had not yet been created as of the final live check; manager-only live workflows remain unverified.
- No independently observed peer think-aloud session has been recorded yet. Do not describe the automated smoke test as a peer usability study.
- Formal WAVE/W3C audit, physical-phone testing and a current zero-error DevTools-console audit have not been verified.

## Peer think-aloud test template (complete with real observations if performed)
Test participant: ____________________    Date: ____________________
Task 1: Locate a HIIT/Cardio class and identify its time, intensity and instructor.
Observation: ______________________________________________________
Task 2: Find out whether places remain in that class.
Observation: ______________________________________________________
Task 3: As a permitted manager, book a member or explain the steps needed.
Observation: ______________________________________________________
Issue severity (critical/major/minor): _____________________________
Change made based on observation: __________________________________
Retest outcome: ____________________________________________________

## Accessibility inspection items
Review keyboard-only navigation, visible focus, labelled form controls, heading order, alt text, color contrast, mobile layout, and status/error messages. Record each actual finding and fix. Automated code checks alone are not a substitute for an accessibility assessment.

## CRUD extension added on 8 December 2026
- Manager-only Edit Class and Delete Class pages were added for scheduled sessions.
- Changes are guarded with CSRF and server-side validation.
- Sessions with any booking history, including cancelled bookings, cannot be edited or deleted.
- This policy avoids altering historical booking records.
- A separate CRUD test script is included and configured to use temporary in-memory SQLite. It was not executed in this workspace because Django is unavailable here. No live Supabase bookings or sessions were changed to test CRUD.
