from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import uvicorn

from database import get_db, create_tables
from models import Goal, Task, TaskDependency
from schemas import (
    GoalCreate, GoalResponse, TaskCreate, TaskResponse,
    TaskPlanRequest, TaskPlanResponse, TaskDependencyInfo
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

def build_task_dependencies(task, all_tasks_dict):
    """Build enhanced dependency information for a task."""
    dependencies = []
    for dep in task.dependencies:
        depends_on_task = all_tasks_dict.get(dep.depends_on_task_id)
        if depends_on_task:
            dependencies.append(TaskDependencyInfo(
                task_id=depends_on_task.id,
                task_title=depends_on_task.title,
                explanation=dep.explanation or f"This task requires '{depends_on_task.title}' to be completed first.",
                dependency_type=dep.dependency_type or "prerequisite",
                is_critical=dep.is_critical or False
            ))
    return dependencies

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
        
        # Create task dependencies with explanations
        dependency_explanations = {
            "setup": "Foundation must be established before development can begin",
            "design": "System architecture needs to be defined before implementation",
            "database": "Data structure must be designed before API development",
            "api": "Backend services must be ready before frontend integration",
            "frontend": "User interface requires backend APIs to function",
            "auth": "Authentication system must be implemented before user features",
            "testing": "Code must be written before it can be tested",
            "deployment": "Application must be fully tested before deployment"
        }
        
        print(f"DEBUG: Creating dependencies for {len(plan_data['tasks'])} tasks")
        for i, task_data in enumerate(plan_data["tasks"]):
            task_id = task_mapping[i]
            dependencies = task_data.get("dependencies", [])
            print(f"DEBUG: Task {i} '{created_tasks[i].title}' has dependencies: {dependencies}")
            
            for dep_index in dependencies:
                if isinstance(dep_index, int) and 0 <= dep_index < len(created_tasks) and dep_index != i:
                    # Generate explanation based on task titles
                    current_task = created_tasks[i].title.lower()
                    depends_on_task = created_tasks[dep_index].title.lower()
                    
                    explanation = f"'{created_tasks[dep_index].title}' must be completed before '{created_tasks[i].title}' can begin."
                    dep_type = "prerequisite"
                    is_critical = False
                    
                    # Customize explanation and type based on keywords
                    if "setup" in depends_on_task or "planning" in depends_on_task:
                        explanation = "Foundation must be established before development can begin"
                        is_critical = True
                    elif "design" in depends_on_task or "architecture" in depends_on_task:
                        explanation = "System design needs to be defined before implementation"
                        is_critical = True
                    elif "database" in depends_on_task or "schema" in depends_on_task:
                        explanation = "Data structure must be designed before API development"
                        dep_type = "resource"
                        is_critical = True
                    elif "api" in depends_on_task or "backend" in depends_on_task:
                        explanation = "Backend services must be ready before frontend integration"
                        dep_type = "prerequisite"
                    elif "auth" in depends_on_task:
                        explanation = "Authentication system must be implemented before user features"
                        is_critical = True
                    elif "frontend" in depends_on_task or "ui" in depends_on_task:
                        explanation = "User interface must be completed before testing"
                    elif "test" in current_task:
                        explanation = "Implementation must be complete before testing can begin"
                    elif "deploy" in current_task:
                        explanation = "Application must be fully tested before deployment"
                        dep_type = "approval"
                        is_critical = True
                    elif "venue" in depends_on_task:
                        explanation = "Venue must be secured before other arrangements can be made"
                        is_critical = True
                    elif "catering" in depends_on_task:
                        explanation = "Catering must be arranged before final coordination"
                    elif "budget" in depends_on_task:
                        explanation = "Budget must be approved before making bookings"
                        is_critical = True
                    
                    dependency = TaskDependency(
                        task_id=task_id,
                        depends_on_task_id=task_mapping[dep_index],
                        explanation=explanation,
                        dependency_type=dep_type,
                        is_critical=is_critical
                    )
                    db.add(dependency)
                    print(f"DEBUG: Created dependency: {created_tasks[i].title} depends on {created_tasks[dep_index].title}")
        
        db.commit()
        
        # Refresh tasks to get dependencies
        for task in created_tasks:
            db.refresh(task)
        
        # Create task lookup dictionary
        all_tasks_dict = {task.id: task for task in created_tasks}
        
        # Build response with enhanced dependencies
        from datetime import timedelta
        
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
                    dependencies=build_task_dependencies(task, all_tasks_dict),
                    suggested_start_date=task.deadline - timedelta(days=task.estimated_hours or 1),
                    blocking_tasks=[dep.task_id for dep in task.dependent_tasks]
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
    from datetime import timedelta
    goals = db.query(Goal).all()
    
    result = []
    for goal in goals:
        # Create task lookup dictionary for this goal
        all_tasks_dict = {task.id: task for task in goal.tasks}
        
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
                    dependencies=build_task_dependencies(task, all_tasks_dict),
                    suggested_start_date=task.deadline - timedelta(days=task.estimated_hours or 1) if task.deadline else None,
                    blocking_tasks=[dep.task_id for dep in task.dependent_tasks]
                )
                for task in goal.tasks
            ]
        )
        result.append(goal_response)
    
    return result

@app.get("/api/goals/{goal_id}", response_model=GoalResponse)
async def get_goal(goal_id: int, db: Session = Depends(get_db)):
    """Get a specific goal with its tasks."""
    from datetime import timedelta
    goal = db.query(Goal).filter(Goal.id == goal_id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    
    # Create task lookup dictionary for this goal
    all_tasks_dict = {task.id: task for task in goal.tasks}
    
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
                dependencies=build_task_dependencies(task, all_tasks_dict),
                suggested_start_date=task.deadline - timedelta(days=task.estimated_hours or 1) if task.deadline else None,
                blocking_tasks=[dep.task_id for dep in task.dependent_tasks]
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
