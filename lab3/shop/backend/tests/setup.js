
const mongoose = require("mongoose");
const { MongoMemoryServer } = require("mongodb-memory-server");

process.env.JWT_SECRET = "integration-test-secret-key";

let mongoServer;

async function connectTestDB() {
  mongoServer = await MongoMemoryServer.create();

  await mongoose.connect(mongoServer.getUri(), {
    runtimeAdapters: {
      os: require("node:os"),
    },
    serverSelectionTimeoutMS: 5000,
  });
}

async function clearTestDB() {
  const collections = mongoose.connection.collections;

  for (const collectionName of Object.keys(collections)) {
    await collections[collectionName].deleteMany({});
  }
}

async function closeTestDB() {
  await mongoose.disconnect();

  if (mongoServer) {
    await mongoServer.stop();
  }
}

module.exports = {
  connectTestDB,
  clearTestDB,
  closeTestDB,
};
