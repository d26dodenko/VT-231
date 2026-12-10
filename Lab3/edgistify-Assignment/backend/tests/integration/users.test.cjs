const { before, after, test } = require('node:test');
const assert = require('node:assert/strict');
const { randomUUID } = require('node:crypto');
const mongoose = require('mongoose');
const request = require('supertest');
const app = require('../../app');
const User = require('../../models/UserModel');

before(async () => {
    const uri = process.env.MONGO_URI;
    assert.ok(uri, 'Задайте MONGO_URI для тестовой MongoDB');
    assert.equal(new URL(uri).pathname, '/shop_lab_ci');
    await mongoose.connect(uri);
    await User.init(); // Дождаться создания индексов, включая unique email.
});

after(async () => {
    await mongoose.disconnect();
});

test('регистрация сохраняет пользователя, а вход выдаёт токен', async () => {
    const user = {
        name: 'Integration User',
        email: `api-${randomUUID()}@example.com`,
        password: 'LabTest_1234!',
    };

    const register = await request(app).post('/api/users/register').send(user);
    assert.equal(register.status, 201);

    const persisted = await User.findOne({ email: user.email }).select('+password');
    assert.ok(persisted, 'Пользователь должен сохраниться в MongoDB');
    assert.ok(persisted.password, 'Хеш пароля должен быть сохранён');
    assert.notEqual(persisted.password, user.password);

    const login = await request(app).post('/api/users/login').send({
        email: user.email,
        password: user.password,
    });

    assert.equal(login.status, 200);
    assert.equal(typeof login.body.token, 'string');
    assert.ok(login.body.token.length > 0);
});

test('GET /api/cart/ без токена возвращает 401', async () => {
    await request(app).get('/api/cart/').expect(401);
});