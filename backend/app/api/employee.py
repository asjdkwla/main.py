from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.dependencies import get_db
from app.schemas.employee import EmployeeCreate, EmployeeUpdate, EmployeeResponse
from app.services import employee_service

router = APIRouter(prefix="/admin", tags=["employee"])


@router.get("/employees", response_model=list[EmployeeResponse])
async def list_employees(db: AsyncSession = Depends(get_db)):
    employees = await employee_service.get_all(db)
    return [
        EmployeeResponse(
            id=e.id, name=e.name, role=e.role,
            status=e.status, current_load=e.current_load, max_load=e.max_load,
        )
        for e in employees
    ]


@router.post("/employees", response_model=EmployeeResponse)
async def create_employee(data: EmployeeCreate, db: AsyncSession = Depends(get_db)):
    existing = await employee_service.get_by_id(db, data.id)
    if existing:
        raise HTTPException(status_code=400, detail="工号已存在")
    emp = await employee_service.create(db, data.id, data.name, data.password, data.role, data.max_load)
    return EmployeeResponse(
        id=emp.id, name=emp.name, role=emp.role,
        status=emp.status, current_load=emp.current_load, max_load=emp.max_load,
    )


@router.get("/employees/{employee_id}", response_model=EmployeeResponse)
async def get_employee(employee_id: str, db: AsyncSession = Depends(get_db)):
    emp = await employee_service.get_by_id(db, employee_id)
    if not emp:
        raise HTTPException(status_code=404, detail="员工不存在")
    return EmployeeResponse(
        id=emp.id, name=emp.name, role=emp.role,
        status=emp.status, current_load=emp.current_load, max_load=emp.max_load,
    )


@router.patch("/employees/{employee_id}", response_model=EmployeeResponse)
async def update_employee(employee_id: str, data: EmployeeUpdate, db: AsyncSession = Depends(get_db)):
    emp = await employee_service.update(db, employee_id, data.model_dump(exclude_none=True))
    if not emp:
        raise HTTPException(status_code=404, detail="员工不存在")
    return EmployeeResponse(
        id=emp.id, name=emp.name, role=emp.role,
        status=emp.status, current_load=emp.current_load, max_load=emp.max_load,
    )


@router.delete("/employees/{employee_id}")
async def delete_employee(employee_id: str, db: AsyncSession = Depends(get_db)):
    success = await employee_service.delete(db, employee_id)
    if not success:
        raise HTTPException(status_code=404, detail="员工不存在")
    return {"message": "员工已删除"}
