from pydantic import BaseModel


class EmployeeCreate(BaseModel):
    id: str  # 工号
    password: str
    name: str
    role: str = "agent"
    max_load: int = 5


class EmployeeUpdate(BaseModel):
    name: str | None = None
    password: str | None = None
    role: str | None = None
    max_load: int | None = None


class EmployeeResponse(BaseModel):
    id: str
    name: str
    role: str
    status: str
    current_load: int
    max_load: int

    class Config:
        from_attributes = True


class EmployeeLogin(BaseModel):
    employee_id: str  # 工号
    password: str


class TokenResponse(BaseModel):
    access_token: str
    employee: EmployeeResponse
