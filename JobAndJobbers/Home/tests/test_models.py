import pytest
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone

from Home.models import Cart, Categorie, Feedback, Job, JobApplication, Order, Package, Payment, video_lecture
from account.models import Profile


pytestmark = pytest.mark.django_db


def test_categorie_str_returns_name(category):
    assert str(category) == "Engineering"


def test_categorie_sets_created_at_on_create(category):
    assert category.created_at is not None
    assert category.created_at <= timezone.now()


def test_job_str_returns_name(job):
    assert str(job) == "Backend Developer"


def test_job_defaults_apply_when_optional_values_not_overridden(employer, category):
    job = Job.objects.create(
        name="Defaulted Job",
        category=category,
        description="Has defaults",
        provider=employer,
    )

    assert job.price == 0
    assert job.total_positions == 10
    assert job.image.name == "jobs/default.jpg"
    assert job.updated_at is not None


def test_package_str_and_display_value(monthly_package, annual_package):
    assert str(monthly_package) == "month - 499"
    assert monthly_package.get_name_display() == "Monthly"
    assert annual_package.get_name_display() == "Annual"


def test_package_defaults_when_created_without_explicit_values():
    package = Package.objects.create(description="Default package")

    assert package.name == "month"
    assert package.price == 1000
    assert package.is_active is True


def test_cart_str_includes_username_and_package_name(pending_cart):
    assert str(pending_cart) == "candidate - month"


def test_cart_defaults_when_created_minimally(candidate, monthly_package):
    cart = Cart.objects.create(user=candidate, package=monthly_package)

    assert cart.quantity == 1
    assert cart.is_paid is False
    assert cart.created_at is not None


def test_order_str_returns_username(candidate, monthly_package, annual_package):
    order = Order.objects.create(user=candidate, invoice_id="INV-001")
    order.packages.set([monthly_package, annual_package])

    assert str(order) == "candidate"
    assert set(order.packages.all()) == {monthly_package, annual_package}
    assert order.is_completed is False
    assert order.created_at is not None


def test_payment_str_returns_payment_id(candidate, monthly_package):
    order = Order.objects.create(user=candidate, invoice_id="INV-100")
    order.packages.add(monthly_package)
    payment = Payment.objects.create(
        user=candidate,
        order=order,
        payment_id="PAY-100",
        payer_id="PAYER-100",
        amount=12.5,
        currency="USD",
        status="completed",
    )

    assert str(payment) == "PAY-100"
    assert payment.created_at is not None


def test_feedback_str_returns_username(candidate):
    feedback = Feedback.objects.create(
        user=candidate,
        phone=9999999999,
        subject="Subject",
        message="Feedback body",
        rating="excellent",
    )

    assert str(feedback) == "candidate"
    assert feedback.get_rating_display() == "Excellent"
    assert feedback.created_at is not None


def test_job_application_str_and_default_status(candidate, job):
    application = JobApplication.objects.create(
        user=candidate,
        job=job,
        resume=SimpleUploadedFile("resume.txt", b"resume", content_type="text/plain"),
        degree=SimpleUploadedFile("degree.txt", b"degree", content_type="text/plain"),
        qualification="B.Tech",
    )

    assert str(application) == "candidate - Backend Developer"
    assert application.status == "pending"
    assert application.get_status_display() == "Pending"
    assert application.applied_at is not None


def test_video_lecture_str_returns_title(lecture):
    assert str(lecture) == "Python Basics"


def test_profile_str_returns_username(candidate):
    profile = Profile.objects.get(user=candidate)

    assert str(profile) == "candidate"
    assert profile.member is False
    assert profile.updated_on is not None


def test_profile_defaults_when_created_minimally(image_file):
    user = User.objects.create_user(username="profile_min", password="password123")
    profile = Profile.objects.create(
        user=user,
        image=image_file,
    )

    assert profile.contact is None
    assert profile.address == ""
    assert profile.city == ""
    assert profile.member is False
    assert profile.regbus == ""


def test_cascade_delete_category_removes_related_jobs(employer, category, image_file):
    job = Job.objects.create(
        name="Category Bound Job",
        category=category,
        description="Depends on category",
        provider=employer,
        image=image_file,
    )

    category.delete()

    assert not Job.objects.filter(id=job.id).exists()


def test_cascade_delete_job_removes_related_applications(candidate, job):
    application = JobApplication.objects.create(
        user=candidate,
        job=job,
        resume=SimpleUploadedFile("resume.txt", b"resume", content_type="text/plain"),
        degree=SimpleUploadedFile("degree.txt", b"degree", content_type="text/plain"),
        qualification="MCA",
    )

    job.delete()

    assert not JobApplication.objects.filter(id=application.id).exists()


def test_cascade_delete_order_removes_related_payment(candidate, monthly_package):
    order = Order.objects.create(user=candidate, invoice_id="INV-CASCADE")
    order.packages.add(monthly_package)
    payment = Payment.objects.create(
        user=candidate,
        order=order,
        payment_id="PAY-CASCADE",
        amount=10.0,
        status="completed",
    )

    order.delete()

    assert not Payment.objects.filter(id=payment.id).exists()
