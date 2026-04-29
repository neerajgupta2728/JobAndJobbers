from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.contrib.auth.models import User
from .models import (
    Categorie, Job, Cart, Order,
    JobApplication, Feedback, video_lecture, Package
)
from django.conf import settings
from paypal.standard.forms import PayPalPaymentsForm
import uuid


# ✅ Home
def index(request):
    categories = Categorie.objects.all().order_by("name")
    return render(request, "index.html", {"categories": categories})


# ✅ Apply Job
def applyform(request):
    data = {}
    jobs = Job.objects.all()
    data["jobs"] = jobs

    if request.user.is_authenticated:
        data["applications"] = JobApplication.objects.filter(user=request.user)

        if request.method == "POST":
            job_id = request.POST.get("jid")
            qualification = request.POST.get("qualifi")

            job = get_object_or_404(Job, id=job_id)

            app = JobApplication.objects.create(
                user=request.user,
                job=job,
                qualification=qualification
            )

            if "CV" in request.FILES:
                app.resume = request.FILES["CV"]

            if "Degree" in request.FILES:
                app.degree = request.FILES["Degree"]

            app.save()

    return render(request, "applyform.html", data)


# ✅ Filter jobs by category
def Applyform1(request, cid):
    cat = get_object_or_404(Categorie, id=cid)
    jobs = Job.objects.filter(category=cat)
    return render(request, "applyform.html", {"jobs": jobs})


# ✅ Cart
def cart(request):
    data = {}

    if not request.user.is_authenticated:
        data["msg"] = "Please login first"
        return render(request, "faqs.html", data)

    items = Cart.objects.filter(user=request.user, is_paid=False)
    data["items"] = items

    if request.method == "POST":
        pid = request.POST.get("pid")
        qty = int(request.POST.get("qty", 1))

        exists = Cart.objects.filter(
            user=request.user,
            package_id=pid,
            is_paid=False
        ).exists()

        if exists:
            data["msg"] = "Item already in cart"
        else:
            package = get_object_or_404(Package, id=pid)

            Cart.objects.create(
                user=request.user,
                package=package,
                quantity=qty
            )
            data["msg"] = "Added to cart"

    return render(request, "faqs.html", data)


# ✅ Remove cart item
def r_cart(request):
    cid = request.GET.get("delete_cart")
    if cid:
        Cart.objects.filter(id=cid).delete()
    return HttpResponse(1)


# ✅ Cart summary
def get_cart_data(request):
    items = Cart.objects.filter(user=request.user, is_paid=False)

    total = 0
    qty = 0

    for i in items:
        total += i.package.price * i.quantity
        qty += i.quantity

    return JsonResponse({"quan": qty, "tot": total})


# ✅ Payment success
def success_payment(request):
    return render(request, "success_payment.html")


# ✅ Payment cancel
def cancel_payment(request):
    return render(request, "cancel_payment.html")


# ✅ Process PayPal Payment
def process_payment(request):
    items = Cart.objects.filter(user=request.user, is_paid=False)

    total = 0
    names = []

    for i in items:
        total += i.package.price * i.quantity
        names.append(i.package.name)

    invoice = str(uuid.uuid4())

    paypal_dict = {
        "business": settings.PAYPAL_RECEIVER_EMAIL,
        "amount": str(total / 75),  # INR → USD approx
        "item_name": ", ".join(names),
        "invoice": invoice,
        "currency_code": "USD",
        "notify_url": "http://127.0.0.1:8000/paypal/ipn/",
        "return_url": "http://127.0.0.1:8000/success/",
        "cancel_return": "http://127.0.0.1:8000/cancel/",
    }

    # ✅ Create Order
    order = Order.objects.create(
        user=request.user,
        invoice_id=invoice
    )
    order.packages.set([i.package for i in items])

    form = PayPalPaymentsForm(initial=paypal_dict)

    return render(request, "process_payment.html", {"form": form})


# ✅ Feedback
def feedback(request):
    data = {}

    if request.method == "POST":
        Feedback.objects.create(
            user=request.user,
            phone=request.POST.get("phone"),
            subject=request.POST.get("subject"),
            message=request.POST.get("message"),
            rating=request.POST.get("rate"),
        )

        data["msg"] = "Feedback submitted!"

    return render(request, "contact-us.html", data)


# ✅ Job listing
def joblisting(request, cid):
    category = get_object_or_404(Categorie, id=cid)
    jobs = Job.objects.filter(category=category)
    return render(request, "job-listing.html", {"jobs": jobs})


# ✅ Add Job
def addjob(request):
    categories = Categorie.objects.all()

    if request.method == "POST":
        job = Job.objects.create(
            name=request.POST.get("ser_name"),
            category_id=request.POST.get("categ"),
            price=request.POST.get("price"),
            description=request.POST.get("desc"),
            total_positions=request.POST.get("jbs"),
            provider=request.user
        )

        if "ser_img" in request.FILES:
            job.image = request.FILES["ser_img"]
            job.save()

    return render(request, "addservice.html", {"categories": categories})


# ✅ All jobs
def joblist(request):
    jobs = Job.objects.all().order_by("category")
    return render(request, "job-listing.html", {"jobs": jobs})


# ✅ Videos
def video_l(request):
    videos = video_lecture.objects.all()
    return render(request, "index3.html", {"videos": videos})


# ✅ Pricing
def price(request):
    packages = Package.objects.all()
    return render(request, "pricing.html", {"data": packages})


def aboutus(request):
    return render(request, "about-us.html")