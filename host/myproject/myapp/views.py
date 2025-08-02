from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages
from unicodedata import category
from django.db.models import Count

from .models import *

from django.utils.crypto import get_random_string # type: ignore
from django.core.mail import send_mail # type: ignore

# Create your views here.
def index(re):
    return render(re,'index.html')

# Create your views here.
def shop(re):
    return render (re,'shop.html')

def testimonial(re):
    return render(re,'testimonial.html')

def contact(re):
    return render(re,'contact.html')

def why(re):
    return render(re,'why.html')

def registeration(re):
        if re.method == 'POST':
            name = re.POST['Name']
            email = re.POST['Email']
            phone = re.POST['Phoneno']
            username = re.POST['username']
            password = re.POST['password']
            confirmpassword = re.POST['confirmepassword']

            if Register.objects.filter(username=username).exists():
                messages.error(re, 'Username already exists')
            elif Register.objects.filter(email=email).exists():
                messages.error(re, 'Email already exists')
            elif password != confirmpassword:
                messages.error(re, 'Passwords do not match')
            else:
                Register.objects.create(name=name, email=email, phone_num=phone, username=username, password=password)
                messages.success(re, 'Registration successful')
                return redirect(index)
        return render(re, 'register.html')

def login(request):
    if request.method=='POST':
        n = request.POST['username']
        m = request.POST['password']

        if n == 'admin' and m == 'admin123':
            request.session['adminid'] = n
            return redirect(adminhome)

        try:
            data = Register.objects.get(username=n)
            if data.password == m:
                request.session['userid'] = n
                return redirect(userhome)
            else:
                messages.error(request,"invalid password")
                return render(request,'login.html')
        except:
                messages.error(request,"user does not exist")
                return render(request,'login.html')
    return render(request,"login.html")

def userhome(re):
    return render (re,'userhome.html')

def adminhome(re):
    return render(re,'adminhome.html')

def logout(re):
    if 'userid' in re.session or 'adminid' in re.session:
        re.session.flush()
        return redirect(login)
    return redirect(login)

def logout(re):
    if 'userid' in re.session or 'adminid' in re.session:
        re.session.flush()
        return redirect(login)
    return redirect(login)



from .models import *


def product(re):
    if re.method=='POST':
        a=re.POST['pro_name']
        b=int(re.POST['price'])
        c=re.POST['description']
        e=re.POST['category']
        d= re.FILES['image']
        Product.objects.create(pro_name=a,price=b,description=c,category=e,image=d).save()
        return redirect(admin_display)
    return render(re,'product.html')

def admin_display(re):
    if 'adminid' in re.session:
        data=Product.objects.all()
        return render(re,'display.html',{'pro':data})
    return redirect(login)

def updatepro(re,id):
    data=Product.objects.get(pk=id)
    if re.method=='POST':
        a = re.POST['pro_name']
        b = int(re.POST['price'])
        c = re.POST['description']
        d = re.FILES['image']
        Product.objects.filter(pk=id).update(pro_name=a,price=b,description=c,image=d)
        return redirect(admin_display)
    return render(re,'update.html',{'data':data})


def deletepro(re,id):
    pro=Product.objects.get(pk=id)
    pro.delete()
    return redirect(admin_display)



def userproduct(re):
    category = re.GET.get('category')
    if category:
        data= Product.objects.filter(category=category)
    else:
        data = Product.objects.all()
    categories = Product.objects.values_list('category',flat=True).distinct()
    return render(re,'userproduct.html',{'products':data,'categories':categories})

def addcart(re,id):
    if 'userid' in re.session:
        user=Register.objects.get(username=re.session['userid'])
        data=Product.objects.get(pk=id)
        if cart.objects.filter(pro_details=data,user_details=user).exists():
            d=cart.objects.get(pro_details=data,user_details=user)
            d.Qty+=1
            d.save()
            messages.success(re, f"{data.pro_name} quantity increased in your cart!")
            return redirect(userproduct)
        else:
            cart.objects.create(pro_details=data,user_details=user,total_price=data.price).save()
            messages.success(re, f"{data.pro_name} added to your cart!")
            return redirect(userproduct)



def view_cart(re):
    user = Register.objects.get(username=re.session['userid'])
    data = cart.objects.filter(user_details=user)
    total=0
    Qty=0
    for i in data:
        i.total_price=i.pro_details.price * i.Qty
        total +=i.total_price
        Qty += 1
    return render(re,'cart.html',{'products':data,'total':total,'Qty':Qty})


def incre(re,id):
    if 'userid' in re.session:
        data=cart.objects.get(pk=id)
        data.Qty +=1
        data.total_price = data.Qty * data.pro_details.price
        data.save()
        return redirect(view_cart)
    return redirect(userhome)

def decr(re,id):
    if 'userid' in re.session:
        data=cart.objects.get(pk=id)
        data.Qty -=1
        data.total_price = data.Qty * data.pro_details.price
        data.save()
        return redirect(view_cart)
    return redirect(userhome)

def remove_from_cart(re,id):
    cart.objects.filter(id=id).delete()
    messages.success(re,"remove from cart")
    return redirect(view_cart)

'''def remove_from_cart(request):
    if request.method == 'POST':
        cart_id = request.POST.get('cart_id')

        try:
            cart_item = cart.objects.get(id=cart_id)
            user = cart_item.user_details
            cart_item.delete()

            # Recalculate grand total
            all_items = cart.objects.filter(user_details=user)
            grand_total = sum(item.Qty*item.pro_details.price for item in all_items)

            return JsonResponse({'success': True, 'grand_total': grand_total})

        except cart.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Item not found'})

    return redirect(view_cart)'''

def add_to_wishlist(re,id):
    if 'userid' in re.session:
        user=Register.objects.get(username=re.session['userid'])
        data=Product.objects.get(pk=id)
        if Wishlist.objects.filter(product=data,user=user).exists():
            return redirect(Wishlist)
        else:
            Wishlist.objects.create(product=data,user=user).save()
            return redirect(userproduct)

def wishlist_view(re):
    user=Register.objects.get(username=re.session['userid'])
    product=Wishlist.objects.filter(user=user)
    return render(re,'wishlist.html',{'products':product})

def remove_from_wishlist(re,id):
    Wishlist.objects.filter(id=id).delete()
    return redirect(wishlist_view)

def checkout(request):
    if 'userid' not in request.session:
        return redirect('login')

    username = request.session['userid']
    user = Register.objects.get(username=username)
    items = cart.objects.filter(user_details=user)
    total = sum(item.total_price for item in items)

    return render(request, 'checkout.html', {
        'items': items,
        'total': total,
        'user': user
    })
import razorpay
def place_order(re):
    if 'userid' not in re.session:
        return redirect('login')

    username =re.session['userid']
    user = Register.objects.get(username=username)
    items= cart.objects.filter(user_details=user)

    if not items:
        return HttpResponse("cart is empty")

    total = sum(item.total_price for item in items)
    total_paise =int(total * 100)

    if re.method =='POST':
        address = re.POST['address']

        client = razorpay.Client(
            auth =("rzp_test_SROSnyInFv81S4", "WIWYANkTTLg7iGbFgEbwj4BM"))

        payment = client.order.create({
            'amount':total_paise,
            'currency':'INR',
            'payment_capture':'1'
        })
        re.session['order_data']={
            'user': username,
            'address': address,
            'total': total,
            'razorpay_order_id':payment['id']
        }

        return render(re,'pay_now.html',{
            'payment':payment,
            'user':user,
            'items':items,
            'total':total,

        })

        return redirect('checkout')

def payment_success(request):
    if 'order_data' not in request.session:
        return HttpResponse("Invalid session")
    data = request.session['order_data']
    user = Register.objects.get(username=data['user'])
    items = cart.objects.filter(user_details=user)

    # Create Order
    order = Order.objects.create(
        user=user,
        address=data['address'],
        total_amount=data['total']
    )

    for item in items:
        OrderItem.objects.create(
            order=order,
            product=item.pro_details,
            quantity=item.Qty,
            price=item.pro_details.price
        )

    items.delete()
    del request.session['order_data']

    return render(request, 'payment_success.html', {'order': order})

from django.utils import timezone
from datetime import timedelta
def order_details(request):
    username = request.session['userid']
    user = Register.objects.get(username=username)

    orders = Order.objects.filter(user=user).order_by('-date')
    q = request.GET.get('q', '')
    status = request.GET.get('status', '')
    date_filter = request.GET.get('date_filter', '')

    if q:
        orders = orders.filter(id__icontains=q)

    if status:
        orders = orders.filter(status__iexact=status)

    if date_filter == '30':
        thirty_days_ago = timezone.now() - timedelta(days=30)
        orders = orders.filter(date__gte=thirty_days_ago)

    return render(request, 'order_details.html', {'orders':orders})


def admin_order_list(re):
    orders = Order.objects.all().order_by('-date')
    return render(re, 'admin_order_list.html', {'orders': orders})

def admin_order_detail(re,order_id):
    order= Order.objects.get(id=order_id)
    return render(re, 'admin_order_detail.html', {'order': order})

def update_order_status(request, order_id):
    order= Order.objects.get(id=order_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        order.status = new_status
        order.save()
       # messages.success(request, 'Order status updated.')
        return redirect('admin_order_detail', order_id=order.id)

def userdetails(re):
    if 'adminid' in re.session:
        users=Register.objects.all()
        return render(re,'userdetails.html',{'data':users})
    return redirect(login)

def forgot_password(re):
    if re.method == 'POST':
        email = re.POST.get('email')
        try:
            user = Register.objects.get(email=email)
        except:
            messages.info(re, "Email id not registered")
            return redirect(forgot_password)
        token = get_random_string(length=4)
        PasswordReset.objects.create(user_details=user, token=token)
        reset_link = f'http://127.0.0.1:8000/reset_password/{token}'
        try:
            send_mail('Reset Your Password', f'Click the link to reset your password: {reset_link}',
                      'settings.EMAIL_HOST_USER', [email], fail_silently=False)

        except:
            messages.info(re, "Network connection failed")
            return redirect(forgot_password)

    return render(re,'forgot.html')

def reset_password(re,token):
    print(token)
    password_reset = PasswordReset.objects.get(token=token)
    if re.method == 'POST':
        new_password = re.POST.get('newpassword')
        repeat_password = re.POST.get('cpassword')
        if repeat_password == new_password:
            password_reset.user_details.password=new_password
            password_reset.user_details.save()
            # password_reset.delete()
            return redirect(login)
    return render(re, 'reset_password.html', {'token': token})

def profile(re):
    if 'userid' in re.session:
        user = Register.objects.get(username=re.session['userid'])
        return render(re, 'profile.html', {'user': user})

