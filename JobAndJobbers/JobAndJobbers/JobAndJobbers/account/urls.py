from django.urls import path
from.import views
urlpatterns = [ 
   path("register",views.register ,name="register"),
   path("company_reg",views.company_reg ,name="company_reg"),
   path("login",views.login ,name="login"),
   path("logout",views.logout ,name="logout"),
   path("dashboard",views.dashboard ,name="dashboard"),
   path("editprofile",views.editprofile ,name="editprofile"),
]