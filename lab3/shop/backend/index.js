
const app = require("./app");
const { connectDB, PORT } = require("./config/db");

async function startServer() {
  try {
    await connectDB();
    console.log("Connected to DataBase");

    app.listen(PORT, () => {
      console.log(`Listening on PORT: ${PORT}`);
    });
  } catch (error) {
    console.error("Database connection error:", error);
    process.exit(1);
  }
}

startServer();
