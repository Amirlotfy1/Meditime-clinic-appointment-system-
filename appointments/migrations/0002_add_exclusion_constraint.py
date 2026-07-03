# appointments/migrations/0002_add_exclusion_constraint.py
from django.db import migrations

class Migration(migrations.Migration):

    dependencies = [
        ('appointments', '0001_initial'),
    ]

    operations = [
        # فعال‌سازی اکستنشن مورد نیاز برای کار با فیلترها و ایندکس‌های بازه‌ای در PostgreSQL
        migrations.RunSQL(
            sql="CREATE EXTENSION IF NOT EXISTS btree_gist;",
            reverse_sql="",
        ),
        # اضافه کردن Constraint ممانعت از تداخل نوبت پزشکان
        migrations.RunSQL(
            sql="""
            ALTER TABLE appointments_appointment
            ADD CONSTRAINT prevent_overlapping_appointments
            EXCLUDE USING gist (
                doctor_id WITH =,
                tstzrange(start_at, end_at) WITH &&
            )
            WHERE (status IN ('pending', 'confirmed', 'completed'));
            """,
            reverse_sql="""
            ALTER TABLE appointments_appointment
            DROP CONSTRAINT IF EXISTS prevent_overlapping_appointments;
            """,
        ),
    ]
