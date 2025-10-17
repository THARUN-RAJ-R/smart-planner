# Smart Task Planner

Break user goals into actionable tasks with timelines using AI reasoning.

## 🎯 Overview

Smart Task Planner is an AI-powered application that takes user goals and automatically breaks them down into actionable tasks with suggested deadlines and dependencies. It uses advanced language models to provide intelligent task planning and project management assistance.

### Key Features

- **AI-Powered Task Breakdown**: Uses OpenAI's GPT models to intelligently decompose goals
- **Timeline Planning**: Generates realistic timelines and deadlines for tasks
- **Dependency Management**: Identifies and manages task dependencies
- **Interactive Frontend**: Clean, modern React interface for goal submission and task management
- **RESTful API**: Well-documented FastAPI backend with comprehensive endpoints
- **Task Status Tracking**: Track task progress with pending, in-progress, and completed statuses
- **Data Persistence**: SQLite database for storing goals, tasks, and dependencies

## 🚀 Quick Start

### Prerequisites

- Python 3.8+ (for backend)
- Node.js 16+ (for frontend)
- OpenAI API key

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/smart-task-planner.git
   cd smart-task-planner
   ```

2. **Backend Setup**
   ```bash
   cd backend
   pip install -r requirements.txt
   
   # Create environment file
   cp .env.template .env
   # Edit .env and add your OpenAI API key
   ```

3. **Frontend Setup**
   ```bash
   cd ../frontend
   npm install
   ```

### Running the Application

1. **Start the Backend API**
   ```bash
   cd backend
   python main.py
   ```
   API will be available at `http://localhost:8000`

2. **Start the Frontend** (in a new terminal)
   ```bash
   cd frontend
   npm start
   ```
   Frontend will be available at `http://localhost:3000`

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the `backend` directory:

```env
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=sqlite:///./task_planner.db
API_HOST=0.0.0.0
API_PORT=8000
```

### LLM Configuration

The application is configured to use GPT-4 Turbo by default, but you can modify the model in `backend/llm_service.py`:

```python
response = self.client.chat.completions.create(
    model="gpt-4-turbo-preview",  # Change model here
    # ...
)
```

## 📚 API Documentation

### Base URL

```
http://localhost:8000
```

### Endpoints

#### Create Task Plan

**POST** `/api/plan`

Generate a task plan from a goal using LLM reasoning.

**Request Body:**
```json
{
  "goal_text": "Launch a product in 2 weeks",
  "timeline_weeks": 2,
  "include_dependencies": true
}
```

**Response:**
```json
{
  "goal": {
    "id": 1,
    "title": "Product Launch",
    "description": "Launch a product in 2 weeks",
    "created_at": "2024-01-15T10:00:00Z",
    "tasks": [...]
  },
  "total_estimated_hours": 68,
  "estimated_completion_date": "2024-01-29T10:00:00Z",
  "critical_path": []
}
```

#### Get All Goals

**GET** `/api/goals`

Retrieve all goals with their associated tasks.

**Response:**
```json
[
  {
    "id": 1,
    "title": "Product Launch",
    "description": "Launch a product in 2 weeks",
    "created_at": "2024-01-15T10:00:00Z",
    "tasks": [...]
  }
]
```

#### Get Specific Goal

**GET** `/api/goals/{goal_id}`

Retrieve a specific goal with its tasks.

#### Update Task Status

**PATCH** `/api/tasks/{task_id}/status`

Update task status.

**Query Parameters:**
- `status`: `pending`, `in_progress`, or `completed`

#### Delete Goal

**DELETE** `/api/goals/{goal_id}`

Delete a goal and all its associated tasks.

### Interactive API Documentation

Visit `http://localhost:8000/docs` when the backend is running for interactive Swagger UI documentation.

## 🎨 Frontend Features

### Goal Input Form
- Multi-line text area for goal description
- Timeline configuration (1-52 weeks)
- Option to include/exclude task dependencies
- Loading states and error handling

### Task Plan Visualization
- Task cards with priority indicators
- Status tracking with clickable icons
- Deadline and dependency information
- Estimated hours display

### Previous Goals
- Grid view of all created goals
- Quick task status overview
- Goal completion statistics

## 🏗️ Architecture

### Backend Structure

```
backend/
├── main.py              # FastAPI application
├── models.py            # SQLAlchemy database models
├── schemas.py           # Pydantic request/response schemas
├── database.py          # Database configuration
├── llm_service.py       # LLM integration service
├── requirements.txt     # Python dependencies
└── .env.template        # Environment template
```

### Frontend Structure

```
frontend/
├── src/
│   ├── App.js          # Main React component
│   ├── App.css         # Application styles
│   └── index.js        # React entry point
├── public/
│   └── index.html      # HTML template
└── package.json        # Node.js dependencies
```

### Database Schema

The application uses SQLite with the following main entities:

- **Goals**: Store goal information and metadata
- **Tasks**: Individual tasks with estimates, priorities, and deadlines
- **TaskDependencies**: Manage relationships between tasks

## 🧠 LLM Integration

### Prompt Engineering

The application uses carefully crafted prompts to ensure consistent, actionable task generation:

```
Break down this goal into actionable tasks with suggested deadlines and dependencies.

Goal: "{goal_text}"
Timeline: {timeline_weeks} weeks

Guidelines:
- Break complex goals into 5-15 actionable tasks
- Estimate realistic hours (1-40 hours per task)
- Set priorities based on impact and urgency
- Create logical task dependencies
- Distribute tasks across the timeline
- Be specific and actionable
```

### Fallback Mechanism

If the LLM service is unavailable, the application provides a basic task breakdown template to ensure continuous functionality.

## 🔍 Example Usage

1. **Goal Input**: "Launch a mobile app in 3 weeks"
2. **Generated Tasks**:
   - Market Research & Competitor Analysis (8h, High priority)
   - UI/UX Design & Wireframes (16h, High priority)
   - Frontend Development (24h, Medium priority)
   - Backend API Development (20h, Medium priority)
   - Testing & Quality Assurance (12h, Medium priority)
   - App Store Submission (4h, Low priority)
   - Marketing Materials (8h, Low priority)

3. **Dependencies**: Testing depends on Frontend/Backend completion, App Store submission depends on Testing, etc.

## 🧪 Testing

### Backend Testing
```bash
cd backend
python -m pytest  # If tests are implemented
```

### Frontend Testing
```bash
cd frontend
npm test
```

## 📈 Performance Considerations

- LLM responses are cached when possible
- Database queries are optimized with proper indexing
- Frontend uses React's built-in optimization features
- API includes CORS middleware for cross-origin requests

## 🛠️ Development

### Adding New Features

1. **Backend**: Add new endpoints in `main.py`, update schemas in `schemas.py`
2. **Frontend**: Create new components in `src/` directory
3. **Database**: Modify models in `models.py`, create migration scripts if needed

### Code Quality

- Use ESLint and Prettier for frontend code formatting
- Follow PEP 8 guidelines for Python backend code
- Add type hints for better code maintainability

## 🚀 Deployment

### Production Considerations

1. **Backend**:
   - Use production WSGI server (Gunicorn/uWSGI)
   - Configure proper CORS origins
   - Set up environment-specific configurations
   - Use PostgreSQL instead of SQLite for better performance

2. **Frontend**:
   - Run `npm run build` for production build
   - Serve static files through CDN
   - Configure API URL for production environment

3. **Security**:
   - Store API keys securely (environment variables/secrets manager)
   - Implement rate limiting
   - Add input validation and sanitization
   - Use HTTPS in production

### Docker Deployment (Optional)

Create `Dockerfile` for containerized deployment:

```dockerfile
# Backend Dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Troubleshooting

### Common Issues

1. **OpenAI API Key Error**: Ensure your API key is correctly set in the `.env` file
2. **CORS Issues**: Check that the frontend proxy is configured correctly in `package.json`
3. **Database Issues**: Delete `task_planner.db` file and restart the backend to reset the database
4. **Port Conflicts**: Modify the port numbers in the configuration if 8000 or 3000 are in use

### Getting Help

- Check the interactive API documentation at `/docs`
- Review console logs in both frontend and backend
- Ensure all dependencies are installed correctly

## 📊 Future Enhancements

- [ ] Gantt chart visualization for task timelines
- [ ] Team collaboration features
- [ ] Email notifications for deadlines
- [ ] Integration with calendar applications
- [ ] Advanced analytics and reporting
- [ ] Mobile app version
- [ ] Multiple LLM provider support
- [ ] Template-based goal creation
