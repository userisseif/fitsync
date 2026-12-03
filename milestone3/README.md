# FitSync - Milestone 3 (Django)

A simple Django + Bootstrap site connected to the existing FitSync PostgreSQL database on Supabase. The original **70 bookings** are already loaded into the dedicated **FitSync** Supabase project.

**For this university milestone, Railway is not required.** Django runs on your laptop. Supabase stores the data. GitHub stores the code. If your lecturer specifically requires a public live website URL, additional web hosting would be needed.

## Windows - beginner setup

1. Install [Python](https://www.python.org/downloads/windows/) (choose **Add Python to PATH** during installation).
2. Unzip the project and open its folder.
3. Copy `.env.example` and rename the copy to `.env` (don't change the original).
4. Log in to [your FitSync Supabase project](https://supabase.com/dashboard/project/otwiazmsqggcnjkpaobv). Open **Connect** and copy the **Session pooler** PostgreSQL connection string; paste it after `DATABASE_URL=` in `.env`. Replace the `[YOUR-PASSWORD]` placeholder with your database password. Keep `?sslmode=require` at the end. If your password has special characters, URL-encode them. **Never upload `.env` to GitHub or send it to anyone.**
5. Set `DEBUG=1` in `.env`. Leave `ALLOWED_HOSTS=127.0.0.1,localhost`.
6. Double-click `SETUP_ONCE_WINDOWS.bat`. It installs dependencies, sets up Django's login tables, and asks you to choose a manager username/password.
7. Double-click `START_FITSYNC_WINDOWS.bat` and open `http://127.0.0.1:8000/`.
8. Click **Manager login** and use the manager account you created.

**Important:** The Supabase data is **already loaded**, so **do not rerun** `sql/01_tables.sql` or `sql/02_data.sql` on the existing Supabase project. Those files are provided to explain the original database and for a fresh local installation only.

If `py` isn't recognized, install Python again with the Python launcher, or replace `py` with `python` in the `.bat` files.

## What to demonstrate

1. Home page shows class sessions and booking totals from the database.
2. Timetable `/timetable/` with filters.
3. Open a class to see instructor, room, enrolled count and available spots.
4. Log in as manager, create a class via the POST form.
5. Book a member and show the capacity checks.
6. Cancel a booking to decrease the active enrolled count.
7. Open analytics `/manager/analytics/` and bookings `/manager/bookings/`.

## Files / design

The original 5 tables are `member`, `staff`, `room`, `service`, `booking` (unchanged from Milestone 2). There is a sixth `class_session` table for timetable slots, because managers need to create a class even with zero bookings. The original data uses a composite booking primary key. Django's Model-View-Template pattern uses models in `schedule/models.py`, views in `schedule/views.py`, and HTML templates in `schedule/templates/schedule/`.

`sql/` includes the original DDL, DML, DQL plus the additional Milestone 3 session/capacity scripts and verification queries. The database is stored in the private `fitsync` PostgreSQL schema on Supabase, rather than an exposed API schema. Secrets must only go in your local `.env`.

## Project links

- **Supabase (database dashboard):** https://supabase.com/dashboard/project/otwiazmsqggcnjkpaobv
- **GitHub (source repository):** https://github.com/userisseif/fitsync

These links do not make the Django website itself publicly accessible. Open it from your computer using the local address above for your presentation.

## Milestone 3 fixes

Intensity is now Low/Med/High in the Service model and live Supabase table. High includes the original Extreme strength training. Timetable allows server-side intensity/instructor filtering plus JavaScript quick search. Django error messages render with Bootstrap danger alerts. Analytics highlights most popular classes including ties. The 3 analytical reports are in sql/DQL.sql. The existing Supabase project has already been migrated; do not rerun the original seed on it. For a fresh install use sql/01_tables.sql and sql/02_data.sql.
