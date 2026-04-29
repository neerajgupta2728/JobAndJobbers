from django.db import models
from django.contrib.auth.models import User


class Categorie(models.Model):
    name = models.CharField(max_length=50)
    image = models.ImageField(upload_to="category/", blank=True, null=True)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Job(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey(Categorie, on_delete=models.CASCADE)
    description = models.TextField()
    price = models.IntegerField(default=0)
    image = models.ImageField(upload_to="jobs/", default="jobs/default.jpg")
    provider = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'is_staff': True})
    total_positions = models.IntegerField(default=10)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


PACKAGE_CHOICES = (
    ("month", "Monthly"),
    ("annual", "Annual"),
)


class Package(models.Model):
    name = models.CharField(max_length=10, choices=PACKAGE_CHOICES, default="month")
    price = models.IntegerField(default=1000)
    description = models.TextField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} - {self.price}"


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    package = models.ForeignKey(Package, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.package.name}"


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    packages = models.ManyToManyField(Package)
    invoice_id = models.CharField(max_length=200)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


class Payment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, null=True, blank=True)

    payment_id = models.CharField(max_length=200)
    payer_id = models.CharField(max_length=200, null=True, blank=True)

    amount = models.FloatField()
    currency = models.CharField(max_length=10, default="USD")
    status = models.CharField(max_length=50)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.payment_id


RATING_CHOICES = (
    ("poor", "Poor"),
    ("bad", "Bad"),
    ("fine", "Fine"),
    ("very_good", "Very Good"),
    ("excellent", "Excellent"),
)


class Feedback(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    phone = models.BigIntegerField()
    subject = models.CharField(max_length=100)
    message = models.TextField()
    rating = models.CharField(max_length=20, choices=RATING_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username


class JobApplication(models.Model):
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("selected", "Selected"),
        ("rejected", "Rejected"),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    resume = models.FileField(upload_to="resumes/")
    degree = models.FileField(upload_to="degrees/")
    qualification = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.job.name}"


class video_lecture(models.Model):
    title = models.CharField(max_length=200)
    subject = models.CharField(max_length=200)
    teacher = models.CharField(max_length=200)
    video = models.FileField(upload_to="videos/")
    description = models.TextField()

    def __str__(self):
        return self.title