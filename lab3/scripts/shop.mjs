import { randomBytes } from 'node:crypto';
import { once } from 'node:events';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import express from 'express';
import mongoose from 'mongoose';
import { MongoMemoryServer } from 'mongodb-memory-server-core';
import { createServer } from 'vite';

const require = createRequire(import.meta.url);
const frontend = fileURLToPath(new URL('../.shop/frontend/', import.meta.url));

export async function startShop({ port = 0, withFrontend = false } = {}) {
  const mongo = await MongoMemoryServer.create({ binary: { version: '8.0.20' } });
  let vite;
  let http;

  async function close() {
    if (http?.listening) await new Promise((resolve) => http.close(resolve));
    await vite?.close();
    await mongoose.disconnect();
    await mongo.stop();
  }

  try {
    process.env.JWT_SECRET = randomBytes(32).toString('hex');
    await mongoose.connect(mongo.getUri('edgistify_lab3'));
    const Product = require('../.shop/backend/models/ProductModel.js');
    await Product.insertMany([
      product('Trail Sneakers', 'Northwind', 79.9),
      product('Canvas Backpack', 'Atlas', 49.5),
      product('Cotton T-Shirt', 'Northwind', 24.9),
    ]);

    const api = require('../.shop/backend/index.js');
    const app = express();
    app.get('/ready', (_request, response) => response.sendStatus(200));
    app.use((request, response, next) => {
      if (request.path.startsWith('/api/')) return api(request, response, next);
      next();
    });
    if (withFrontend) {
      vite = await createServer({ root: frontend, server: { middlewareMode: true }, appType: 'spa' });
      app.use(vite.middlewares);
    }

    http = app.listen(port, '127.0.0.1');
    await once(http, 'listening');
    return { baseURL: `http://127.0.0.1:${http.address().port}`, close };
  } catch (error) {
    await close();
    throw error;
  }
}

function product(title, brand, price) {
  const image = '<svg xmlns="http://www.w3.org/2000/svg" width="360" height="180"><rect width="360" height="180" fill="#e2ecec"/><text x="180" y="96" text-anchor="middle" fill="#227f7f" font-family="sans-serif" font-size="24">' + title + '</text></svg>';
  return {
    title, brand, price, category: 'Demo catalogue', description: title,
    rating: 4, images: [`data:image/svg+xml,${encodeURIComponent(image)}`],
    quantity: 20, size: 'M', sizes: ['S', 'M', 'L'],
  };
}

if (process.argv[1] && fileURLToPath(import.meta.url).toLowerCase() === process.argv[1].toLowerCase()) {
  const shop = await startShop({ port: Number(process.env.SHOP_PORT || 4173), withFrontend: true });
  console.log(`Edgistify: ${shop.baseURL}`);
  for (const signal of ['SIGINT', 'SIGTERM']) {
    process.once(signal, async () => {
      await shop.close();
      process.exit(0);
    });
  }
}
