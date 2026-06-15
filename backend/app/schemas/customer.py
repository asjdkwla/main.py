from pydantic import BaseModel


class CustomerRead(BaseModel):
    id: str
    name: str | None = None
    phone: str | None = None

    model_config = {"from_attributes": True}
