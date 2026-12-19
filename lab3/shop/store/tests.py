from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from .models import CartItem, Product, Order


class ShopTests(APITestCase):
    fixtures = ["catalog"]

    def setUp(self):
        self.user = User.objects.create_user("test@example.com")
        self.client.force_authenticate(self.user)

    def add(self, pk=1, **kwargs):
        return self.client.post("/api/cart/add", {"productId": str(pk), "size": "S", **kwargs})

    def test_account(self):
        self.client.force_authenticate(None)
        data = dict(fullName="Anna", email="anna@example.com", password="Fair-breeze-328")
        self.assertEqual(self.client.post("/api/users/register", data).status_code, 201)
        self.assertEqual(self.client.post("/api/users/register", data).status_code, 409)
        token = self.client.post("/api/users/login", data).json()["token"]
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + token)
        self.assertEqual(self.client.get("/api/cart").status_code, 200)
        self.assertEqual(self.client.post("/api/users/logout").status_code, 204)
        self.assertEqual(self.client.get("/api/cart").status_code, 401)

    def test_search(self):
        self.assertEqual(len(self.client.get("/api/products?q=hoodie").json()), 1)
        self.assertEqual(self.client.get("/api/products/4").json()["title"], "Everyday Hoodie")

    def test_checkout(self):
        self.add(price=1, userId="999")
        self.add()
        data = dict(shippingAddress="Moscow", totalPrice=1, paymentStatus="Paid")
        result = self.client.post("/api/orders/create", data).json()
        self.assertEqual(result["totalPrice"], 50)
        self.assertEqual(result["paymentStatus"], "Pending")
        self.assertEqual(Product.objects.get(pk=1).stock, 28)
        self.assertEqual(self.client.get("/api/cart").json(), [])
        self.assertEqual(self.client.get("/api/orders/get").json(), [result])
        self.assertEqual(self.client.post("/api/orders/create", data).status_code, 400)

    def test_ownership(self):
        key = self.add().json()["_id"]
        url = "/api/cart/remove/" + key
        self.client.force_authenticate(User.objects.create_user("other"))
        self.assertEqual(self.client.delete(url).status_code, 404)
        self.client.force_authenticate(self.user)
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_stock_rollback(self):
        self.add()
        self.add(2)
        Product.objects.filter(pk=2).update(stock=0)
        response = self.client.post("/api/orders/create", {"shippingAddress": "Paris"})
        self.assertEqual(response.status_code, 409)
        self.assertEqual(Product.objects.get(pk=1).stock, 30)
        self.assertEqual(CartItem.objects.count(), 2)
        self.assertFalse(Order.objects.exists())

    def test_invalid_cart(self):
        self.assertEqual(self.add(quantity=-1).status_code, 400)
        self.assertEqual(self.add(quantity=31).status_code, 409)
        self.assertEqual(self.add(size="invalid").status_code, 400)
