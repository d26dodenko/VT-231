import axios, { AxiosError, AxiosResponse } from "axios";

export type Product = {
  _id: string;
  title: string;
  price: string | number;
  images?: string | string[] | null;
  sizes?: string[];
  size?: string;
  description?: string;
};

export type CartItem = {
  _id: string;
  productId: string;
  title: string;
  price: number;
  images: string[];
  size: string;
  quantity: number;
  /** Совместимость со старыми компонентами, где картинки лежат по отдельности */
  img1?: string;
  img2?: string;
  img3?: string;
};

export type NewCartItem = {
  productId: string;
  title: string;
  price: number;
  images: string[];
  size: string;
  quantity: number;
};

export type UserCredentials = {
  email: string;
  password: string;
};

export type UserRegistration = UserCredentials & {
  fullName: string;
};

export type AuthResponse = {
  token?: string;
  message?: string;
  userId?: string;
  userName?: string;
  user?: { _id: string; email: string; name?: string };
};

export type OrderProduct = {
  productId: string;
  title: string;
  price: number;
  quantity: number;
  size?: string;
  images?: string[];
};

export type ShippingAddress = {
  fullName: string;
  address: string;
  city: string;
  postalCode?: string;
  phone?: string;
};

export type OrderPayload = {
  userId?: string | null;
  products: OrderProduct[];
  totalPrice: number;
  shippingAddress: ShippingAddress;
};

export type OrderResponse = {
  _id?: string;
  message?: string;
};

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? "http://localhost:5000/api",
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("token");
  if (token) {
    config.headers = config.headers ?? {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("token");
      localStorage.removeItem("userId");
    }
    return Promise.reject(error);
  }
);

export const signup = async (
  userData: UserRegistration
): Promise<AxiosResponse<AuthResponse>> => {
  return await api.post<AuthResponse>("/users/register", userData);
};

export const login = async (
  credentials: UserCredentials
): Promise<AxiosResponse<AuthResponse>> => {
  return await api.post<AuthResponse>("/users/login", credentials);
};

export const getProducts = async (): Promise<AxiosResponse<Product[]>> => {
  return await api.get<Product[]>("/products");
};

export const getProductById = async (id: string): Promise<AxiosResponse<Product>> => {
  return await api.get<Product>(`/products/${id}`);
};

export const addToCart = async (
  cartItem: NewCartItem
): Promise<AxiosResponse<{ message?: string }>> => {
  return await api.post<{ message?: string }>("/cart/add", cartItem);
};

export const getCartItems = async (): Promise<AxiosResponse<CartItem[]>> => {
  return await api.get<CartItem[]>("/cart");
};

export const deleteCartItem = async (
  itemId: string
): Promise<AxiosResponse<{ message?: string }>> => {
  return await api.delete<{ message?: string }>(`/cart/remove/${itemId}`);
};

export const createOrder = async (
  orderData: OrderPayload
): Promise<AxiosResponse<OrderResponse>> => {
  return await api.post<OrderResponse>("/orders/create", orderData);
};

export const getOrder = async (): Promise<AxiosResponse<OrderPayload[]>> => {
  return await api.get<OrderPayload[]>("/orders/get");
};

export default api;