from bson import ObjectId
from passlib.context import CryptContext
from datetime import datetime
from app.database import users

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password[:128])

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain[:128], hashed)

async def create_user(name: str, email: str, password: str):
    hashed = hash_password(password)
    doc = {
        "name": name,
        "email": email.lower(),
        "hashed_password": hashed,
        "created_at": datetime.utcnow(),
    }
    result = await users.insert_one(doc)
    doc["_id"] = result.inserted_id
    return doc

async def get_user_by_email(email: str):
    return await users.find_one({"email": email.lower()})

async def get_user_by_id(id: str):
    if not ObjectId.is_valid(id):
        return None
    return await users.find_one({"_id": ObjectId(id)})

