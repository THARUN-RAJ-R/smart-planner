import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { format } from 'date-fns';
import { Target, Clock, CheckCircle, Circle, Calendar, Users } from 'lucide-react';
import './App.css';

function App() {
  const [goalText, setGoalText] = useState('');
  const [timelineWeeks, setTimelineWeeks] = useState(2);
  const [includeDependencies, setIncludeDependencies] = useState(true);
  const [loading, setLoading] = useState(false);
  const [taskPlan, setTaskPlan] = useState(null);
  const [goals, setGoals] = useState([]);
  const [error, setError] = useState('');

  const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  useEffect(() => {
    loadGoals();
  }, []);

  const loadGoals = async () => {
    try {
      const response = await axios.get(`${API_BASE}/api/goals`);
      setGoals(response.data);
    } catch (err) {
      console.error('Failed to load goals:', err);
    }
  };

  const generatePlan = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    
    try {
      const response = await axios.post(`${API_BASE}/api/plan`, {
        goal_text: goalText,
        timeline_weeks: timelineWeeks,
        include_dependencies: includeDependencies
      });
      
      setTaskPlan(response.data);
      setGoalText('');
      await loadGoals();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to generate task plan');
    } finally {
      setLoading(false);
    }
  };

  const updateTaskStatus = async (taskId, status) => {
    try {
      await axios.patch(`${API_BASE}/api/tasks/${taskId}/status?status=${status}`);
      await loadGoals();
      
      // Update current plan if showing
      if (taskPlan) {
        setTaskPlan(prev => ({
          ...prev,
          goal: {
            ...prev.goal,
            tasks: prev.goal.tasks.map(task =>
              task.id === taskId ? { ...task, status } : task
            )
          }
        }));
      }
    } catch (err) {
      setError('Failed to update task status');
    }
  };

  const getPriorityColor = (priority) => {
    switch (priority) {
      case 'high': return '#ef4444';
      case 'medium': return '#f59e0b';
      case 'low': return '#10b981';
      default: return '#6b7280';
    }
  };

  const getStatusIcon = (status, taskId) => {
    switch (status) {
      case 'completed':
        return <CheckCircle 
          className=\"status-icon completed\" 
          onClick={() => updateTaskStatus(taskId, 'pending')}
        />;
      case 'in_progress':
        return <Clock 
          className=\"status-icon in-progress\" 
          onClick={() => updateTaskStatus(taskId, 'completed')}
        />;
      default:
        return <Circle 
          className=\"status-icon pending\" 
          onClick={() => updateTaskStatus(taskId, 'in_progress')}
        />;
    }
  };

  return (
    <div className=\"App\">
      <header className=\"app-header\">
        <div className=\"header-content\">
          <Target className=\"logo\" />
          <h1>Smart Task Planner</h1>
          <p>Break your goals into actionable tasks with AI reasoning</p>
        </div>
      </header>

      <main className=\"main-content\">
        {/* Goal Input Form */}
        <section className=\"goal-input-section\">
          <form onSubmit={generatePlan} className=\"goal-form\">
            <div className=\"form-group\">
              <label htmlFor=\"goalText\">What's your goal?</label>
              <textarea
                id=\"goalText\"
                value={goalText}
                onChange={(e) => setGoalText(e.target.value)}
                placeholder=\"e.g., Launch a product in 2 weeks, Learn React in 1 month, Organize a team event...\"
                required
                rows={3}
              />
            </div>
            
            <div className=\"form-row\">
              <div className=\"form-group\">
                <label htmlFor=\"timeline\">Timeline (weeks)</label>
                <input
                  id=\"timeline\"
                  type=\"number\"
                  value={timelineWeeks}
                  onChange={(e) => setTimelineWeeks(parseInt(e.target.value))}
                  min={1}
                  max={52}
                />
              </div>
              
              <div className=\"form-group\">
                <label className=\"checkbox-label\">
                  <input
                    type=\"checkbox\"
                    checked={includeDependencies}
                    onChange={(e) => setIncludeDependencies(e.target.checked)}
                  />
                  Include task dependencies
                </label>
              </div>
            </div>
            
            <button type=\"submit\" disabled={loading || !goalText.trim()}>
              {loading ? 'Generating Plan...' : 'Generate Task Plan'}
            </button>
          </form>
        </section>

        {error && (
          <div className=\"error-message\">
            {error}
          </div>
        )}

        {/* Latest Generated Plan */}
        {taskPlan && (
          <section className=\"task-plan-section\">
            <h2>Generated Task Plan</h2>
            <div className=\"plan-summary\">
              <div className=\"summary-item\">
                <Calendar className=\"summary-icon\" />
                <div>
                  <strong>Completion Date</strong>
                  <span>{format(new Date(taskPlan.estimated_completion_date), 'MMM dd, yyyy')}</span>
                </div>
              </div>
              <div className=\"summary-item\">
                <Clock className=\"summary-icon\" />
                <div>
                  <strong>Total Hours</strong>
                  <span>{taskPlan.total_estimated_hours}h</span>
                </div>
              </div>
            </div>
            
            <div className=\"goal-card\">
              <h3>{taskPlan.goal.title}</h3>
              <p>{taskPlan.goal.description}</p>
              
              <div className=\"tasks-list\">
                {taskPlan.goal.tasks.map((task) => (
                  <div key={task.id} className={`task-card ${task.status}`}>
                    <div className=\"task-header\">
                      {getStatusIcon(task.status, task.id)}
                      <h4>{task.title}</h4>
                      <div className=\"task-meta\">
                        <span 
                          className=\"priority-badge\" 
                          style={{ backgroundColor: getPriorityColor(task.priority) }}
                        >
                          {task.priority}
                        </span>
                        <span className=\"hours-badge\">{task.estimated_hours}h</span>
                      </div>
                    </div>
                    
                    <p className=\"task-description\">{task.description}</p>
                    
                    <div className=\"task-footer\">
                      <span className=\"deadline\">
                        Due: {format(new Date(task.deadline), 'MMM dd, yyyy')}
                      </span>
                      {task.dependencies.length > 0 && (
                        <span className=\"dependencies\">
                          <Users size={14} />
                          Depends on {task.dependencies.length} task(s)
                        </span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </section>
        )}

        {/* Previous Goals */}
        {goals.length > 0 && (
          <section className=\"previous-goals-section\">
            <h2>Previous Goals</h2>
            <div className=\"goals-grid\">
              {goals.map((goal) => (
                <div key={goal.id} className=\"goal-card\">
                  <h3>{goal.title}</h3>
                  <p>{goal.description}</p>
                  <div className=\"goal-stats\">
                    <span>Tasks: {goal.tasks.length}</span>
                    <span>
                      Completed: {goal.tasks.filter(t => t.status === 'completed').length}
                    </span>
                  </div>
                  
                  <div className=\"tasks-preview\">
                    {goal.tasks.slice(0, 3).map((task) => (
                      <div key={task.id} className={`task-preview ${task.status}`}>
                        {getStatusIcon(task.status, task.id)}
                        <span>{task.title}</span>
                      </div>
                    ))}
                    {goal.tasks.length > 3 && (
                      <div className=\"more-tasks\">
                        +{goal.tasks.length - 3} more tasks
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
