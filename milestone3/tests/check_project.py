from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def test_seed_data():
    dml = (ROOT / 'sql' / '02_data.sql').read_text()
    bookings = dml.split('INSERT INTO booking', 1)[1]
    rows = re.findall(r"\('M\d{3}',\s*'S\d{2}',\s*'\d{4}-\d\d-\d\d',\s*'\d\d:\d\d',\s*'R\d\d',", bookings)
    assert len(rows) == 70, len(rows)


def test_final_tables():
    ddl = (ROOT / 'sql' / '01_tables.sql').read_text()
    for table in ['member', 'staff', 'room', 'service', 'booking']:
        assert f'CREATE TABLE {table} ' in ddl
    extension = (ROOT / 'sql' / '03_sessions.sql').read_text()
    assert 'CREATE TABLE IF NOT EXISTS class_session' in extension
    assert 'CREATE TRIGGER trg_booking_capacity' in extension


def test_dynamic_templates():
    folder = ROOT / 'schedule' / 'templates' / 'schedule'
    assert '{% for item in sessions %}' in (folder / 'timetable.html').read_text()
    assert '{% for b in records %}' in (folder / 'booking_records.html').read_text()
    assert '{% csrf_token %}' in (folder / 'create.html').read_text()
    assert 'session.service.staff' in (folder / 'detail.html').read_text()
    assert (folder / 'delete.html').exists()
    assert "'edit_class'" in (ROOT / 'schedule' / 'urls.py').read_text()
    assert "'delete_class'" in (ROOT / 'schedule' / 'urls.py').read_text()


def test_manager_permissions():
    views = (ROOT / 'schedule' / 'views.py').read_text()
    for fn in ['create_class', 'edit_class', 'delete_class', 'book_class', 'cancel_booking', 'analytics', 'booking_records']:
        assert re.search(r'@login_required\s+@user_passes_test\(is_manager\)\s+(?:@require_POST\s+)?def '+fn+r'\(', views)


if __name__ == '__main__':
    test_seed_data()
    test_final_tables()
    test_dynamic_templates()
    test_manager_permissions()
    print('Project structure checks passed. Database integration requires PostgreSQL and Django.')


def test_milestone3_fixes():
    settings = (ROOT / 'fitsync' / 'settings.py').read_text()
    models = (ROOT / 'schedule' / 'models.py').read_text()
    views = (ROOT / 'schedule' / 'views.py').read_text()
    timetable = (ROOT / 'schedule' / 'templates' / 'schedule' / 'timetable.html').read_text()
    analytics = (ROOT / 'schedule' / 'templates' / 'schedule' / 'analytics.html').read_text()
    base = (ROOT / 'schedule' / 'templates' / 'schedule' / 'base.html').read_text()
    script = (ROOT / 'schedule' / 'static' / 'schedule' / 'app.js').read_text()
    ddl = (ROOT / 'sql' / '01_tables.sql').read_text()
    dql = (ROOT / 'sql' / 'DQL.sql').read_text()
    assert "MESSAGE_TAGS = {message_constants.ERROR: 'danger'}" in settings
    assert 'intensity = models.CharField' in models
    assert "service__intensity=intensity" in views
    assert 'name="intensity"' in timetable
    assert 'data-session-row' in timetable
    assert 'get_intensity_display' in timetable
    assert 'most_popular' in views and 'most-popular' in analytics
    assert "schedule/app.js" in base and "addEventListener('input'" in script
    assert 'intensity VARCHAR(4) NOT NULL' in ddl
    assert len(re.findall(r'(?m)^SELECT ', dql)) == 3
    assert 'HAVING COUNT(DISTINCT cs.id) >= 2' in dql
    assert "s.intensity = 'High'" in dql
    assert (ROOT / 'sql' / '05_add_intensity_to_existing_db.sql').exists()


if __name__ == '__main__':
    test_milestone3_fixes()
    print('Milestone 3 fixes checks passed.')
