import { useEffect, useState, type ChangeEvent, type FormEvent } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "react-toastify";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";
import {
  createOrder,
  getCartItems,
  deleteCartItem,
  type CartItem,
  type OrderPayload,
} from "../api/api";

const Checkout = () => {
  const navigate = useNavigate();
  const [cartItems, setCartItems] = useState<CartItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [form, setForm] = useState({
    firstName: "",
    lastName: "",
    email: "",
    address: "",
    city: "",
    pinCode: "",
    phone: "",
  });

  useEffect(() => {
    if (!localStorage.getItem("token")) {
      navigate("/login");
      return;
    }
    getCartItems()
      .then((res) => setCartItems(res.data))
      .catch((err: unknown) => {
        const status = (err as { response?: { status?: number } })?.response?.status;
        if (status === 401) navigate("/login");
        else toast.error("Не удалось загрузить корзину");
      })
      .finally(() => setLoading(false));
  }, [navigate]);

  const handleChange = (e: ChangeEvent<HTMLInputElement>) => {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));
  };

  const totalPrice = cartItems.reduce(
    (sum, item) => sum + Number(item.price ?? 0) * Number(item.quantity ?? 1),
    0
  );

  const placeOrder = async (e: FormEvent) => {
    e.preventDefault();
    if (submitting) return;

    if (cartItems.length === 0) {
      toast.error("Корзина пуста");
      return;
    }

    const payload: OrderPayload = {
      products: cartItems.map((item) => {
        const images = Array.isArray(item.images)
          ? item.images.filter((s): s is string => typeof s === "string" && s.length > 0)
          : [item.img1, item.img2, item.img3].filter(
              (s): s is string => typeof s === "string" && s.length > 0
            );

        return {
          productId: String(item.productId ?? item._id),
          title: item.title ?? "",
          price: Number(item.price ?? 0),
          quantity: Number(item.quantity ?? 1),
          size: item.size ?? "",
          images,
        };
      }),
      totalPrice,
      shippingAddress: {
        fullName: `${form.firstName} ${form.lastName}`.trim(),
        address: form.address.trim(),
        city: form.city.trim(),
        postalCode: form.pinCode.trim(),
        phone: form.phone.trim(),
      },
    };

    try {
      setSubmitting(true);
      await createOrder(payload);
      await Promise.all(
        cartItems.map((item) => deleteCartItem(item._id).catch(() => undefined))
      );
      navigate("/placed");
    } catch (err: unknown) {
      const status = (err as { response?: { status?: number } })?.response?.status;
      const data = (err as { response?: { data?: { message?: string; error?: string } } })
        ?.response?.data;
      const msg = data?.message ?? data?.error ?? "Не удалось оформить заказ";
      console.error("orders/create failed:", status, data);
      toast.error(`${msg}${status ? ` (${status})` : ""}`);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <div className="p-10 text-center">Загрузка…</div>;

  return (
    <div className="min-h-screen bg-white">
      <Navbar />
      <main className="max-w-3xl mx-auto px-4 py-10">
        <h1 className="text-3xl font-semibold mb-8">Checkout</h1>

        <form onSubmit={placeOrder} className="space-y-8">
          <section>
            <h2 className="text-xl font-medium mb-4">Shipping Address</h2>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <label className="block">
                <span className="text-sm">first Name *</span>
                <input
                  name="firstName"
                  value={form.firstName}
                  onChange={handleChange}
                  required
                  className="mt-1 w-full border rounded px-3 py-2"
                />
              </label>
              <label className="block">
                <span className="text-sm">last Name *</span>
                <input
                  name="lastName"
                  value={form.lastName}
                  onChange={handleChange}
                  required
                  className="mt-1 w-full border rounded px-3 py-2"
                />
              </label>
              <label className="block sm:col-span-2">
                <span className="text-sm">email *</span>
                <input
                  name="email"
                  type="email"
                  value={form.email}
                  onChange={handleChange}
                  required
                  className="mt-1 w-full border rounded px-3 py-2"
                />
              </label>
              <label className="block sm:col-span-2">
                <span className="text-sm">address *</span>
                <input
                  name="address"
                  value={form.address}
                  onChange={handleChange}
                  required
                  className="mt-1 w-full border rounded px-3 py-2"
                />
              </label>
              <label className="block">
                <span className="text-sm">city *</span>
                <input
                  name="city"
                  value={form.city}
                  onChange={handleChange}
                  required
                  className="mt-1 w-full border rounded px-3 py-2"
                />
              </label>
              <label className="block">
                <span className="text-sm">pin Code *</span>
                <input
                  name="pinCode"
                  inputMode="numeric"
                  value={form.pinCode}
                  onChange={handleChange}
                  required
                  className="mt-1 w-full border rounded px-3 py-2"
                />
              </label>
              <label className="block">
                <span className="text-sm">phone</span>
                <input
                  name="phone"
                  value={form.phone}
                  onChange={handleChange}
                  className="mt-1 w-full border rounded px-3 py-2"
                />
              </label>
            </div>
          </section>

          <section>
            <h2 className="text-xl font-medium mb-4">Payment Method</h2>
            <p className="text-gray-700">Cash On Delivery</p>
            <p className="mt-2 font-medium">Total: ${totalPrice}</p>
          </section>

          <button
            type="submit"
            disabled={submitting}
            className="w-full bg-black text-white rounded py-3 disabled:opacity-60"
          >
            {submitting ? "Placing..." : "Place Order"}
          </button>
        </form>
      </main>
      <Footer />
    </div>
  );
};

export default Checkout;