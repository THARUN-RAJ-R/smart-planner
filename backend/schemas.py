from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    estimated_hours: Optional[int] = None
    priority: str = "medium"
    deadline: Optional[datetime] = None

class TaskCreate(TaskBase):
    pass

class TaskResponse(TaskBase):
    id: int
    goal_id: int
    status: str
    created_at: datetime
    dependencies: List[int] = []
    
    class Config:
        from_attributes = True

class GoalBase(BaseModel):
    title: str
    description: Optional[str] = None

class GoalCreate(GoalBase):
    pass

class GoalResponse(GoalBase):
    id: int
    created_at: datetime
    tasks: List[TaskResponse] = []
    
    class Config:
        from_attributes = True

class TaskPlanRequest(BaseModel):
    goal_text: str
    timeline_weeks: Optional[int] = 2
    include_dependencies: bool = True

class TaskPlanResponse(BaseModel):
    goal: GoalResponse
    total_estimated_hours: int
    estimated_completion_date: Optional[datetime]
    critical_path: List[int] = []  # Task IDs in critical path
