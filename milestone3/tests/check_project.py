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


def test_manager_permissions():
    views = (ROOT / 'schedule' / 'views.py').read_text()
    for fn in ['create_class', 'book_class', 'cancel_booking', 'analytics', 'booking_records']:
        assert re.search(r'@login_required\s+@user_passes_test\(is_manager\)\s+(?:@require_POST\s+)?def '+fn+r'\(', views)


if __name__ == '__main__':
    test_seed_data()
    test_final_tables()
    test_dynamic_templates()
    test_manager_permissions()
    print('Project structure checks passed. Database integration requires PostgreSQL and Django.')
