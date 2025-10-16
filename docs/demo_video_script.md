# Smart Task Planner - Demo Video Script

## Video Length: 3-5 minutes

### Opening (30 seconds)
**Visual**: Show the application logo and title screen
**Narration**: 
"Welcome to Smart Task Planner - an AI-powered application that transforms your goals into actionable tasks with intelligent timelines and dependencies. Let me show you how it works."

### Section 1: Problem Statement (30 seconds)
**Visual**: Show common project management challenges - scattered notes, missed deadlines, unclear dependencies
**Narration**:
"We've all been there - you have a big goal but don't know how to break it down into manageable tasks. What should you do first? How long will each task take? What depends on what? Smart Task Planner solves this using AI reasoning."

### Section 2: Key Features Overview (45 seconds)
**Visual**: Split screen showing backend API and frontend interface
**Narration**:
"Our solution consists of a powerful FastAPI backend with LLM integration and a clean React frontend. Key features include:
- AI-powered task breakdown using GPT-4
- Intelligent timeline planning
- Automatic dependency detection
- Interactive task status tracking
- Persistent data storage"

### Section 3: Live Demonstration (2-3 minutes)

#### Demo 1: Creating a Task Plan (90 seconds)
**Visual**: Screen recording of the frontend application
**Steps to show**:
1. Open the application homepage
2. Enter goal: "Launch a mobile app in 4 weeks"
3. Set timeline to 4 weeks
4. Enable dependencies
5. Click "Generate Task Plan"
6. Show loading state
7. Display generated results

**Narration**:
"Let's create our first task plan. I'll enter the goal 'Launch a mobile app in 4 weeks', set a 4-week timeline, and enable dependency tracking. Watch as the AI breaks this down into specific, actionable tasks.

The AI generated 8 detailed tasks including market research, UI/UX design, development, testing, and deployment. Each task has estimated hours, priority levels, and realistic deadlines. Notice how it automatically identified dependencies - for example, testing can't start until development is complete."

#### Demo 2: Task Management (45 seconds)
**Visual**: Show task status updates and interaction
**Steps to show**:
1. Click task status icons to change from pending to in-progress to completed
2. Show visual feedback for status changes
3. Demonstrate the task overview section

**Narration**:
"Tasks are fully interactive. I can click these status icons to mark tasks as in-progress or completed. The interface provides immediate visual feedback, and the summary updates automatically to show our progress."

#### Demo 3: Multiple Goal Types (45 seconds)
**Visual**: Quickly create 2-3 different types of goals
**Steps to show**:
1. "Organize a team event for 50 people" (3 weeks)
2. "Learn Python programming" (8 weeks)
3. Show the variety in generated tasks

**Narration**:
"The AI adapts to different goal types. Here's a team event - it suggests venue booking, catering, and communication tasks. For a learning goal like Python programming, it creates a structured curriculum with practice projects and milestones."

### Section 4: Technical Architecture (30 seconds)
**Visual**: Show code structure, API documentation, database schema
**Narration**:
"Under the hood, we have a robust FastAPI backend with SQLite database, comprehensive API documentation via Swagger UI, and intelligent LLM prompting for consistent results. The React frontend provides a seamless user experience with real-time updates."

### Section 5: API Demonstration (30 seconds)
**Visual**: Show Swagger UI documentation and make API calls
**Narration**:
"The API is fully documented and can be used independently. Here's the interactive documentation showing all endpoints for creating plans, managing tasks, and tracking progress."

### Section 6: Use Cases and Benefits (30 seconds)
**Visual**: Show various completed goal examples
**Narration**:
"This solution works for project managers, entrepreneurs, students, and anyone with complex goals. It saves hours of planning time, ensures nothing is overlooked, and provides realistic timelines based on AI reasoning."

### Closing (30 seconds)
**Visual**: Show the completed application, GitHub repository, README
**Narration**:
"Smart Task Planner demonstrates how AI can enhance project management and planning. The complete source code, documentation, and setup instructions are available in the GitHub repository. Thank you for watching!"

---

## Technical Setup for Recording

### Before Recording:
1. **Backend Setup**:
   ```bash
   cd backend
   python main.py
   ```
   - Ensure API is running on http://localhost:8000
   - Verify OpenAI API key is configured
   - Test with a few sample requests

2. **Frontend Setup**:
   ```bash
   cd frontend
   npm start
   ```
   - Application should load on http://localhost:3000
   - Clear any existing data for clean demo
   - Test all interactions work smoothly

3. **Demo Data Preparation**:
   - Prepare 3-4 different goal examples
   - Test each goal type to ensure good AI responses
   - Have backup goals in case of API issues

### Recording Tips:
- Use 1920x1080 resolution for crisp video
- Record at 30fps for smooth interaction demos
- Use screen recording software with cursor highlighting
- Keep mouse movements smooth and deliberate
- Leave 2-3 seconds after each major action for viewers to process

### Post-Production:
- Add title slides for each section
- Include zoom-ins for important UI elements
- Add background music (optional, low volume)
- Include captions for accessibility
- Export in MP4 format for broad compatibility

### Backup Plan:
If live AI generation fails during recording:
1. Use pre-generated examples
2. Show the fallback mechanism
3. Demonstrate with cached responses
4. Focus more on frontend interactions and API documentation
