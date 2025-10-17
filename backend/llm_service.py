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
                model="gpt-4o-mini",  # Use available model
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
        """Generate context-aware plan when LLM is unavailable."""
        goal_lower = goal_text.lower()
        
        # Determine goal type and generate appropriate tasks
        if any(word in goal_lower for word in ['web app', 'application', 'software', 'development', 'coding', 'api', 'website', 'system']):
            tasks = self._get_software_dev_tasks(timeline_weeks, goal_text)
        elif any(word in goal_lower for word in ['mobile', 'app', 'ios', 'android', 'flutter', 'react native']):
            tasks = self._get_mobile_dev_tasks(timeline_weeks, goal_text)
        elif any(word in goal_lower for word in ['event', 'party', 'meeting', 'conference', 'organize', 'venue', 'catering']):
            tasks = self._get_event_planning_tasks(timeline_weeks, goal_text)
        elif any(word in goal_lower for word in ['learn', 'study', 'course', 'tutorial', 'skill', 'training']):
            tasks = self._get_learning_tasks(timeline_weeks, goal_text)
        elif any(word in goal_lower for word in ['marketing', 'campaign', 'social media', 'content', 'launch']):
            tasks = self._get_marketing_tasks(timeline_weeks, goal_text)
        elif any(word in goal_lower for word in ['business', 'startup', 'company', 'product', 'service']):
            tasks = self._get_business_tasks(timeline_weeks, goal_text)
        else:
            tasks = self._get_generic_tasks(timeline_weeks, goal_text)
        
        return self._structure_fallback_tasks(tasks, goal_text, timeline_weeks)
    
    def _get_software_dev_tasks(self, timeline_weeks: int = 4, goal_text: str = "") -> List[Dict]:
        base_tasks = [
            {"title": "Requirements Analysis & Planning", "hours": 8, "priority": "high", "deps": []},
            {"title": "System Design & Architecture", "hours": 12, "priority": "high", "deps": [0]},
            {"title": "Database Schema Design", "hours": 6, "priority": "high", "deps": [1]},
            {"title": "Backend API Development", "hours": 20, "priority": "high", "deps": [2]},
            {"title": "Frontend Development", "hours": 24, "priority": "medium", "deps": [3]},
            {"title": "User Authentication System", "hours": 8, "priority": "medium", "deps": [3]},
            {"title": "API Integration", "hours": 6, "priority": "medium", "deps": [4, 5]},
            {"title": "Testing & Quality Assurance", "hours": 12, "priority": "medium", "deps": [6]},
            {"title": "Deployment Setup", "hours": 4, "priority": "low", "deps": [7]},
            {"title": "Documentation & Handover", "hours": 4, "priority": "low", "deps": [8]}
        ]
        
        # Customize based on goal specifics
        if "task management" in goal_text.lower():
            base_tasks[4]["title"] = "Task Management Interface"
            base_tasks[5]["title"] = "User Roles & Permissions"
        elif "e-commerce" in goal_text.lower() or "shopping" in goal_text.lower():
            base_tasks[4]["title"] = "Product Catalog Interface"
            base_tasks[5]["title"] = "Payment Integration"
        elif "blog" in goal_text.lower() or "cms" in goal_text.lower():
            base_tasks[4]["title"] = "Content Management Interface"
            base_tasks[5]["title"] = "Editor & Publishing System"
        
        # Adjust for timeline
        if timeline_weeks <= 2:
            # Short timeline - remove some tasks
            return base_tasks[:6]
        elif timeline_weeks >= 8:
            # Long timeline - add more detailed tasks
            extended_tasks = base_tasks + [
                {"title": "Performance Optimization", "hours": 8, "priority": "low", "deps": [7]},
                {"title": "Security Audit & Fixes", "hours": 6, "priority": "medium", "deps": [7]},
                {"title": "User Training & Support", "hours": 4, "priority": "low", "deps": [9]}
            ]
            return extended_tasks
        
        return base_tasks
    
    def _get_mobile_dev_tasks(self, timeline_weeks: int = 4, goal_text: str = "") -> List[Dict]:
        tasks = [
            {"title": "App Requirements & User Stories", "hours": 6, "priority": "high", "deps": []},
            {"title": "UI/UX Design & Wireframes", "hours": 12, "priority": "high", "deps": [0]},
            {"title": "Setup Development Environment", "hours": 4, "priority": "high", "deps": []},
            {"title": "Core App Structure", "hours": 8, "priority": "high", "deps": [2]},
            {"title": "User Interface Development", "hours": 16, "priority": "medium", "deps": [1, 3]},
            {"title": "Backend/API Integration", "hours": 10, "priority": "medium", "deps": [4]},
            {"title": "Device Testing (iOS/Android)", "hours": 8, "priority": "medium", "deps": [5]},
            {"title": "Performance Optimization", "hours": 6, "priority": "low", "deps": [6]},
            {"title": "App Store Preparation", "hours": 4, "priority": "low", "deps": [7]}
        ]
        return tasks[:6] if timeline_weeks <= 3 else tasks
    
    def _get_event_planning_tasks(self, timeline_weeks: int = 4, goal_text: str = "") -> List[Dict]:
        base_tasks = [
            {"title": "Event Scope & Budget Planning", "hours": 4, "priority": "high", "deps": []},
            {"title": "Venue Research & Booking", "hours": 6, "priority": "high", "deps": [0]},
            {"title": "Catering Service Selection", "hours": 4, "priority": "high", "deps": [0]},
            {"title": "Activity Planning & Equipment", "hours": 6, "priority": "medium", "deps": [1]},
            {"title": "Guest List & Invitations", "hours": 3, "priority": "medium", "deps": [0]},
            {"title": "Transportation & Logistics", "hours": 4, "priority": "medium", "deps": [1]},
            {"title": "Event Timeline & Coordination", "hours": 3, "priority": "medium", "deps": [2, 3, 4]},
            {"title": "Final Confirmations & Setup", "hours": 4, "priority": "high", "deps": [5, 6]},
            {"title": "Event Execution & Management", "hours": 8, "priority": "high", "deps": [7]},
            {"title": "Post-Event Cleanup & Review", "hours": 2, "priority": "low", "deps": [8]}
        ]
        
        # Customize based on event type
        if "team building" in goal_text.lower():
            base_tasks[3]["title"] = "Team Building Activities Planning"
        elif "conference" in goal_text.lower():
            base_tasks[3]["title"] = "Speaker Coordination & AV Setup"
        elif "wedding" in goal_text.lower():
            base_tasks[3]["title"] = "Ceremony & Reception Planning"
        
        return base_tasks[:7] if timeline_weeks <= 2 else base_tasks
    
    def _get_learning_tasks(self, timeline_weeks: int = 4, goal_text: str = "") -> List[Dict]:
        tasks = [
            {"title": "Learning Goals & Curriculum Planning", "hours": 2, "priority": "high", "deps": []},
            {"title": "Resource Gathering & Setup", "hours": 3, "priority": "high", "deps": [0]},
            {"title": "Foundation Concepts Study", "hours": 12, "priority": "high", "deps": [1]},
            {"title": "Hands-on Practice Exercises", "hours": 16, "priority": "medium", "deps": [2]},
            {"title": "Build Practice Project #1", "hours": 10, "priority": "medium", "deps": [3]},
            {"title": "Advanced Topics Study", "hours": 12, "priority": "medium", "deps": [4]},
            {"title": "Build Practice Project #2", "hours": 12, "priority": "low", "deps": [5]},
            {"title": "Portfolio & Documentation", "hours": 4, "priority": "low", "deps": [6]}
        ]
        return tasks[:5] if timeline_weeks <= 3 else tasks
    
    def _get_marketing_tasks(self, timeline_weeks: int = 4, goal_text: str = "") -> List[Dict]:
        return [
            {"title": "Market Research & Analysis", "hours": 8, "priority": "high", "deps": []},
            {"title": "Target Audience Definition", "hours": 4, "priority": "high", "deps": [0]},
            {"title": "Brand Strategy & Messaging", "hours": 6, "priority": "high", "deps": [1]},
            {"title": "Content Creation Plan", "hours": 4, "priority": "medium", "deps": [2]},
            {"title": "Visual Assets & Design", "hours": 8, "priority": "medium", "deps": [3]},
            {"title": "Campaign Channel Setup", "hours": 6, "priority": "medium", "deps": [2]},
            {"title": "Content Production", "hours": 12, "priority": "medium", "deps": [4, 5]},
            {"title": "Campaign Launch", "hours": 4, "priority": "high", "deps": [6]},
            {"title": "Performance Monitoring", "hours": 8, "priority": "low", "deps": [7]}
        ]
    
    def _get_business_tasks(self, timeline_weeks: int = 4, goal_text: str = "") -> List[Dict]:
        return [
            {"title": "Business Plan & Strategy", "hours": 12, "priority": "high", "deps": []},
            {"title": "Market Validation & Research", "hours": 8, "priority": "high", "deps": [0]},
            {"title": "Legal Structure & Registration", "hours": 6, "priority": "high", "deps": [1]},
            {"title": "Financial Planning & Funding", "hours": 8, "priority": "high", "deps": [2]},
            {"title": "Product/Service Development", "hours": 20, "priority": "medium", "deps": [1, 3]},
            {"title": "Brand & Marketing Strategy", "hours": 6, "priority": "medium", "deps": [4]},
            {"title": "Operations & Systems Setup", "hours": 8, "priority": "medium", "deps": [3]},
            {"title": "Launch Preparation", "hours": 6, "priority": "low", "deps": [5, 6]},
            {"title": "Go-to-Market Execution", "hours": 8, "priority": "low", "deps": [7]}
        ]
    
    def _get_generic_tasks(self, timeline_weeks: int = 4, goal_text: str = "") -> List[Dict]:
        return [
            {"title": "Research and Planning", "hours": 8, "priority": "high", "deps": []},
            {"title": "Design and Strategy", "hours": 10, "priority": "high", "deps": [0]},
            {"title": "Implementation Phase 1", "hours": 12, "priority": "medium", "deps": [1]},
            {"title": "Implementation Phase 2", "hours": 12, "priority": "medium", "deps": [2]},
            {"title": "Testing and Review", "hours": 6, "priority": "medium", "deps": [3]},
            {"title": "Final Adjustments", "hours": 4, "priority": "low", "deps": [4]}
        ]
    
    def _structure_fallback_tasks(self, tasks: List[Dict], goal_text: str, timeline_weeks: int) -> Dict[str, Any]:
        """Structure the context-aware fallback tasks."""
        start_date = datetime.now()
        structured_tasks = []
        
        days_per_task = (timeline_weeks * 7) / len(tasks)
        
        for i, task in enumerate(tasks):
            deadline = start_date + timedelta(days=int((i + 1) * days_per_task))
            structured_tasks.append({
                "title": task["title"],
                "description": f"Complete {task['title'].lower()} for: {goal_text}",
                "estimated_hours": task["hours"],
                "priority": task["priority"],
                "deadline": deadline,
                "dependencies": task.get("deps", [])
            })
        
        return {
            "goal": {
                "title": goal_text[:100],
                "description": f"Goal: {goal_text}"
            },
            "tasks": structured_tasks,
            "total_estimated_hours": sum(task["hours"] for task in tasks),
            "estimated_completion_date": start_date + timedelta(weeks=timeline_weeks)
        }
