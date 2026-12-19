from django.db import models
from django.contrib.auth.models import User


class Product(models.Model):
    title = models.CharField(max_length=150)
    brand = models.CharField(max_length=80)
    description = models.TextField()
    image = models.URLField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=30)

    def __str__(self):
        return self.title

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(price__gt=0), name="positive_price")]


class CartItem(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    size = models.CharField(max_length=4)
    quantity = models.PositiveIntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "product", "size"], name="unique_line")]


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.PROTECT)
    address = models.CharField(max_length=500)
    total = models.DecimalField(max_digits=15, decimal_places=2)
    products = models.JSONField()
    created = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=30, default="Pending")
    payment = models.CharField(max_length=30, default="Pending")
