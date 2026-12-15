const mongoose = require("mongoose");
require("dotenv").config();

const ProductModel = require("./models/ProductModel");

const products = [
  {
    title: "Basic White T-Shirt",
    category: "T-Shirts",
    description: "Basic white cotton T-shirt",
    brand: "Clothify",
    price: 19.99,
    rating: 4.5,
    images: ["https://placehold.co/400x400/png?text=White+T-Shirt"],
    quantity: 20,
    size: "M"
  },
  {
    title: "Black Hoodie",
    category: "Hoodies",
    description: "Comfortable black hoodie",
    brand: "Clothify",
    price: 49.99,
    rating: 4.7,
    images: ["https://placehold.co/400x400/png?text=Black+Hoodie"],
    quantity: 15,
    size: "L"
  },
  {
    title: "Blue Jeans",
    category: "Jeans",
    description: "Classic blue denim jeans",
    brand: "Clothify",
    price: 39.99,
    rating: 4.6,
    images: ["https://placehold.co/400x400/png?text=Blue+Jeans"],
    quantity: 10,
    size: "M"
  }
];

async function seedProducts() {
  try {
    await mongoose.connect(process.env.MONGO_URI);

    for (const product of products) {
      await ProductModel.updateOne(
        { title: product.title },
        { $set: product },
        { upsert: true }
      );
    }

    console.log("Тестовые товары добавлены в MongoDB");
  } catch (error) {
    console.error("Ошибка:", error.message);
    process.exitCode = 1;
  } finally {
    await mongoose.disconnect();
  }
}

seedProducts();
