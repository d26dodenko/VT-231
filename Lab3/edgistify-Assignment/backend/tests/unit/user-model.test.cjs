const { test } = require('node:test');
const assert = require('node:assert/strict');
const User = require('../../models/UserModel');

test('пароль короче 8 символов отклоняется моделью', () => {
    const user = new User({
        name: 'Lab Test User',
        email: 'model@example.com',
        password: '1234567',
    });

    const error = user.validateSync();
    assert.ok(error?.errors.password, 'Ожидалась ошибка валидации password');
});

test('пароль из 8 символов проходит проверку длины', () => {
    const user = new User({
        name: 'Lab Test User',
        email: 'model@example.com',
        password: '12345678',
    });

    assert.equal(user.validateSync()?.errors.password, undefined);
});