from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import uvicorn

from database import get_db, create_tables
from models import Goal, Task, TaskDependency
from schemas import (
    GoalCreate, GoalResponse, TaskCreate, TaskResponse,
    TaskPlanRequest, TaskPlanResponse
)
from llm_service import LLMTaskPlanner

app = FastAPI(
    title="Smart Task Planner API",
    description="Break user goals into actionable tasks with timelines using AI reasoning",
    version="1.0.0"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize LLM service
llm_planner = LLMTaskPlanner()

# Create database tables on startup
@app.on_event("startup")
async def startup_event():
    create_tables()

@app.get("/")
async def root():
    return {"message": "Smart Task Planner API", "version": "1.0.0"}

@app.post("/api/plan", response_model=TaskPlanResponse)
async def create_task_plan(
    request: TaskPlanRequest,
    db: Session = Depends(get_db)
):
    """
    Generate a task plan from a goal using LLM reasoning.
    """
    try:
        # Generate plan using LLM
        plan_data = llm_planner.generate_task_plan(
            goal_text=request.goal_text,
            timeline_weeks=request.timeline_weeks or 2,
            include_dependencies=request.include_dependencies
        )
        
        # Create goal in database
        goal = Goal(
            title=plan_data["goal"]["title"],
            description=plan_data["goal"]["description"]
        )
        db.add(goal)
        db.commit()
        db.refresh(goal)
        
        # Create tasks in database
        created_tasks = []
        task_mapping = {}  # Map original index to new task ID
        
        for i, task_data in enumerate(plan_data["tasks"]):
            task = Task(
                goal_id=goal.id,
                title=task_data["title"],
                description=task_data["description"],
                estimated_hours=task_data["estimated_hours"],
                priority=task_data["priority"],
                deadline=task_data["deadline"]
            )
            db.add(task)
            db.commit()
            db.refresh(task)
            created_tasks.append(task)
            task_mapping[i] = task.id
        
        # Create task dependencies
        for i, task_data in enumerate(plan_data["tasks"]):
            task_id = task_mapping[i]
            for dep_index in task_data.get("dependencies", []):
                if dep_index < len(created_tasks) and dep_index != i:
                    dependency = TaskDependency(
                        task_id=task_id,
                        depends_on_task_id=task_mapping[dep_index]
                    )
                    db.add(dependency)
        
        db.commit()
        
        # Build response
        goal_response = GoalResponse(
            id=goal.id,
            title=goal.title,
            description=goal.description,
            created_at=goal.created_at,
            tasks=[
                TaskResponse(
                    id=task.id,
                    goal_id=task.goal_id,
                    title=task.title,
                    description=task.description,
                    estimated_hours=task.estimated_hours,
                    priority=task.priority,
                    status=task.status,
                    deadline=task.deadline,
                    created_at=task.created_at,
                    dependencies=[dep.depends_on_task_id for dep in task.dependencies]
                )
                for task in created_tasks
            ]
        )
        
        return TaskPlanResponse(
            goal=goal_response,
            total_estimated_hours=plan_data["total_estimated_hours"],
            estimated_completion_date=plan_data["estimated_completion_date"],
            critical_path=[]  # Could implement critical path algorithm
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate plan: {str(e)}")

@app.get("/api/goals", response_model=List[GoalResponse])
async def get_goals(db: Session = Depends(get_db)):
    """Get all goals with their tasks."""
    goals = db.query(Goal).all()
    return [
        GoalResponse(
            id=goal.id,
            title=goal.title,
            description=goal.description,
            created_at=goal.created_at,
            tasks=[
                TaskResponse(
                    id=task.id,
                    goal_id=task.goal_id,
                    title=task.title,
                    description=task.description,
                    estimated_hours=task.estimated_hours,
                    priority=task.priority,
                    status=task.status,
                    deadline=task.deadline,
                    created_at=task.created_at,
                    dependencies=[dep.depends_on_task_id for dep in task.dependencies]
                )
                for task in goal.tasks
            ]
        )
        for goal in goals
    ]

@app.get("/api/goals/{goal_id}", response_model=GoalResponse)
async def get_goal(goal_id: int, db: Session = Depends(get_db)):
    """Get a specific goal with its tasks."""
    goal = db.query(Goal).filter(Goal.id == goal_id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    return GoalResponse(
        id=goal.id,
        title=goal.title,
        description=goal.description,
        created_at=goal.created_at,
        tasks=[
            TaskResponse(
                id=task.id,
                goal_id=task.goal_id,
                title=task.title,
                description=task.description,
                estimated_hours=task.estimated_hours,
                priority=task.priority,
                status=task.status,
                deadline=task.deadline,
                created_at=task.created_at,
                dependencies=[dep.depends_on_task_id for dep in task.dependencies]
            )
            for task in goal.tasks
        ]
    )

@app.patch("/api/tasks/{task_id}/status")
async def update_task_status(
    task_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    """Update task status (pending, in_progress, completed)."""
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    if status not in ["pending", "in_progress", "completed"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    
    task.status = status
    db.commit()
    return {"message": "Task status updated"}

@app.delete("/api/goals/{goal_id}")
async def delete_goal(goal_id: int, db: Session = Depends(get_db)):
    """Delete a goal and all its tasks."""
    goal = db.query(Goal).filter(Goal.id == goal_id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    db.delete(goal)
    db.commit()
    return {"message": "Goal deleted"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
