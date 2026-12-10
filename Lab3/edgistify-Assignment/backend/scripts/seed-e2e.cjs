const mongoose = require('mongoose');
const Product = require('../models/ProductModel');

async function main() {
    const uri = process.env.MONGO_URI;

    if (!uri || new URL(uri).pathname !== '/shop_lab_ci') {
        throw new Error('Seed разрешён только для тестовой БД shop_lab_ci');
    }

    await mongoose.connect(uri);

    try {
        for (const [name, price] of [['CI Backpack', 35], ['CI Mug', 12]]) {
            const product = (await Product.findOne({ name })) ?? new Product({ name });
            product.set({ price, stock: 100 });
            await product.save();
        }
    } finally {
        await mongoose.disconnect();
    }
}

main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
});