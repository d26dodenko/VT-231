const request = require("supertest");
const app = require("../../app");
const ProductModel = require("../../models/ProductModel");

const {
  connectTestDB,
  clearTestDB,
  closeTestDB,
} = require("../setup");

beforeAll(async () => {
  await connectTestDB();
});

afterEach(async () => {
  await clearTestDB();
});

afterAll(async () => {
  await closeTestDB();
});

describe("Интеграционное тестирование товаров", () => {
  test("Получение списка товаров", async () => {
    const product = await ProductModel.create({
      title: "Black Hoodie",
      category: "Clothing",
      description: "Black cotton hoodie",
      brand: "Clothify",
      price: 49.99,
      rating: 5,
      images: ["hoodie.jpg"],
      quantity: 10,
      size: "M",
    });

    const response = await request(app).get("/api/products");

    expect(response.status).toBe(200);
    expect(Array.isArray(response.body)).toBe(true);
    expect(response.body).toHaveLength(1);

    expect(response.body[0]._id).toBe(product._id.toString());
    expect(response.body[0].title).toBe("Black Hoodie");
    expect(response.body[0].price).toBe(49.99);
    expect(response.body[0].quantity).toBe(10);
  });
});
