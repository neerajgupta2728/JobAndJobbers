from django.contrib.auth.hashers import make_password
from django.db import migrations
from django.utils import timezone


def seed_account_data(apps, schema_editor):
    User = apps.get_model("auth", "User")
    Profile = apps.get_model("account", "Profile")

    employer, created = User.objects.get_or_create(
        username="demo_employer",
        defaults={
            "first_name": "Demo",
            "last_name": "Employer",
            "email": "employer@example.com",
            "is_staff": True,
            "is_active": True,
            "date_joined": timezone.now(),
            "password": make_password("demo12345"),
        },
    )
    if not created:
        employer.first_name = "Demo"
        employer.last_name = "Employer"
        employer.email = "employer@example.com"
        employer.is_staff = True
        employer.is_active = True
        employer.password = make_password("demo12345")
        employer.save()

    candidate, created = User.objects.get_or_create(
        username="demo_candidate",
        defaults={
            "first_name": "Demo",
            "last_name": "Candidate",
            "email": "candidate@example.com",
            "is_staff": False,
            "is_active": True,
            "date_joined": timezone.now(),
            "password": make_password("demo12345"),
        },
    )
    if not created:
        candidate.first_name = "Demo"
        candidate.last_name = "Candidate"
        candidate.email = "candidate@example.com"
        candidate.is_staff = False
        candidate.is_active = True
        candidate.password = make_password("demo12345")
        candidate.save()

    Profile.objects.update_or_create(
        user=employer,
        defaults={
            "contact": 9876543210,
            "image": "media/pic/aaa.jpg",
            "address": "Demo Business Park, New Delhi",
            "city": "Delhi",
            "member": True,
            "regbus": "Demo Hiring Pvt Ltd",
        },
    )
    Profile.objects.update_or_create(
        user=candidate,
        defaults={
            "contact": 9123456780,
            "image": "media/pic/p.jpeg",
            "address": "42 Sample Street, Pune",
            "city": "Pune",
            "member": True,
            "regbus": "",
        },
    )


def unseed_account_data(apps, schema_editor):
    User = apps.get_model("auth", "User")
    Profile = apps.get_model("account", "Profile")

    users = User.objects.filter(username__in=["demo_employer", "demo_candidate"])
    Profile.objects.filter(user__in=users).delete()
    users.delete()


class Migration(migrations.Migration):

    dependencies = [
        ("account", "0004_alter_profile_id"),
    ]

    operations = [
        migrations.RunPython(seed_account_data, unseed_account_data),
    ]
