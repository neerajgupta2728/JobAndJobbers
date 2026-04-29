from decimal import Decimal
from pathlib import Path
import uuid

from django.conf import settings
from django.contrib.auth.models import User
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from Home.models import (
    Cart,
    Categorie,
    Feedback,
    Job,
    JobApplication,
    Order,
    Package,
    Payment,
    video_lecture,
)
from account.models import Profile


PNG_BYTES = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc`\x00\x01"
    b"\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)


def save_if_missing(file_field, name, content):
    if not file_field:
        file_field.save(name, ContentFile(content), save=False)


class Command(BaseCommand):
    help = "Seed demo data for all project models."

    def handle(self, *args, **options):
        Path(settings.MEDIA_ROOT).mkdir(parents=True, exist_ok=True)

        staff_user, _ = User.objects.get_or_create(
            username="demo_employer",
            defaults={
                "first_name": "Demo",
                "last_name": "Employer",
                "email": "employer@example.com",
                "is_staff": True,
            },
        )
        staff_user.is_staff = True
        if not staff_user.email:
            staff_user.email = "employer@example.com"
        staff_user.set_password("demo12345")
        staff_user.save()

        candidate_user, _ = User.objects.get_or_create(
            username="demo_candidate",
            defaults={
                "first_name": "Demo",
                "last_name": "Candidate",
                "email": "candidate@example.com",
            },
        )
        if not candidate_user.email:
            candidate_user.email = "candidate@example.com"
        candidate_user.set_password("demo12345")
        candidate_user.save()

        employer_profile, _ = Profile.objects.get_or_create(
            user=staff_user,
            defaults={
                "contact": 9876543210,
                "address": "Demo Business Park, New Delhi",
                "city": "Delhi",
                "member": True,
                "regbus": "Demo Hiring Pvt Ltd",
            },
        )
        save_if_missing(employer_profile.image, "media/pic/demo-employer.png", PNG_BYTES)
        employer_profile.save()

        candidate_profile, _ = Profile.objects.get_or_create(
            user=candidate_user,
            defaults={
                "contact": 9123456780,
                "address": "42 Sample Street, Pune",
                "city": "Pune",
                "member": True,
            },
        )
        save_if_missing(candidate_profile.image, "media/pic/demo-candidate.png", PNG_BYTES)
        candidate_profile.save()

        categories = []
        category_specs = [
            ("Information Technology", "Software, web, and platform engineering roles."),
            ("Education", "Teaching, mentoring, and training opportunities."),
            ("Marketing", "Digital marketing and growth-oriented openings."),
        ]
        for index, (name, description) in enumerate(category_specs, start=1):
            category, _ = Categorie.objects.get_or_create(
                name=name,
                defaults={"description": description},
            )
            if not category.description:
                category.description = description
            save_if_missing(category.image, f"category/demo-category-{index}.png", PNG_BYTES)
            category.save()
            categories.append(category)

        jobs = []
        job_specs = [
            ("Python Developer", categories[0], 55000, 4, "Build Django features and maintain backend APIs."),
            ("STEM Tutor", categories[1], 25000, 8, "Teach science and maths modules to online learners."),
            ("SEO Specialist", categories[2], 30000, 3, "Own organic growth, audits, and content optimization."),
        ]
        for index, (name, category, price, total_positions, description) in enumerate(job_specs, start=1):
            job, _ = Job.objects.get_or_create(
                name=name,
                category=category,
                provider=staff_user,
                defaults={
                    "description": description,
                    "price": price,
                    "total_positions": total_positions,
                },
            )
            job.description = description
            job.price = price
            job.total_positions = total_positions
            save_if_missing(job.image, f"jobs/demo-job-{index}.png", PNG_BYTES)
            job.save()
            jobs.append(job)

        monthly_package, _ = Package.objects.get_or_create(
            name="month",
            defaults={
                "price": 499,
                "description": "Monthly access to premium job applications and resources.",
                "is_active": True,
            },
        )
        annual_package, _ = Package.objects.get_or_create(
            name="annual",
            defaults={
                "price": 4999,
                "description": "Annual membership with discounted premium access.",
                "is_active": True,
            },
        )
        monthly_package.description = "Monthly access to premium job applications and resources."
        annual_package.description = "Annual membership with discounted premium access."
        monthly_package.is_active = True
        annual_package.is_active = True
        monthly_package.save()
        annual_package.save()

        cart_item, _ = Cart.objects.get_or_create(
            user=candidate_user,
            package=monthly_package,
            is_paid=False,
            defaults={"quantity": 1},
        )
        cart_item.quantity = 1
        cart_item.save()

        order, _ = Order.objects.get_or_create(
            user=candidate_user,
            invoice_id="DEMO-INVOICE-001",
            defaults={"is_completed": True},
        )
        order.is_completed = True
        order.save()
        order.packages.set([monthly_package, annual_package])

        Payment.objects.get_or_create(
            user=candidate_user,
            order=order,
            payment_id="PAY-DEMO-001",
            defaults={
                "payer_id": "PAYER-DEMO-001",
                "amount": float(Decimal("73.25")),
                "currency": "USD",
                "status": "completed",
            },
        )

        Feedback.objects.get_or_create(
            user=candidate_user,
            subject="Great platform experience",
            defaults={
                "phone": 9123456780,
                "message": "The demo portal is easy to use and the application flow is clear.",
                "rating": "excellent",
            },
        )

        resume_name = f"resumes/demo-resume-{uuid.uuid4().hex[:8]}.txt"
        degree_name = f"degrees/demo-degree-{uuid.uuid4().hex[:8]}.txt"
        application, created = JobApplication.objects.get_or_create(
            user=candidate_user,
            job=jobs[0],
            defaults={
                "qualification": "B.Tech in Computer Science",
                "status": "selected",
            },
        )
        application.qualification = "B.Tech in Computer Science"
        application.status = "selected"
        if created or not application.resume:
            application.resume.save(
                resume_name,
                ContentFile(b"Demo resume content for seeded application."),
                save=False,
            )
        if created or not application.degree:
            application.degree.save(
                degree_name,
                ContentFile(b"Demo degree document for seeded application."),
                save=False,
            )
        application.save()

        lecture, _ = video_lecture.objects.get_or_create(
            title="Django Interview Preparation",
            defaults={
                "subject": "Python Web Development",
                "teacher": "Ayush Demo",
                "description": "A sample lecture for interview preparation and concept revision.",
            },
        )
        lecture.subject = "Python Web Development"
        lecture.teacher = "Ayush Demo"
        lecture.description = "A sample lecture for interview preparation and concept revision."
        if not lecture.video:
            lecture.video.save(
                "videos/demo-lecture.mp4",
                ContentFile(b"Demo MP4 placeholder content"),
                save=False,
            )
        lecture.save()

        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))
        self.stdout.write("Users: demo_employer / demo12345, demo_candidate / demo12345")
