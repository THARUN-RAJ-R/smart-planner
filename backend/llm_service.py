import json
import os
from typing import List, Dict, Any
from datetime import datetime, timedelta
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class LLMTaskPlanner:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def generate_task_plan(self, goal_text: str, timeline_weeks: int = 2, include_dependencies: bool = True) -> Dict[str, Any]:
        """
        Break down a goal into actionable tasks with timelines using LLM reasoning.
        """
        prompt = self._create_planning_prompt(goal_text, timeline_weeks, include_dependencies)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": "You are an expert project manager and task planner."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3
            )
            
            # Parse the LLM response
            plan_data = self._parse_llm_response(response.choices[0].message.content)
            return self._structure_task_plan(plan_data, timeline_weeks)
            
        except Exception as e:
            # Fallback to basic task generation if LLM fails
            print(f"LLM error: {e}")
            return self._generate_fallback_plan(goal_text, timeline_weeks)
    
    def _create_planning_prompt(self, goal_text: str, timeline_weeks: int, include_dependencies: bool) -> str:
        dependency_instruction = """
Also identify task dependencies - which tasks must be completed before others can start.""" if include_dependencies else ""
        
        return f"""
Break down this goal into actionable tasks with suggested deadlines and dependencies.

Goal: "{goal_text}"
Timeline: {timeline_weeks} weeks
{dependency_instruction}

Please provide your response in the following JSON format:
{{
    "goal_title": "Clear, concise goal title",
    "goal_description": "Brief description of the goal",
    "tasks": [
        {{
            "title": "Task title",
            "description": "Detailed task description",
            "estimated_hours": 8,
            "priority": "high|medium|low",
            "deadline_days_from_start": 5,
            "dependencies": [1, 2]
        }}
    ]
}}

Guidelines:
- Break complex goals into 5-15 actionable tasks
- Estimate realistic hours (1-40 hours per task)
- Set priorities based on impact and urgency
- Create logical task dependencies
- Distribute tasks across the timeline
- Be specific and actionable
"""
    
    def _parse_llm_response(self, response_text: str) -> Dict[str, Any]:
        """Parse LLM response and extract JSON data."""
        try:
            # Find JSON in response
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}') + 1
            
            if start_idx == -1 or end_idx == 0:
                raise ValueError("No JSON found in response")
            
            json_str = response_text[start_idx:end_idx]
            return json.loads(json_str)
        
        except (json.JSONDecodeError, ValueError) as e:
            print(f"JSON parsing error: {e}")
            return self._extract_fallback_data(response_text)
    
    def _extract_fallback_data(self, response_text: str) -> Dict[str, Any]:
        """Extract task information when JSON parsing fails."""
        lines = response_text.split('\n')
        tasks = []
        
        for line in lines:
            if line.strip().startswith('-') or line.strip().startswith('*'):
                task_text = line.strip().lstrip('-*').strip()
                if len(task_text) > 5:  # Basic validation
                    tasks.append({
                        "title": task_text[:100],
                        "description": task_text,
                        "estimated_hours": 8,
                        "priority": "medium",
                        "deadline_days_from_start": len(tasks) * 2 + 1,
                        "dependencies": []
                    })
        
        return {
            "goal_title": "Generated Goal",
            "goal_description": "Generated from user input",
            "tasks": tasks[:10]  # Limit to 10 tasks
        }
    
    def _structure_task_plan(self, plan_data: Dict[str, Any], timeline_weeks: int) -> Dict[str, Any]:
        """Structure the parsed plan data."""
        start_date = datetime.now()
        
        # Process tasks and calculate deadlines
        structured_tasks = []
        for i, task in enumerate(plan_data.get("tasks", [])):
            deadline_days = task.get("deadline_days_from_start", (i + 1) * 2)
            deadline = start_date + timedelta(days=min(deadline_days, timeline_weeks * 7))
            
            structured_task = {
                "title": task.get("title", f"Task {i+1}"),
                "description": task.get("description", ""),
                "estimated_hours": min(task.get("estimated_hours", 8), 40),
                "priority": task.get("priority", "medium"),
                "deadline": deadline,
                "dependencies": task.get("dependencies", [])
            }
            structured_tasks.append(structured_task)
        
        return {
            "goal": {
                "title": plan_data.get("goal_title", "Generated Goal"),
                "description": plan_data.get("goal_description", "")
            },
            "tasks": structured_tasks,
            "total_estimated_hours": sum(task["estimated_hours"] for task in structured_tasks),
            "estimated_completion_date": start_date + timedelta(weeks=timeline_weeks)
        }
    
    def _generate_fallback_plan(self, goal_text: str, timeline_weeks: int) -> Dict[str, Any]:
        """Generate a basic plan when LLM is unavailable."""
        basic_tasks = [
            {"title": "Research and Planning", "hours": 8, "priority": "high"},
            {"title": "Design Phase", "hours": 16, "priority": "high"},
            {"title": "Development/Implementation", "hours": 24, "priority": "medium"},
            {"title": "Testing and Quality Assurance", "hours": 12, "priority": "medium"},
            {"title": "Review and Refinement", "hours": 8, "priority": "low"}
        ]
        
        start_date = datetime.now()
        structured_tasks = []
        
        for i, task in enumerate(basic_tasks):
            deadline = start_date + timedelta(days=(i + 1) * (timeline_weeks * 7 // len(basic_tasks)))
            structured_tasks.append({
                "title": task["title"],
                "description": f"Complete {task['title'].lower()} for: {goal_text}",
                "estimated_hours": task["hours"],
                "priority": task["priority"],
                "deadline": deadline,
                "dependencies": [i] if i > 0 else []
            })
        
        return {
            "goal": {
                "title": goal_text[:100],
                "description": f"Goal: {goal_text}"
            },
            "tasks": structured_tasks,
            "total_estimated_hours": sum(task["estimated_hours"] for task in structured_tasks),
            "estimated_completion_date": start_date + timedelta(weeks=timeline_weeks)
        }
