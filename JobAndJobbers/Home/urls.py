from django.urls import path
from .import views

urlpatterns = [
    path("",views.index,name="HOME"),
    path("Applyform",views.applyform, name="Applyform"),
    path("applyform/<int:cid>/",views.Applyform1, name="Applyform1"),
    path("cart",views.cart, name="cart"),
    path("r_cart",views.r_cart, name="r_cart"),
    path("get_cart_data",views.get_cart_data, name="get_cart_data"),
    path("process_payment",views.process_payment, name="process_payment"),
    path("success_payment",views.success_payment, name="success_payment"),
    path("cancel_payment",views.cancel_payment, name="cancel_payment"),
    path("feedback",views.feedback, name="feedback"),
    path("joblisting/<int:cid>",views.joblisting, name="joblisting"),
    path("video_l",views.video_l,name="video_l"),
    path("joblist",views.joblist, name="joblist"),
    path("addjob",views.addjob,name="addjob"),
    path("price",views.price,name="price"),
    path("aboutus",views.aboutus,name="aboutus"),


    
]
