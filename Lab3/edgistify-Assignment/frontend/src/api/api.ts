import axios from "axios";
import type { AxiosResponse } from "axios";

interface Credentials {
  email: string;
  password: string;
}

interface SignupData extends Credentials {
  fullName: string;
}

// Ответ логина: { token, userId, message } — как читает Login.tsx
interface LoginResponse {
  token: string;
  userId: string;
  message: string;
}

// Ответ регистрации: { message } — как читает Signup.tsx
interface SignupResponse {
  message: string;
}

// Как Product объявлен на странице Products.tsx
export interface Product {
  _id: string;
  title: string;
  price: number;
  images: string[];
  sizes: string[];
  brand: string;
  discount: string;
  rating: number;
  reviews: string;
}

// Payload, который отправляет handleAddToCart
export interface AddToCartPayload {
  userId: string;
  productId: string;
  img1: string;
  title: string;
  price: number;
  quantity: number;
  size: string;
}

export interface CartItem {
  _id: string;
  productId: string;
  images: string[];
  title: string;
  price: number;
  quantity: number;
  size: string;
}

interface OrderProduct {
  productId: string;
  images: string[];
  title: string;
  quantity: number;
  price: number;
}

interface Order {
  _id: string;
  products: OrderProduct[];
  totalPrice: number;
  shippingAddress: string;
  paymentStatus: "Pending" | "Paid" | "Failed";
  orderStatus: "Pending" | "Processing" | "Shipped" | "Delivered";
}

const api = axios.create({
  baseURL: "https://edgistify-assignment.vercel.app/api",
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
}, (error) => {
  return Promise.reject(error);
});

export const signup = async (userData: SignupData): Promise<AxiosResponse<SignupResponse>> =>
    api.post("/users/register", userData);

export const login = async (credentials: Credentials): Promise<AxiosResponse<LoginResponse>> =>
    api.post("/users/login", credentials);

export const getProducts = async (): Promise<AxiosResponse<Product[]>> =>
    api.get("/products");

export const getProductById = async (id: string): Promise<AxiosResponse<Product>> =>
    api.get(`/products/${id}`);

export const addToCart = async (cartItems: AddToCartPayload): Promise<AxiosResponse<{ message: string }>> =>
    api.post("/cart/add", cartItems);

export const getCartItems = async (): Promise<AxiosResponse<CartItem[]>> =>
    api.get("/cart");

export const deleteCartItem = async (itemId: string): Promise<AxiosResponse> =>
    api.delete(`/cart/remove/${itemId}`);

export const createOrder = async (orderData: {
  products: Array<Partial<OrderProduct>>;
  totalPrice: number;
  shippingAddress: string;
}): Promise<AxiosResponse<Order>> =>
    api.post("/orders/create", orderData);

export const getOrder = async (): Promise<AxiosResponse<Order>> =>
    api.get("/orders/get");

export default api;