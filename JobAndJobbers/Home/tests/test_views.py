import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from Home.models import Cart, Feedback, Job, JobApplication, Order, Payment


pytestmark = pytest.mark.django_db


def test_index_renders_categories_in_name_order(client, category, second_category):
    response = client.get(reverse("HOME"))

    assert response.status_code == 200
    assert "index.html" in [template.name for template in response.templates]
    categories = list(response.context["categories"])
    assert category in categories
    assert second_category in categories
    assert categories == sorted(categories, key=lambda item: item.name)


def test_applyform_get_for_anonymous_user_shows_jobs_only(client, job, second_job):
    response = client.get(reverse("Applyform"))

    assert response.status_code == 200
    assert "applyform.html" in [template.name for template in response.templates]
    jobs = list(response.context["jobs"])
    assert job in jobs
    assert second_job in jobs
    assert "applications" not in response.context


def test_applyform_get_for_authenticated_user_includes_existing_applications(client, candidate, job, text_file):
    application = JobApplication.objects.create(
        user=candidate,
        job=job,
        qualification="BCA",
        resume=text_file,
        degree=SimpleUploadedFile("degree.txt", b"degree", content_type="text/plain"),
    )
    client.force_login(candidate)

    response = client.get(reverse("Applyform"))

    assert response.status_code == 200
    assert list(response.context["applications"]) == [application]


def test_applyform_post_creates_application_with_uploaded_files(client, candidate, job):
    client.force_login(candidate)

    response = client.post(
        reverse("Applyform"),
        data={
            "jid": str(job.id),
            "qualifi": "B.Tech",
            "CV": SimpleUploadedFile("resume.txt", b"resume", content_type="text/plain"),
            "Degree": SimpleUploadedFile("degree.txt", b"degree", content_type="text/plain"),
        },
    )

    assert response.status_code == 200
    application = JobApplication.objects.get(user=candidate, job=job)
    assert application.qualification == "B.Tech"
    assert application.resume.name.startswith("resumes/resume")
    assert application.resume.name.endswith(".txt")
    assert application.degree.name.startswith("degrees/degree")
    assert application.degree.name.endswith(".txt")


def test_applyform1_filters_jobs_by_category(client, category, second_category, job, second_job):
    response = client.get(reverse("Applyform1", args=[category.id]))

    assert response.status_code == 200
    assert list(response.context["jobs"]) == [job]
    assert second_job.category == second_category


def test_cart_anonymous_user_receives_login_message(client):
    response = client.get(reverse("cart"))

    assert response.status_code == 200
    assert response.context["msg"] == "Please login first"


def test_cart_authenticated_user_lists_only_unpaid_items(client, candidate, pending_cart, paid_cart):
    client.force_login(candidate)

    response = client.get(reverse("cart"))

    assert response.status_code == 200
    assert list(response.context["items"]) == [pending_cart]


def test_cart_post_adds_new_item_for_authenticated_user(client, candidate, monthly_package):
    client.force_login(candidate)

    response = client.post(reverse("cart"), {"pid": monthly_package.id, "qty": 3})

    assert response.status_code == 200
    assert response.context["msg"] == "Added to cart"
    cart_item = Cart.objects.get(user=candidate, package=monthly_package, is_paid=False)
    assert cart_item.quantity == 3


def test_cart_post_duplicate_item_does_not_create_second_row(client, candidate, pending_cart):
    client.force_login(candidate)

    response = client.post(reverse("cart"), {"pid": pending_cart.package.id, "qty": 5})

    assert response.status_code == 200
    assert response.context["msg"] == "Item already in cart"
    assert Cart.objects.filter(user=candidate, package=pending_cart.package, is_paid=False).count() == 1


def test_r_cart_deletes_item_and_returns_plain_response(client, pending_cart):
    response = client.get(reverse("r_cart"), {"delete_cart": pending_cart.id})

    assert response.status_code == 200
    assert response.content == b"1"
    assert not Cart.objects.filter(id=pending_cart.id).exists()


def test_get_cart_data_returns_quantity_and_total_for_request_user(client, candidate, monthly_package, annual_package):
    client.force_login(candidate)
    Cart.objects.create(user=candidate, package=monthly_package, quantity=2, is_paid=False)
    Cart.objects.create(user=candidate, package=annual_package, quantity=1, is_paid=False)
    Cart.objects.create(user=candidate, package=monthly_package, quantity=10, is_paid=True)

    response = client.get(reverse("get_cart_data"))

    assert response.status_code == 200
    assert response.json() == {
        "quan": 3,
        "tot": (monthly_package.price * 2) + annual_package.price,
    }


def test_success_payment_renders_template(client):
    response = client.get(reverse("success_payment"))

    assert response.status_code == 200
    assert "success_payment.html" in [template.name for template in response.templates]


def test_cancel_payment_renders_template(client):
    response = client.get(reverse("cancel_payment"))

    assert response.status_code == 200
    assert "cancel_payment.html" in [template.name for template in response.templates]


def test_process_payment_creates_order_and_builds_paypal_form(
    client,
    candidate,
    monthly_package,
    annual_package,
    monkeypatch,
    settings,
):
    client.force_login(candidate)
    Cart.objects.create(user=candidate, package=monthly_package, quantity=2, is_paid=False)
    Cart.objects.create(user=candidate, package=annual_package, quantity=1, is_paid=False)
    settings.PAYPAL_RECEIVER_EMAIL = "payments@example.com"

    captured = {}

    class DummyPayPalForm:
        def __init__(self, initial):
            captured["initial"] = initial
            self.initial = initial

        def render(self):
            return "<form>paypal</form>"

    monkeypatch.setattr("Home.views.PayPalPaymentsForm", DummyPayPalForm)
    monkeypatch.setattr("Home.views.uuid.uuid4", lambda: "fixed-invoice-id")

    response = client.get(reverse("process_payment"))

    assert response.status_code == 200
    assert "process_payment.html" in [template.name for template in response.templates]
    order = Order.objects.get(user=candidate, invoice_id="fixed-invoice-id")
    assert set(order.packages.all()) == {monthly_package, annual_package}
    assert captured["initial"] == {
        "business": "payments@example.com",
        "amount": str(((monthly_package.price * 2) + annual_package.price) / 75),
        "item_name": ", ".join([monthly_package.name, annual_package.name]),
        "invoice": "fixed-invoice-id",
        "currency_code": "USD",
        "notify_url": "http://127.0.0.1:8000/paypal/ipn/",
        "return_url": "http://127.0.0.1:8000/success/",
        "cancel_return": "http://127.0.0.1:8000/cancel/",
    }
    assert isinstance(response.context["form"], DummyPayPalForm)


def test_feedback_get_renders_contact_page(client):
    response = client.get(reverse("feedback"))

    assert response.status_code == 200
    assert "contact-us.html" in [template.name for template in response.templates]


def test_feedback_post_creates_feedback_for_authenticated_user(client, candidate):
    client.force_login(candidate)

    response = client.post(
        reverse("feedback"),
        {
            "phone": "9999999999",
            "subject": "Platform UX",
            "message": "Works well.",
            "rate": "excellent",
        },
    )

    assert response.status_code == 200
    assert response.context["msg"] == "Feedback submitted!"
    feedback = Feedback.objects.get(user=candidate, subject="Platform UX")
    assert feedback.message == "Works well."
    assert feedback.rating == "excellent"


def test_joblisting_returns_jobs_for_selected_category(client, category, second_category, job, second_job):
    response = client.get(reverse("joblisting", args=[category.id]))

    assert response.status_code == 200
    assert list(response.context["jobs"]) == [job]
    assert second_job.category == second_category


def test_addjob_get_returns_categories(client, employer, category, second_category):
    client.force_login(employer)

    response = client.get(reverse("addjob"))

    assert response.status_code == 200
    categories = set(response.context["categories"])
    assert category in categories
    assert second_category in categories


def test_addjob_post_creates_job_for_logged_in_provider(client, employer, category):
    client.force_login(employer)

    response = client.post(
        reverse("addjob"),
        data={
            "ser_name": "Platform Engineer",
            "categ": category.id,
            "price": 72000,
            "desc": "Own platform reliability.",
            "jbs": 6,
            "ser_img": SimpleUploadedFile("job.png", b"png-bytes", content_type="image/png"),
        },
    )

    assert response.status_code == 200
    job = Job.objects.get(name="Platform Engineer")
    assert job.provider == employer
    assert job.category == category
    assert job.price == 72000
    assert job.total_positions == 6


def test_joblist_returns_all_jobs_ordered_by_category(client, category, second_category, job, second_job):
    response = client.get(reverse("joblist"))

    assert response.status_code == 200
    jobs = list(response.context["jobs"])
    assert job in jobs
    assert second_job in jobs
    assert jobs == sorted(jobs, key=lambda item: item.category_id)


def test_video_l_returns_all_lectures(client, lecture):
    response = client.get(reverse("video_l"))

    assert response.status_code == 200
    assert lecture in list(response.context["videos"])


def test_price_returns_available_packages(client, monthly_package, annual_package):
    response = client.get(reverse("price"))

    assert response.status_code == 200
    packages = set(response.context["data"])
    assert monthly_package in packages
    assert annual_package in packages


def test_aboutus_renders_template(client):
    response = client.get(reverse("aboutus"))

    assert response.status_code == 200
    assert "about-us.html" in [template.name for template in response.templates]


def test_process_payment_persists_no_payment_record_on_render(client, candidate, monthly_package, monkeypatch):
    client.force_login(candidate)
    Cart.objects.create(user=candidate, package=monthly_package, quantity=1, is_paid=False)
    payment_count_before = Payment.objects.count()

    class DummyPayPalForm:
        def __init__(self, initial):
            self.initial = initial

        def render(self):
            return "<form>paypal</form>"

    monkeypatch.setattr("Home.views.PayPalPaymentsForm", DummyPayPalForm)
    monkeypatch.setattr("Home.views.uuid.uuid4", lambda: "invoice-no-payment")

    client.get(reverse("process_payment"))

    assert Order.objects.filter(invoice_id="invoice-no-payment").exists()
    assert Payment.objects.count() == payment_count_before
