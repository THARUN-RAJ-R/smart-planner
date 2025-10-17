import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { format } from 'date-fns';
import { Target, Clock, CheckCircle, Circle, Calendar, Users, ChevronDown, ChevronRight, AlertTriangle, Link, BarChart3, Table } from 'lucide-react';
import './App.css';

function App() {
  const [goalText, setGoalText] = useState('');
  const [timelineWeeks, setTimelineWeeks] = useState(2);
  const [includeDependencies, setIncludeDependencies] = useState(true);
  const [loading, setLoading] = useState(false);
  const [taskPlan, setTaskPlan] = useState(null);
  const [goals, setGoals] = useState([]);
  const [error, setError] = useState('');
  const [expandedDependencies, setExpandedDependencies] = useState(new Set());
  const [viewMode, setViewMode] = useState('cards'); // 'cards' or 'table'
  const [selectedGoal, setSelectedGoal] = useState(null); // For viewing previous goals

  const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000';

  useEffect(() => {
    loadGoals();
  }, []);  // eslint-disable-line react-hooks/exhaustive-deps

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

  const getDependencyTypeColor = (type) => {
    switch (type) {
      case 'prerequisite': return '#3b82f6';
      case 'resource': return '#8b5cf6';
      case 'approval': return '#f59e0b';
      case 'blocking': return '#ef4444';
      default: return '#6b7280';
    }
  };

  const toggleDependencyExpansion = (taskId) => {
    const newExpanded = new Set(expandedDependencies);
    if (newExpanded.has(taskId)) {
      newExpanded.delete(taskId);
    } else {
      newExpanded.add(taskId);
    }
    setExpandedDependencies(newExpanded);
  };

  const formatSuggestedDate = (task) => {
    if (task.suggested_start_date) {
      return format(new Date(task.suggested_start_date), 'MMM dd, yyyy');
    }
    return 'Available now';
  };

  const canStartImmediately = (task) => {
    return !task.dependencies || task.dependencies.length === 0;
  };

  const getDependencyNames = (task, allTasks) => {
    if (!task.dependencies || task.dependencies.length === 0) return '—';
    return task.dependencies.map(dep => dep.task_title || `Task ${dep.task_id}`).join(', ');
  };

  const getGoalStatus = (goal) => {
    const tasks = goal.tasks || [];
    if (tasks.length === 0) return 'not_started';
    
    const completedTasks = tasks.filter(t => t.status === 'completed').length;
    const inProgressTasks = tasks.filter(t => t.status === 'in_progress').length;
    
    if (completedTasks === tasks.length) return 'completed';
    if (inProgressTasks > 0 || completedTasks > 0) return 'in_progress';
    return 'not_started';
  };

  const getGoalStatusLabel = (status) => {
    switch (status) {
      case 'completed': return 'Completed';
      case 'in_progress': return 'In Progress';
      case 'not_started': return 'Not Started';
      default: return 'Unknown';
    }
  };

  const getGoalStatusColor = (status) => {
    switch (status) {
      case 'completed': return '#10b981';
      case 'in_progress': return '#f59e0b';
      case 'not_started': return '#6b7280';
      default: return '#6b7280';
    }
  };

  const openPreviousGoal = (goal) => {
    setSelectedGoal({
      ...goal,
      total_estimated_hours: goal.tasks.reduce((sum, task) => sum + (task.estimated_hours || 0), 0),
      estimated_completion_date: goal.tasks.length > 0 ? 
        new Date(Math.max(...goal.tasks.map(t => new Date(t.deadline)))) : new Date()
    });
    setViewMode('cards'); // Default to card view when opening previous goal
  };

  const getStatusIcon = (status, taskId) => {
    switch (status) {
      case 'completed':
        return <CheckCircle 
          className="status-icon completed" 
          onClick={() => updateTaskStatus(taskId, 'pending')}
        />;
      case 'in_progress':
        return <Clock 
          className="status-icon in-progress" 
          onClick={() => updateTaskStatus(taskId, 'completed')}
        />;
      default:
        return <Circle 
          className="status-icon pending" 
          onClick={() => updateTaskStatus(taskId, 'in_progress')}
        />;
    }
  };

  return (
    <div className="App">
      <header className="app-header">
        <div className="header-content">
          <Target className="logo" />
          <h1>Smart Task Planner</h1>
          <p>Break your goals into actionable tasks with AI reasoning</p>
        </div>
      </header>

      <main className="main-content">
        {/* Goal Input Form */}
        <section className="goal-input-section">
          <form onSubmit={generatePlan} className="goal-form">
            <div className="form-group">
              <label htmlFor="goalText">What's your goal?</label>
              <textarea
                id="goalText"
                value={goalText}
                onChange={(e) => setGoalText(e.target.value)}
                placeholder="e.g., Launch a product in 2 weeks, Learn React in 1 month, Organize a team event..."
                required
                rows={3}
              />
            </div>
            
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="timeline">Timeline (weeks)</label>
                <input
                  id="timeline"
                  type="number"
                  value={timelineWeeks}
                  onChange={(e) => setTimelineWeeks(parseInt(e.target.value))}
                  min={1}
                  max={52}
                />
              </div>
              
              <div className="form-group">
                <label className="checkbox-label">
                  <input
                    type="checkbox"
                    checked={includeDependencies}
                    onChange={(e) => setIncludeDependencies(e.target.checked)}
                  />
                  Include task dependencies
                </label>
              </div>
            </div>
            
            <button type="submit" disabled={loading || !goalText.trim()}>
              {loading ? 'Generating Plan...' : 'Generate Task Plan'}
            </button>
          </form>
        </section>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {/* Latest Generated Plan or Selected Previous Goal */}
        {(taskPlan || selectedGoal) && (
          <section className="task-plan-section">
            <div className="section-header">
              <h2>{selectedGoal ? 'Previous Goal Details' : 'Generated Task Plan'}</h2>
              {selectedGoal && (
                <button 
                  className="back-button"
                  onClick={() => setSelectedGoal(null)}
                >
                  ← Back to Latest Plan
                </button>
              )}
            </div>
            <div className="plan-summary">
              <div className="summary-item">
                <Calendar className="summary-icon" />
                <div>
                  <strong>Completion Date</strong>
                  <span>{format(new Date((selectedGoal || taskPlan).estimated_completion_date), 'MMM dd, yyyy')}</span>
                </div>
              </div>
              <div className="summary-item">
                <Clock className="summary-icon" />
                <div>
                  <strong>Total Hours</strong>
                  <span>{(selectedGoal || taskPlan).total_estimated_hours}h</span>
                </div>
              </div>
              {selectedGoal && (
                <div className="summary-item">
                  <Target className="summary-icon" />
                  <div>
                    <strong>Status</strong>
                    <span style={{ color: getGoalStatusColor(getGoalStatus(selectedGoal)) }}>
                      {getGoalStatusLabel(getGoalStatus(selectedGoal))}
                    </span>
                  </div>
                </div>
              )}
            </div>
            
            {/* View Toggle */}
            <div className="view-toggle">
              <button 
                className={`toggle-btn ${viewMode === 'cards' ? 'active' : ''}`}
                onClick={() => setViewMode('cards')}
              >
                <BarChart3 size={16} />
                Card View
              </button>
              <button 
                className={`toggle-btn ${viewMode === 'table' ? 'active' : ''}`}
                onClick={() => setViewMode('table')}
              >
                <Table size={16} />
                Timeline Table
              </button>
            </div>

            <div className="goal-card">
              <h3>{(selectedGoal || taskPlan.goal).title}</h3>
              <p>{(selectedGoal || taskPlan.goal).description}</p>
              
              {viewMode === 'table' ? (
                <div className="timeline-table">
                  <table className="task-timeline-table">
                    <thead>
                      <tr>
                        <th>Task</th>
                        <th>Can Start Immediately?</th>
                        <th>Depends On</th>
                        <th>Estimated Hours</th>
                        <th>Priority</th>
                        <th>Deadline</th>
                      </tr>
                    </thead>
                    <tbody>
                      {(selectedGoal?.tasks || taskPlan.goal.tasks).map((task) => (
                        <tr key={task.id} className={`task-row ${task.status}`}>
                          <td className="task-name">
                            {getStatusIcon(task.status, task.id)}
                            <span>{task.title}</span>
                          </td>
                          <td className="can-start">
                            {canStartImmediately(task) ? (
                              <span className="yes-indicator">✅ Yes</span>
                            ) : (
                              <span className="no-indicator">❌ No</span>
                            )}
                          </td>
                          <td className="dependencies-cell">
                            {getDependencyNames(task, selectedGoal?.tasks || taskPlan.goal.tasks)}
                            {task.dependencies && task.dependencies.length > 0 && (
                              <div className="dependency-reason">
                                {task.dependencies[0].explanation}
                              </div>
                            )}
                          </td>
                          <td className="hours">{task.estimated_hours}h</td>
                          <td className="priority">
                            <span 
                              className="priority-badge-small"
                              style={{ backgroundColor: getPriorityColor(task.priority) }}
                            >
                              {task.priority}
                            </span>
                          </td>
                          <td className="deadline">{format(new Date(task.deadline), 'MMM dd')}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <div className="tasks-list">
                {(selectedGoal?.tasks || taskPlan.goal.tasks).map((task) => (
                  <div key={task.id} className={`task-card ${task.status}`}>
                    <div className="task-header">
                      {getStatusIcon(task.status, task.id)}
                      <h4>{task.title}</h4>
                      <div className="task-meta">
                        <span 
                          className="priority-badge" 
                          style={{ backgroundColor: getPriorityColor(task.priority) }}
                        >
                          {task.priority}
                        </span>
                        <span className="hours-badge">{task.estimated_hours}h</span>
                      </div>
                    </div>
                    
                    <p className="task-description">{task.description}</p>
                    
                    <div className="task-footer">
                      <div>
                        <span className="deadline">
                          Due: {format(new Date(task.deadline), 'MMM dd, yyyy')}
                        </span>
                        <span className="suggested-start">
                          Start: {formatSuggestedDate(task)}
                        </span>
                      </div>
                      {task.dependencies && task.dependencies.length > 0 && (
                        <div className="dependencies-section">
                          <button 
                            className="dependencies-toggle"
                            onClick={() => toggleDependencyExpansion(task.id)}
                          >
                            {expandedDependencies.has(task.id) ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
                            <Users size={14} />
                            {task.dependencies.length} Dependencies
                          </button>
                          {expandedDependencies.has(task.id) && (
                            <div className="dependencies-details">
                              {task.dependencies.map((dep, index) => (
                                <div key={index} className="dependency-item">
                                  <div className="dependency-header">
                                    <Link size={12} />
                                    <span className="dependency-task">{dep.task_title || `Task ${dep.task_id}`}</span>
                                    <span 
                                      className="dependency-type"
                                      style={{ backgroundColor: getDependencyTypeColor(dep.dependency_type) }}
                                    >
                                      {dep.dependency_type}
                                    </span>
                                    {dep.is_critical && <AlertTriangle size={12} className="critical-icon" />}
                                  </div>
                                  {dep.explanation && (
                                    <p className="dependency-explanation">{dep.explanation}</p>
                                  )}
                                </div>
                              ))}
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
                </div>
              )}
            </div>
          </section>
        )}

        {/* Previous Goals */}
        {goals.length > 0 && (
          <section className="previous-goals-section">
            <h2>Previous Goals</h2>
            <div className="goals-grid">
              {goals.map((goal) => (
                <div key={goal.id} className="goal-card" onClick={() => openPreviousGoal(goal)} style={{cursor: 'pointer'}}>
                  <h3>{goal.title}</h3>
                  <p>{goal.description}</p>
                  <div className="goal-stats">
                    <span>Tasks: {goal.tasks.length}</span>
                    <span>
                      Completed: {goal.tasks.filter(t => t.status === 'completed').length}
                    </span>
                  </div>
                  
                  <div className="tasks-preview">
                    {goal.tasks.slice(0, 3).map((task) => (
                      <div key={task.id} className={`task-preview ${task.status}`}>
                        {getStatusIcon(task.status, task.id)}
                        <span>{task.title}</span>
                      </div>
                    ))}
                    {goal.tasks.length > 3 && (
                      <div className="more-tasks">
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
