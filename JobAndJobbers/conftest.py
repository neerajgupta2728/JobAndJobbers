import pytest
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from Home.models import Categorie, Job, Package, Cart, Order, Payment, Feedback, JobApplication, video_lecture
from account.models import Profile


PNG_BYTES = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc`\x00\x01"
    b"\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
)


@pytest.fixture
def image_file():
    return SimpleUploadedFile("image.png", PNG_BYTES, content_type="image/png")


@pytest.fixture
def text_file():
    return SimpleUploadedFile("document.txt", b"demo-content", content_type="text/plain")


@pytest.fixture
def employer(db, image_file):
    user = User.objects.create_user(
        username="employer",
        password="password123",
        email="employer@example.com",
        is_staff=True,
    )
    Profile.objects.create(
        user=user,
        contact=9999999999,
        image=image_file,
        address="Employer address",
        city="Delhi",
        member=True,
        regbus="Employer Pvt Ltd",
    )
    return user


@pytest.fixture
def candidate(db, image_file):
    user = User.objects.create_user(
        username="candidate",
        password="password123",
        email="candidate@example.com",
    )
    Profile.objects.create(
        user=user,
        contact=8888888888,
        image=image_file,
        address="Candidate address",
        city="Pune",
        member=False,
        regbus="",
    )
    return user


@pytest.fixture
def category(db, image_file):
    return Categorie.objects.create(
        name="Engineering",
        image=image_file,
        description="Engineering jobs",
    )


@pytest.fixture
def second_category(db, image_file):
    return Categorie.objects.create(
        name="Marketing",
        image=image_file,
        description="Marketing jobs",
    )


@pytest.fixture
def job(db, employer, category, image_file):
    return Job.objects.create(
        name="Backend Developer",
        category=category,
        description="Build APIs",
        price=50000,
        image=image_file,
        provider=employer,
        total_positions=5,
    )


@pytest.fixture
def second_job(db, employer, second_category, image_file):
    return Job.objects.create(
        name="Growth Specialist",
        category=second_category,
        description="Own growth",
        price=35000,
        image=image_file,
        provider=employer,
        total_positions=2,
    )


@pytest.fixture
def monthly_package(db):
    return Package.objects.create(
        name="month",
        price=499,
        description="Monthly package",
        is_active=True,
    )


@pytest.fixture
def annual_package(db):
    return Package.objects.create(
        name="annual",
        price=4999,
        description="Annual package",
        is_active=True,
    )


@pytest.fixture
def pending_cart(candidate, monthly_package):
    return Cart.objects.create(user=candidate, package=monthly_package, quantity=2, is_paid=False)


@pytest.fixture
def paid_cart(candidate, annual_package):
    return Cart.objects.create(user=candidate, package=annual_package, quantity=1, is_paid=True)


@pytest.fixture
def lecture(db):
    return video_lecture.objects.create(
        title="Python Basics",
        subject="Python",
        teacher="Teacher One",
        video=SimpleUploadedFile("lecture.mp4", b"video-bytes", content_type="video/mp4"),
        description="Python intro",
    )
