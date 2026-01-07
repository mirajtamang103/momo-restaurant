from django.shortcuts import render, redirect
from . models import *
from datetime import datetime
from django.contrib import messages
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
import re
from django.contrib.auth import authenticate, login, logout

from django.contrib.auth.decorators import login_required

# Create your views here.


# @login_required(login_url = 'log_in')
def index(request):
    category = Category.objects.all()
    cateid = request.GET.get("category")

    # cateid is string
    if cateid:
        momo = Momo.objects.filter(category = cateid)
    else:
        momo = Momo.objects.all()

    if request.method == 'POST':
        data = request.POST
        name = data['name']
        email = data['email']
        phone = data['phone']
        message = data['message']
        try:
            contact_message = ContactMessage(name = name, email = email, phone = phone, message = message)
            contact_message.full_clean()
            contact_message.save()
            subject = "Momos Restaurant"
            message = render_to_string('core/msg.html',{
                'name' : name,
                'date' : datetime.now()
            })
            from_email = "tamangmiraj@gmail.com"
            recipient_list = [email]
            send_mail(subject, message, from_email, recipient_list, fail_silently=False)
            

            messages.success(request, f"Hi {name} your form is submitted successfully")
    
            return redirect('index')
        except Exception as e:
            messages.error(request, e)
            return redirect('index')

    context = {
        'category' : category,
        'momo': momo,
        # 'date' : datetime.now()
    }
    return render(request, 'core/index.html', context)


@login_required(login_url = 'log_in')
def contact(request):
    return render(request, 'core/contact.html')


@login_required(login_url = 'log_in')
def menu(request):
    categories = Category.objects.all()
#     [
#     Category(title="Buff"),
#     Category(title="Chicken"),
#     Category(title="Veg")
# ]
    category_momos = []

    for category in categories:
        momo = Momo.objects.filter(category=category).first()
        if momo:
            category_momos.append({
                'category': category,
                'momo': momo
            })
#             [
#     {'category': <Category: Buff>, 'momo': <Momo: Buff Fried Momo>},
#     {'category': <Category: Chicken>, 'momo': <Momo: Chicken Steam Momo>},
#     ...
# ]


    return render(request, 'core/menu.html', {
        'category_momos': category_momos
    })

@login_required(login_url = 'log_in')
def about(request):
    return render(request, 'core/about.html')

@login_required(login_url = 'log_in')
def services(request):
    return render(request, 'core/services.html')


'''
===================

Authentication part: Start
===================
'''

def register(request):
    if request.method == 'POST':
        fname = request.POST['first_name']
        lname = request.POST['last_name']
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        password1 = request.POST['password1']
        if password1 == password:

            error = []
            if User.objects.filter(username = username).exists():
                error.append('Username already exists!!!')
            

            if User.objects.filter(email = email).exists():
                error.append('Email is already exists!!!')
            
            if not re.search(r"(?=.*?[#?!@$%^&*-])",password):
                error.append('Password must contain atleast one special character')
        
            if not re.search(r"[A-Z]", password):
                error.append("Password must contain at least one upper case")
  
            if not re.search(r"\d", password):
                error.append('Password must contain atleast one digit case')

            # check validation at once for all
            # if not re.search(r"^(?=.*?[A-Z])(?=.*?[a-z])(?=.*?[0-9])(?=.*?[#?!@$%^&*-]).{8,}$", password):
            #     error.append("Password must contain alteast one special character, dgit and upper case letter")

            
            try:
                validate_password(password)

                if not error:
                    User.objects.create_user(first_name = fname, last_name = lname, username = username, email = email, password = password)
                    messages.success(request, 'Your account is successfully register!!!')
                    return redirect('log_in')
                else:
                    for i in error:
                        messages.error(request, i)
                    return redirect('register')
            except ValidationError as e:
                for i in e.messages:
                    messages.error(request, i)
                return redirect('register')
        else:
            messages.error(request, 'password and confirm password does not match')
            return redirect('register')
        
    return render(request, 'accounts/register.html')


def terms(request):
    return render(request, 'core/terms.html')

def privacy(request):
    return render(request, 'core/privacy.html')

def support(request):
    return render(request, 'core/support.html')


def log_in(request):

    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']

        # returns on if True or checked(value ticked)
        # else None
        remember_me = request.POST.get('remember_me') 

        if not User.objects.filter(username = username).exists():
            messages.error(request, 'Username is not registered !!!')
            return redirect('log_in')

        # username is already checked so only password will throw None 
        user = authenticate(username = username, password = password)

        # authenticate:
        # returns password if valid credentials
        # else returns None
        if user is not None:
            login(request, user)
            if remember_me:
                request.session.set_expiry(12000000)
            else:
                request.session.set_expiry(0)
            
            # for redirection to login protected page after login#
            next = request.POST.get('next', '') # /menu/
            return redirect(next if next else 'index')
        else:
            # password errror
            messages.error(request, "Incorrect password")
            return redirect('log_in')
        
    # for redirection to login protected page after login
    next = request.GET.get('next', '') # /menu/

    return render(request, 'accounts/login.html', { 'next' : next })


def log_out(request):
    logout(request)
    return redirect('log_in')


from django.contrib.auth.forms import PasswordChangeForm
@login_required(login_url = 'log_in')
def change_password(request):
    form = PasswordChangeForm(user = request.user)
    if request.method == 'POST':
        form = PasswordChangeForm(user = request.user, data = request.POST)

        # checks old password and validation for new password
        if form.is_valid():
            form.save()
            return redirect('log_in')
    return render(request, 'accounts/password_change.html', {'form' : form})
'''
===================

Authentication part: End
===================
'''