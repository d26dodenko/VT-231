const mongoose = require("mongoose");
require("dotenv").config();

const PORT = process.env.PORT || 5001;

function connectDB(uri = process.env.MONGO_URI) {
  return mongoose.connect(uri);
}

module.exports = { connectDB, PORT };
