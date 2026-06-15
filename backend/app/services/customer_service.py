import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.customer import Customer


async def find_or_create_customer(
    db: AsyncSession,
    customer_id: str | None = None,
    name: str | None = None,
    phone: str | None = None,
) -> Customer:
    """Find existing customer by id, or create a new one."""
    if customer_id:
        result = await db.execute(select(Customer).where(Customer.id == customer_id))
        customer = result.scalar_one_or_none()
        if customer:
            if name and not customer.name:
                customer.name = name
            if phone and not customer.phone:
                customer.phone = phone
            await db.commit()
            return customer

    customer = Customer(
        id=customer_id or str(uuid.uuid4()),
        name=name or "anonymous",
        phone=phone,
    )
    db.add(customer)
    await db.commit()
    await db.refresh(customer)
    return customer
