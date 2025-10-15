from motor.motor_asyncio import AsyncIOMotorClient

MONGO_DETAILS = "mongodb+srv://mrrohith4177:Rohith5908j@cluster0.4juszue.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0"

client = AsyncIOMotorClient(MONGO_DETAILS)
database = client.apkanalyzer  # your DB name
reports = database.reports  # your collection name
users = database.users