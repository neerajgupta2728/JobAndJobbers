from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Profile(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    contact=models.BigIntegerField(null=True)
    image=models.ImageField(upload_to="media/pic")
    address=models.TextField(blank=True)
    city=models.CharField(max_length=25,blank=True)
    updated_on=models.DateTimeField(auto_now=True)
    member=models.BooleanField(default=False)
    regbus=models.CharField(max_length=25,blank=True)
    def __str__(self):
        return self.user.username 
    