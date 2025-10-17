# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Development Commands

### Running the Application
```bash
# Start backend API server
python main.py
# API available at http://localhost:8000

# View interactive API documentation
# Visit http://localhost:8000/docs
```

### Environment Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Set up environment variables (required)
cp .env.template .env
# Edit .env and add your OPENAI_API_KEY
```

### Database Management
```bash
# Database is auto-created on first run (SQLite)
# To reset database, delete: task_planner.db

# No migrations - uses SQLAlchemy create_all() on startup
```

## Architecture Overview

### Core Components
- **main.py**: FastAPI application with all API endpoints and business logic
- **llm_service.py**: OpenAI integration with intelligent fallback system for different goal types
- **models.py**: SQLAlchemy models for Goals, Tasks, and TaskDependencies
- **database.py**: Database connection and session management
- **schemas.py**: Pydantic models for API request/response validation

### Key Design Patterns

#### LLM Integration Architecture
The LLM service (`llm_service.py`) implements a sophisticated fallback system:
- Primary: OpenAI GPT-4 with structured JSON prompts
- Fallback: Context-aware task templates for different domains (software dev, events, learning, etc.)
- Each fallback template includes realistic dependencies and hour estimates

#### Task Dependency System
Three-table relationship model enables complex dependency tracking:
- Tasks can have multiple dependencies
- Dependencies include explanations, types (prerequisite/resource/approval), and criticality flags
- Backend builds enhanced dependency info with explanations in `build_task_dependencies()`

#### API Response Enhancement
The `/api/plan` endpoint includes complex business logic:
- Creates goal and tasks in database
- Maps task indices to database IDs for dependency creation
- Generates contextual dependency explanations based on task titles
- Calculates suggested start dates based on dependencies

### Data Flow Architecture
1. User submits goal text → `/api/plan`
2. LLM service generates structured task plan
3. Database persistence with dependency mapping
4. Enhanced response building with dependency explanations
5. Frontend receives enriched task data with timelines

## Important Implementation Details

### LLM Prompt Engineering
The system uses domain-specific prompting with JSON output format requirements. The prompt in `_create_planning_prompt()` is carefully structured for consistent results.

### Dependency Logic
Task dependencies are created with intelligent explanations based on keyword matching in task titles (lines 130-162 in main.py). This provides contextual explanations like "Database must be configured before API development" rather than generic dependency messages.

### Error Handling Strategy
- LLM failures gracefully fall back to template-based task generation
- JSON parsing errors trigger text-based task extraction
- Database operations use proper transaction handling

### Database Schema Notes
- Uses SQLite with foreign key relationships
- TaskDependency table includes rich metadata (explanation, type, criticality)
- All models include created_at/updated_at timestamps
- Cascade deletes ensure data consistency when goals are removed

## Configuration

### Required Environment Variables
- `OPENAI_API_KEY`: Required for LLM functionality
- `DATABASE_URL`: Defaults to SQLite file (task_planner.db)
- `API_HOST`: Defaults to 0.0.0.0
- `API_PORT`: Defaults to 8000

### LLM Model Configuration
Currently configured for `gpt-4o-mini` in `llm_service.py` line 22. Can be changed to other OpenAI models based on requirements.

## Project Context

This is an AI-powered task planning application that breaks user goals into actionable tasks with dependencies and timelines. The backend serves a React frontend (in parent directory) and provides comprehensive task management capabilities with intelligent LLM-powered task generation.
