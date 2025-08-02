from multiprocessing.reduction import register

from django.db import models
# Create your models here.
class Register(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_num = models.CharField(max_length=15)
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=100)


class Product(models.Model):
    pro_name=models.CharField(max_length=10)
    price=models.IntegerField()
    description=models.CharField(max_length=25)
    image=models.ImageField()
    category=models.CharField(max_length=50)


class cart(models.Model):
    pro_details=models.ForeignKey(Product,on_delete=models.CASCADE)
    user_details=models.ForeignKey(Register,on_delete=models.CASCADE)
    Qty=models.IntegerField(null=True,blank=True,default=1)
    total_price=models.IntegerField()

class Wishlist(models.Model):
    user=models.ForeignKey(Register,on_delete=models.CASCADE)
    product=models.ForeignKey(Product,on_delete=models.CASCADE)


class Order(models.Model):
    STATUS_CHOICES = [
        ('on the way','On the way'),
        ('delivered','Delivered'),
        ('cancelled','Cancelled'),
        ('returned','Returned'),
    ]
    user = models.ForeignKey(Register,on_delete=models.CASCADE)
    address = models.TextField()
    total_amount =models.FloatField()
    date =models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='on the way')


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    price = models.FloatField()


class PasswordReset(models.Model):
    user_details = models.ForeignKey(Register,on_delete= models.CASCADE)
    token = models.CharField(max_length=255)


