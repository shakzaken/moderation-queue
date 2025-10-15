from pydantic import BaseModel


class UserModel(BaseModel):
    id: str
    password: str
    username: str
    email: str

class UserCreate(BaseModel):
    username: str
    email: str
    password: str

class UserOut(BaseModel):
    id: str
    username: str
    email: str

class UserLogin(BaseModel):
    email: str
    password: str