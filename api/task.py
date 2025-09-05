
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from models.users_model import User
from dbConfig.database import get_db
from utils.jwt_handler import get_current_active_user, get_current_admin_user
from schemas.task_schema import TaskBase
from models.tasks_model import Task

router = APIRouter()

@router.post('/add-task')
async def add_task(
    task: TaskBase,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    try:
        new_task = Task(
            title=task.title,
            description = task.description,
            due_date=task.due_date,
            status=task.status,
            user_id=current_user.id
        )
        db.add(new_task)
        await db.commit()
        await db.refresh(new_task)
        return {"status": "success", "message": "Task added successfully", "data": new_task}
    except Exception as e:
        return {"status": "error", "message": str(e)}



@router.get('/get-tasks')
async def get_tasks(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    search: str = Query(None, description="Search by title or description"),
    status: str = Query(None, description="Filter by task status"),
):
    query = select(Task).where(Task.user_id == current_user.id)

    if search:
        query = query.where(
            or_(
                Task.title.ilike(f"%{search}%"),
                Task.description.ilike(f"%{search}%")
            )
        )

    if status:
        query = query.where(Task.status == status)

    total_result = await db.execute(query)
    total_tasks = len(total_result.scalars().all())

    query = query.offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    tasks = result.scalars().all()

    return {
        "status": "success",
        "page": page,
        "limit": limit,
        "total": total_tasks,
        "data": tasks
    }


@router.get('/get-all-tasks')
async def get_all_tasks(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin_user),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
    search: str = Query(None, description="Search by title or description"),
    status: str = Query(None, description="Filter by task status"),
    user_id: int = Query(None, description="Filter by user ID"),
):
    query = select(Task)

    if search:
        query = query.where(
            or_(
                Task.title.ilike(f"%{search}%"),
                Task.description.ilike(f"%{search}%")
            )
        )

    if status:
        query = query.where(Task.status == status)

    if user_id:
        query = query.where(Task.user_id == user_id)

    total_result = await db.execute(query)
    total_tasks = len(total_result.scalars().all())

    query = query.offset((page - 1) * limit).limit(limit)
    result = await db.execute(query)
    tasks = result.scalars().all()

    return {
        "status": "success",
        "page": page,
        "limit": limit,
        "total": total_tasks,
        "data": tasks
    }
@router.get('/get-task/{task_id}')
async def get_task(
    task_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    result = await db.execute(select(Task).where(Task.id == task_id).where(Task.user_id == current_user.id))
    task = result.scalars().first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return {"status": "success", "data": task}


@router.put('/update-task/{task_id}')
async def update_task(
    task_id: int,
    task: TaskBase,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    result = await db.execute(select(Task).where(Task.id == task_id).where(Task.user_id == current_user.id))
    task_to_update = result.scalars().first()
    if not task_to_update:
        raise HTTPException(status_code=404, detail="Task not found")
    task_to_update.title = task.title
    task_to_update.description = task.description
    task_to_update.due_date = task.due_date
    task_to_update.status = task.status
    await db.commit()
    await db.refresh(task_to_update)
    return {"status": "success", "message": "Task updated successfully", "data": task_to_update}


