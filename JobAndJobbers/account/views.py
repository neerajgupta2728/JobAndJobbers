from django.shortcuts import render,redirect
from django.contrib.auth.models import User,auth
from django.contrib import messages
from.models import Profile
# Create your views here.
def register(request):
    if request.method=="POST":
        fn=request.POST["fname"]
        ln=request.POST["lname"]
        uid=request.POST["username"]
        cn=request.POST["number"]
        eid=request.POST["email"]
        pas=request.POST["password"]
        cpas=request.POST["conpassword"]
        if(pas==cpas):
            if(User.objects.filter(username=uid)).exists():
                messages.info(request,"Oops! Username already taken.")
                return redirect('register')
            else:
                usr=User.objects.create_user(username=uid,first_name=fn,last_name=ln,email=eid,password=pas)
                usr.save()
                user2=Profile(user=usr,contact=cn)
                user2.save()
                return redirect('HOME')
    return render(request,"register.html")

def company_reg(request):
    if(request.method == "POST"):
        first_name = request.POST['fname']
        last_name = request.POST['lname']
        email = request.POST['cemail']
        user_name = request.POST['cusername']
        password = request.POST['pass']
        confirm_password = request.POST['cpass']
        con = request.POST["phn"]
        
        regbus=request.POST["cname"]
        if (password == confirm_password):
            if User.objects.filter(username=user_name).exists():
                messages.info(request, "Oops! Username already taken.")
                return redirect("about")
            else:
                user = User.objects.create_user(
                    username=user_name, first_name=first_name, last_name=last_name, email=email, password=password)
                if "staff" in request.POST:

                    user.is_staff=True
                    user.save()
                user2 = Profile(user=user, contact=con, regbus=regbus)
                user2.save()
                messages.info(request, "Congrates you are in..")
                return redirect('login')
    return render(request, "register.html")
def login(request):
    if request.method=="POST":
        uid=request.POST["username"]
        pas=request.POST["password"]
        ab=auth.authenticate(username=uid,password=pas)
        if ab!=None:
            auth.login(request,ab)
            return redirect('HOME')
        else:
            messages.info(request,"Oops! worng username and password.")
            return redirect('login')        
    return render(request,"login.html")
def logout(request):
    auth.logout(request)
    return redirect('login')
def dashboard(request):
    dic={}
    prf=Profile.objects.filter(user_id=request.user.id)
    if len(prf)>0:
        display=Profile.objects.get(user_id=request.user.id)
        dic["data"]=display
    return render(request,"dashboard.html",dic)
def editprofile(request):
    dic={}
    prf=Profile.objects.filter(user_id=request.user.id)
    if len(prf)>0:
        display=Profile.objects.get(user_id=request.user.id)
        dic["data"]=display 
    if request.method=="POST":
        fn=request.POST["fname"]
        ln=request.POST["lname"]
        un=request.POST["username"]
        eid=request.POST["email"]
        con=request.POST["number"]
        ad=request.POST["address"]
        user=User.objects.get(id=request.user.id)
        user.username=un
        user.first_name=fn
        user.last_name=ln
        user.email=eid
        user.save()
        display.contact=con
        display.address=ad
        display.save()
        if "img" in request.FILES:
            pic=request.FILES['img']
            display.image=pic
            display.save()

        
    return render(request,"editprofile.html",dic)
    