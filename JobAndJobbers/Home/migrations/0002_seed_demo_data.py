from django.db import migrations


def seed_home_data(apps, schema_editor):
    User = apps.get_model("auth", "User")
    Categorie = apps.get_model("Home", "Categorie")
    Job = apps.get_model("Home", "Job")
    Package = apps.get_model("Home", "Package")
    Cart = apps.get_model("Home", "Cart")
    Order = apps.get_model("Home", "Order")
    Payment = apps.get_model("Home", "Payment")
    Feedback = apps.get_model("Home", "Feedback")
    JobApplication = apps.get_model("Home", "JobApplication")
    VideoLecture = apps.get_model("Home", "video_lecture")

    employer = User.objects.get(username="demo_employer")
    candidate = User.objects.get(username="demo_candidate")

    it_category, _ = Categorie.objects.update_or_create(
        name="Information Technology",
        defaults={
            "image": "media/category/2.jpg",
            "description": "Software, web, and platform engineering roles.",
        },
    )
    education_category, _ = Categorie.objects.update_or_create(
        name="Education",
        defaults={
            "image": "media/category/services-02.jpg",
            "description": "Teaching, mentoring, and training opportunities.",
        },
    )
    marketing_category, _ = Categorie.objects.update_or_create(
        name="Marketing",
        defaults={
            "image": "media/category/large-1.jpg",
            "description": "Digital marketing and growth-oriented openings.",
        },
    )

    Job.objects.update_or_create(
        name="Python Developer",
        provider=employer,
        defaults={
            "category": it_category,
            "description": "Build Django features and maintain backend APIs.",
            "price": 55000,
            "image": "media/job/emplogo5.jpg",
            "total_positions": 4,
        },
    )
    stem_job, _ = Job.objects.update_or_create(
        name="STEM Tutor",
        provider=employer,
        defaults={
            "category": education_category,
            "description": "Teach science and maths modules to online learners.",
            "price": 25000,
            "image": "media/job/emplogo6.jpg",
            "total_positions": 8,
        },
    )
    seo_job, _ = Job.objects.update_or_create(
        name="SEO Specialist",
        provider=employer,
        defaults={
            "category": marketing_category,
            "description": "Own organic growth, audits, and content optimization.",
            "price": 30000,
            "image": "media/job/emplogo9.jpg",
            "total_positions": 3,
        },
    )

    monthly_package, _ = Package.objects.update_or_create(
        name="month",
        defaults={
            "price": 499,
            "description": "Monthly access to premium job applications and resources.",
            "is_active": True,
        },
    )
    annual_package, _ = Package.objects.update_or_create(
        name="annual",
        defaults={
            "price": 4999,
            "description": "Annual membership with discounted premium access.",
            "is_active": True,
        },
    )

    Cart.objects.update_or_create(
        user=candidate,
        package=monthly_package,
        is_paid=False,
        defaults={"quantity": 1},
    )

    order, _ = Order.objects.update_or_create(
        invoice_id="DEMO-INVOICE-001",
        defaults={
            "user": candidate,
            "is_completed": True,
        },
    )
    order.user = candidate
    order.is_completed = True
    order.save()
    order.packages.set([monthly_package, annual_package])

    Payment.objects.update_or_create(
        payment_id="PAY-DEMO-001",
        defaults={
            "user": candidate,
            "order": order,
            "payer_id": "PAYER-DEMO-001",
            "amount": 73.25,
            "currency": "USD",
            "status": "completed",
        },
    )

    Feedback.objects.update_or_create(
        user=candidate,
        subject="Great platform experience",
        defaults={
            "phone": 9123456780,
            "message": "The demo portal is easy to use and the application flow is clear.",
            "rating": "excellent",
        },
    )

    JobApplication.objects.update_or_create(
        user=candidate,
        job=stem_job,
        defaults={
            "resume": "sample-mp4-file.mp4",
            "degree": "iot.jpg",
            "qualification": "B.Tech in Computer Science",
            "status": "selected",
        },
    )
    JobApplication.objects.update_or_create(
        user=candidate,
        job=seo_job,
        defaults={
            "resume": "iot_nPExthH.jpg",
            "degree": "computer-system-architecture-original-imafyyh8zamf6huc.jpeg",
            "qualification": "MBA in Marketing",
            "status": "pending",
        },
    )

    VideoLecture.objects.update_or_create(
        title="Django Interview Preparation",
        defaults={
            "subject": "Python Web Development",
            "teacher": "Ayush Demo",
            "video": "sample-mp4-file.mp4",
            "description": "A sample lecture for interview preparation and concept revision.",
        },
    )


def unseed_home_data(apps, schema_editor):
    Categorie = apps.get_model("Home", "Categorie")
    Job = apps.get_model("Home", "Job")
    Package = apps.get_model("Home", "Package")
    Cart = apps.get_model("Home", "Cart")
    Order = apps.get_model("Home", "Order")
    Payment = apps.get_model("Home", "Payment")
    Feedback = apps.get_model("Home", "Feedback")
    JobApplication = apps.get_model("Home", "JobApplication")
    VideoLecture = apps.get_model("Home", "video_lecture")

    Payment.objects.filter(payment_id="PAY-DEMO-001").delete()
    JobApplication.objects.filter(job__name__in=["STEM Tutor", "SEO Specialist"], user__username="demo_candidate").delete()
    Feedback.objects.filter(subject="Great platform experience", user__username="demo_candidate").delete()
    Cart.objects.filter(user__username="demo_candidate", package__name="month", is_paid=False).delete()
    Order.objects.filter(invoice_id="DEMO-INVOICE-001").delete()
    Job.objects.filter(name__in=["Python Developer", "STEM Tutor", "SEO Specialist"], provider__username="demo_employer").delete()
    Package.objects.filter(name__in=["month", "annual"]).delete()
    Categorie.objects.filter(name__in=["Information Technology", "Education", "Marketing"]).delete()
    VideoLecture.objects.filter(title="Django Interview Preparation").delete()


class Migration(migrations.Migration):

    dependencies = [
        ("account", "0005_seed_demo_data"),
        ("Home", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_home_data, unseed_home_data),
    ]
