"""
Demo script to test the Smart Task Planner API
Run this script after starting the backend server to see the API in action.
"""

import requests
import json
import time
from datetime import datetime

API_BASE = "http://localhost:8000"

def test_api_connection():
    """Test if the API is running."""
    try:
        response = requests.get(f"{API_BASE}/")
        print(f"✅ API Connection: {response.json()}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"❌ API Connection failed: {e}")
        return False

def create_sample_plan():
    """Create a sample task plan."""
    print("\n📝 Creating sample task plan...")
    
    sample_goal = {
        "goal_text": "Launch a mobile app in 4 weeks",
        "timeline_weeks": 4,
        "include_dependencies": True
    }
    
    try:
        response = requests.post(f"{API_BASE}/api/plan", json=sample_goal)
        if response.status_code == 200:
            plan_data = response.json()
            print(f"✅ Plan created successfully!")
            print(f"Goal: {plan_data['goal']['title']}")
            print(f"Total estimated hours: {plan_data['total_estimated_hours']}")
            print(f"Number of tasks: {len(plan_data['goal']['tasks'])}")
            print(f"Completion date: {plan_data['estimated_completion_date']}")
            
            print("\nTasks:")
            for task in plan_data['goal']['tasks']:
                print(f"  - {task['title']} ({task['estimated_hours']}h, {task['priority']} priority)")
            
            return plan_data['goal']['id']
        else:
            print(f"❌ Failed to create plan: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        return None

def get_all_goals():
    """Retrieve all goals."""
    print("\n📋 Fetching all goals...")
    
    try:
        response = requests.get(f"{API_BASE}/api/goals")
        if response.status_code == 200:
            goals = response.json()
            print(f"✅ Found {len(goals)} goal(s)")
            
            for goal in goals:
                completed_tasks = len([t for t in goal['tasks'] if t['status'] == 'completed'])
                total_tasks = len(goal['tasks'])
                print(f"  - {goal['title']} ({completed_tasks}/{total_tasks} tasks completed)")
            
            return goals
        else:
            print(f"❌ Failed to fetch goals: {response.status_code}")
            return []
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        return []

def update_task_status(goal_id):
    """Update task statuses to simulate progress."""
    print("\n🔄 Updating task statuses...")
    
    try:
        # Get the specific goal
        response = requests.get(f"{API_BASE}/api/goals/{goal_id}")
        if response.status_code != 200:
            print("❌ Failed to fetch goal details")
            return
        
        goal = response.json()
        tasks = goal['tasks']
        
        if not tasks:
            print("No tasks found to update")
            return
        
        # Update first task to in_progress
        task_id = tasks[0]['id']
        response = requests.patch(f"{API_BASE}/api/tasks/{task_id}/status?status=in_progress")
        if response.status_code == 200:
            print(f"✅ Updated task '{tasks[0]['title']}' to in_progress")
        
        # Update second task to completed if exists
        if len(tasks) > 1:
            task_id = tasks[1]['id']
            response = requests.patch(f"{API_BASE}/api/tasks/{task_id}/status?status=completed")
            if response.status_code == 200:
                print(f"✅ Updated task '{tasks[1]['title']}' to completed")
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")

def test_different_goals():
    """Test with different types of goals."""
    print("\n🎯 Testing different goal types...")
    
    test_goals = [
        {
            "goal_text": "Organize a team building event for 50 people",
            "timeline_weeks": 3,
            "include_dependencies": True
        },
        {
            "goal_text": "Learn Python programming from scratch",
            "timeline_weeks": 8,
            "include_dependencies": False
        },
        {
            "goal_text": "Start a small online business selling handmade crafts",
            "timeline_weeks": 6,
            "include_dependencies": True
        }
    ]
    
    for i, goal in enumerate(test_goals, 1):
        print(f"\nTesting goal {i}: {goal['goal_text'][:50]}...")
        
        try:
            response = requests.post(f"{API_BASE}/api/plan", json=goal)
            if response.status_code == 200:
                plan_data = response.json()
                print(f"✅ Generated {len(plan_data['goal']['tasks'])} tasks")
                print(f"   Total hours: {plan_data['total_estimated_hours']}")
            else:
                print(f"❌ Failed: {response.status_code}")
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
        
        # Small delay between requests
        time.sleep(1)

def main():
    """Run the demo script."""
    print("🚀 Smart Task Planner API Demo")
    print("=" * 40)
    
    # Test API connection
    if not test_api_connection():
        print("Please start the backend server first: python backend/main.py")
        return
    
    # Create a sample plan
    goal_id = create_sample_plan()
    
    # Get all goals
    goals = get_all_goals()
    
    # Update task status if we have a goal
    if goal_id:
        update_task_status(goal_id)
        
        # Check updated status
        print("\n📊 Checking updated goal...")
        response = requests.get(f"{API_BASE}/api/goals/{goal_id}")
        if response.status_code == 200:
            goal = response.json()
            for task in goal['tasks']:
                print(f"  - {task['title']}: {task['status']}")
    
    # Test different goal types
    test_different_goals()
    
    print("\n✅ Demo completed!")
    print("\nNext steps:")
    print("1. Start the frontend: cd frontend && npm start")
    print("2. Open http://localhost:3000 in your browser")
    print("3. Try creating your own task plans!")

if __name__ == "__main__":
    main()
