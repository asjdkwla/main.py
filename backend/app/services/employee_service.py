from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.employee import Employee
from app.core.security import hash_password, verify_password


async def authenticate(db: AsyncSession, employee_id: str, password: str) -> Employee | None:
    result = await db.execute(select(Employee).where(Employee.id == employee_id))
    emp = result.scalar_one_or_none()
    if emp and verify_password(password, emp.password_hash):
        return emp
    return None


async def get_all(db: AsyncSession) -> list[Employee]:
    result = await db.execute(select(Employee))
    return list(result.scalars().all())


async def get_by_id(db: AsyncSession, employee_id: str) -> Employee | None:
    result = await db.execute(select(Employee).where(Employee.id == employee_id))
    return result.scalar_one_or_none()


async def create(db: AsyncSession, employee_id: str, name: str, password: str, role: str = "agent", max_load: int = 5) -> Employee:
    emp = Employee(
        id=employee_id,
        name=name,
        password_hash=hash_password(password),
        role=role,
        max_load=max_load,
    )
    db.add(emp)
    await db.commit()
    await db.refresh(emp)
    return emp


async def update(db: AsyncSession, employee_id: str, data: dict) -> Employee | None:
    emp = await get_by_id(db, employee_id)
    if not emp:
        return None
    if "name" in data and data["name"]:
        emp.name = data["name"]
    if "password" in data and data["password"]:
        emp.password_hash = hash_password(data["password"])
    if "role" in data and data["role"]:
        emp.role = data["role"]
    if "max_load" in data and data["max_load"] is not None:
        emp.max_load = data["max_load"]
    await db.commit()
    await db.refresh(emp)
    return emp


async def delete(db: AsyncSession, employee_id: str) -> bool:
    emp = await get_by_id(db, employee_id)
    if not emp:
        return False
    await db.delete(emp)
    await db.commit()
    return True
