from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import F, Q
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import CartItem, Order, Product

SIZES = ["S", "M", "L", "XL"]


class Credentials(serializers.Serializer):
    email = serializers.EmailField(max_length=150)
    password = serializers.CharField(trim_whitespace=False, max_length=256)


class Registration(Credentials):
    fullName = serializers.CharField(max_length=150)


class Addition(serializers.Serializer):
    productId = serializers.IntegerField(min_value=1, max_value=2**63-1)
    quantity = serializers.IntegerField(min_value=1, max_value=100, default=1)
    size = serializers.ChoiceField(choices=SIZES)


class Checkout(serializers.Serializer):
    shippingAddress = serializers.CharField(max_length=500)


@api_view(["POST"])
@permission_classes([AllowAny])
def account(request, action):
    form = (Registration if action == "register" else Credentials)(data=request.data)
    if not form.is_valid():
        return Response({"message": str(next(iter(form.errors.values()))[0])}, status=400)
    data = form.validated_data
    email = data["email"].lower()
    password = data["password"]
    if action == "register":
        user = User(username=email, email=email, first_name=data["fullName"])
        try:
            validate_password(password, user)
            user.set_password(password)
            with transaction.atomic():
                user.save()
        except ValidationError as error:
            return Response({"message": error.messages[0]}, status=400)
        except IntegrityError:
            return Response({"message": "Email already registered"}, status=409)
        return Response({"message": "Account created"}, status=201)
    user = authenticate(username=email, password=password)
    if not user:
        return Response({"message": "Invalid email or password"}, status=401)
    token, _ = Token.objects.get_or_create(user=user)
    return Response({"userId": str(user.pk), "token": token.key, "message": "Welcome!"})


@api_view(["POST"])
def logout(request):
    request.auth.delete()
    return Response(status=204)


def detail(p):
    return dict(_id=str(p.pk), title=p.title, brand=p.brand, description=p.description,
                images=[p.image], img1=p.image, price=p.price, originalPrice=p.price,
                discount=0, sizes=SIZES, rating=0, reviews=0, stock=p.stock)


@api_view(["GET"])
@permission_classes([AllowAny])
def products(request, pk=None):
    if pk is not None:
        return Response(detail(get_object_or_404(Product, pk=pk)))
    term = request.query_params.get("q", "").strip()
    rows = Product.objects.filter(Q(title__icontains=term) | Q(brand__icontains=term))
    return Response([detail(p) for p in rows.order_by("pk")])


def line(item):
    p = item.product
    return dict(_id=str(item.pk), productId=str(p.pk), title=p.title, img1=p.image,
                quantity=item.quantity, size=item.size, price=float(p.price))


@api_view(["GET"])
def cart(request):
    rows = CartItem.objects.filter(user=request.user).select_related("product")
    return Response([line(row) for row in rows])


@api_view(["POST"])
@transaction.atomic
def add(request):
    form = Addition(data=request.data)
    form.is_valid(raise_exception=True)
    data = form.validated_data
    product = get_object_or_404(Product.objects.select_for_update(), pk=data["productId"])
    rows = CartItem.objects.filter(user=request.user, product=product)
    if sum(row.quantity for row in rows) + data["quantity"] > product.stock:
        return Response({"message": "Insufficient stock"}, status=409)
    item, _ = rows.get_or_create(user=request.user, product=product, size=data["size"],
                                 defaults={"quantity": 0})
    item.quantity += data["quantity"]
    item.save()
    return Response({"message": "Added to cart", **line(item)})


@api_view(["DELETE"])
def remove(request, pk):
    get_object_or_404(CartItem, user=request.user, pk=pk).delete()
    return Response(status=204)


def summary(order):
    return dict(_id=str(order.pk), products=order.products, totalPrice=order.total,
                shippingAddress=order.address, paymentStatus=order.payment, orderStatus=order.status)


@api_view(["POST"])
@transaction.atomic
def checkout(request):
    form = Checkout(data=request.data)
    form.is_valid(raise_exception=True)
    rows = list(CartItem.objects.select_for_update().filter(user=request.user)
                .select_related("product").order_by("product_id"))
    if not rows:
        return Response({"message": "Empty cart"}, status=400)
    for row in rows:
        changed = Product.objects.filter(pk=row.product_id, stock__gte=row.quantity).update(
            stock=F("stock") - row.quantity)
        if not changed:
            transaction.set_rollback(True)
            return Response({"message": "Insufficient stock"}, status=409)
    order = Order.objects.create(user=request.user, address=form.validated_data["shippingAddress"],
                                 products=[line(row) for row in rows],
                                 total=sum(row.product.price * row.quantity for row in rows))
    CartItem.objects.filter(pk__in=[row.pk for row in rows]).delete()
    return Response(summary(order), status=201)


@api_view(["GET"])
def orders(request):
    return Response([summary(o) for o in Order.objects.filter(user=request.user).order_by("pk")])
