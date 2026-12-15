const request = require("supertest");
const app = require("../../app");
const UserModel = require("../../models/UserModel");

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

describe("Интеграционное тестирование пользователей", () => {
  test("Регистрация нового пользователя", async () => {
    const response = await request(app)
      .post("/api/users/register")
      .send({
        fullName: "Yaroslav Test",
        email: "yaroslav.integration@example.com",
        password: "Test12345!",
      });

    expect(response.status).toBe(200);
    expect(response.body.message).toBe("Signup successful");

    const user = await UserModel.findOne({
      email: "yaroslav.integration@example.com",
    });

    expect(user).not.toBeNull();
    expect(user.fullName).toBe("Yaroslav Test");
    expect(user.password).not.toBe("Test12345!");
  });

  test("Повторная регистрация с существующим email", async () => {
    const userData = {
      fullName: "Yaroslav Test",
      email: "duplicate@example.com",
      password: "Test12345!",
    };

    const firstResponse = await request(app)
      .post("/api/users/register")
      .send(userData);

    expect(firstResponse.status).toBe(200);

    const secondResponse = await request(app)
      .post("/api/users/register")
      .send(userData);

    expect(secondResponse.status).toBe(400);
    expect(secondResponse.body.message).toBe("Email already exists");

    const users = await UserModel.find({
      email: "duplicate@example.com",
    });

    expect(users).toHaveLength(1);
  });


  test("Успешный вход пользователя", async () => {
    const userData = {
      fullName: "Yaroslav Test",
      email: "login@example.com",
      password: "Test12345!",
    };

    await request(app)
      .post("/api/users/register")
      .send(userData);

    const response = await request(app)
      .post("/api/users/login")
      .send({
        email: userData.email,
        password: userData.password,
      });

    expect(response.status).toBe(200);
    expect(response.body.message).toBe("Login successful");
    expect(response.body.token).toEqual(expect.any(String));
    expect(response.body.userId).toBeDefined();
  });


  test("Вход с неправильным паролем", async () => {
    const userData = {
      fullName: "Yaroslav Test",
      email: "wrongpassword@example.com",
      password: "Test12345!",
    };

    const registerResponse = await request(app)
      .post("/api/users/register")
      .send(userData);

    expect(registerResponse.status).toBe(200);

    const response = await request(app)
      .post("/api/users/login")
      .send({
        email: userData.email,
        password: "WrongPassword123",
      });

    expect(response.status).toBe(401);
    expect(response.body.message).toBe("Login failed");
    expect(response.body.token).toBeUndefined();
  });


  test("Вход с несуществующим email", async () => {
    const response = await request(app)
      .post("/api/users/login")
      .send({
        email: "unknown@example.com",
        password: "Test12345!",
      });

    expect(response.status).toBe(404);
    expect(response.body.message).toBe("User not found");
    expect(response.body.token).toBeUndefined();

    const user = await UserModel.findOne({
      email: "unknown@example.com",
    });

    expect(user).toBeNull();
  });

});
