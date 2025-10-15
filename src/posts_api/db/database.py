import motor.motor_asyncio

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "modqueue"

client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI)
db = client[DB_NAME]