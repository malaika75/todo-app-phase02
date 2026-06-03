'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import apiService from '../../services/api';
import ChatInterface from '../../components/ChatInterface';

export default function DashboardPage() {
  const router = useRouter();

  const [user, setUser] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [newTask, setNewTask] = useState('');
  const [editingTask, setEditingTask] = useState(null);
  const [editTitle, setEditTitle] = useState('');
  const [selectedFilter, setSelectedFilter] = useState('all');

  // 🔐 AUTH CHECK (ONLY PLACE FOR REDIRECT)
  useEffect(() => {
    const token = localStorage.getItem('token');

    if (!token) {
      router.push('/login');
      return;
    }

    try {
      // Decode JWT token to get user info
      const base64Url = token.split('.')[1];
      const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
      const payload = JSON.parse(atob(base64));

      const currentUser = {
        id: payload.sub,
        name: payload.name || 'User',
      };

      setUser(currentUser);
      fetchTasks(currentUser.id);
    } catch (err) {
      console.error('Token decode error:', err);
      localStorage.removeItem('token');
      router.push('/login');
    }
  }, []);

  // 📥 FETCH TASKS
  const fetchTasks = async (userId) => {
    try {
      setLoading(true);
      const data = await apiService.getTasks(userId);
      setTasks(data || []);
    } catch (err) {
      console.error('Fetch tasks error:', err);
      setError('Failed to fetch tasks: ' + err.message);

      // If unauthorized, redirect to login
      if (err.message.includes('401') || err.message.includes('Unauthorized') || err.message.includes('credentials')) {
        localStorage.removeItem('token');
        router.push('/login');
      }
    } finally {
      setLoading(false);
    }
  };

  // ➕ ADD TASK
  const handleAddTask = async (e) => {
    e.preventDefault();
    if (!newTask.trim()) return;

    try {
      const task = await apiService.createTask(user.id, {
        title: newTask.trim(),
        is_completed: false,
        created_at: new Date().toISOString(),
      });

      setTasks(prev => [...prev, task]);
      setNewTask('');
    } catch (err) {
      console.error('Create task error:', err);
      setError('Failed to create task: ' + err.message);

      // If unauthorized, redirect to login
      if (err.message.includes('401') || err.message.includes('Unauthorized') || err.message.includes('credentials')) {
        localStorage.removeItem('token');
        router.push('/login');
      }
    }
  };

  // ✅ TOGGLE COMPLETE
  const toggleTaskCompletion = async (task) => {
    try {
      const updated = await apiService.updateTask(user.id, task.id, {
        is_completed: !task.is_completed,
      });

      setTasks(prev =>
        prev.map(t => (t.id === task.id ? updated : t))
      );
    } catch (err) {
      console.error('Toggle task error:', err);
      setError('Failed to update task: ' + err.message);

      // If unauthorized, redirect to login
      if (err.message.includes('401') || err.message.includes('Unauthorized') || err.message.includes('credentials')) {
        localStorage.removeItem('token');
        router.push('/login');
      }
    }
  };

  // 🗑 DELETE TASK
  const deleteTask = async (taskId) => {
    try {
      await apiService.deleteTask(user.id, taskId);
      setTasks(prev => prev.filter(t => t.id !== taskId));
    } catch (err) {
      console.error('Delete task error:', err);
      setError('Failed to delete task: ' + err.message);

      // If unauthorized, redirect to login
      if (err.message.includes('401') || err.message.includes('Unauthorized') || err.message.includes('credentials')) {
        localStorage.removeItem('token');
        router.push('/login');
      }
    }
  };

  // ✏️ EDIT TASK
  const startEditing = (task) => {
    setEditingTask(task.id);
    setEditTitle(task.title);
  };

  const saveEdit = async () => {
    if (!editTitle.trim()) return;

    try {
      const updated = await apiService.updateTask(user.id, editingTask, {
        title: editTitle.trim(),
      });

      setTasks(prev =>
        prev.map(t => (t.id === editingTask ? updated : t))
      );

      setEditingTask(null);
      setEditTitle('');
    } catch (err) {
      console.error('Save edit error:', err);
      setError('Failed to update task: ' + err.message);

      // If unauthorized, redirect to login
      if (err.message.includes('401') || err.message.includes('Unauthorized') || err.message.includes('credentials')) {
        localStorage.removeItem('token');
        router.push('/login');
      }
    }
  };

  const cancelEdit = () => {
    setEditingTask(null);
    setEditTitle('');
  };

  // 🔍 FILTER + SORT
  const filteredTasks = tasks.filter(task => {
    if (selectedFilter === 'active') return !task.is_completed;
    if (selectedFilter === 'completed') return task.is_completed;
    return true;
  });

  const sortedTasks = [...filteredTasks].sort(
    (a, b) => new Date(b.created_at) - new Date(a.created_at)
  );



  if (loading && !user) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
        Loading...
      </div>
    );
  }

  // Format date helper
  const formatDate = (dateString) => {
    if (!dateString) return 'Just now';
    const date = new Date(dateString);
    const now = new Date();
    const diffInHours = (now - date) / (1000 * 60 * 60);

    // If less than 24 hours ago, show relative time
    if (diffInHours < 24) {
      return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    }

    // Otherwise show date and time
    return date.toLocaleString([], {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className="min-h-screen bg-background-light">
      {/* Sidebar */}
      <div className="fixed inset-y-0 left-0 w-64 bg-white shadow-md z-10">
        <div className="p-6">
          <h1 className="text-xl font-bold text-text-primary mb-8">Todo App</h1>
          <nav className="space-y-2">
            <a href="/dashboard" className="flex items-center px-4 py-3 rounded-lg bg-blue-50 text-blue-600 font-medium">
              <svg className="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2H5a2 2 0 00-2-2z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 5a2 2 0 012-2h4a2 2 0 012 2v6H8V5z" />
              </svg>
              Dashboard
            </a>
            <a href="/all-tasks" className="flex items-center px-4 py-3 rounded-lg text-text-secondary hover:bg-gray-50 hover:text-text-primary transition-colors duration-200">
              <svg className="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
              All Tasks
            </a>
            <a href="/calendar" className="flex items-center px-4 py-3 rounded-lg text-text-secondary hover:bg-gray-50 hover:text-text-primary transition-colors duration-200">
              <svg className="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
              </svg>
              Calendar
            </a>
            {/* <a href="/messages" className="flex items-center px-4 py-3 rounded-lg text-text-secondary hover:bg-gray-50 hover:text-text-primary transition-colors duration-200">
              <svg className="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
              </svg>
              Messages
            </a> */}
          </nav>
        </div>
      </div>

      {/* Main Content */}
      <div className="ml-64">
        {/* Header */}
        <header className="bg-white shadow-sm border-b border-border">
          <div className="px-6 py-4">
            <div className="flex justify-between items-center">
              <div>
                <h1 className="text-2xl font-bold text-text-primary">Dashboard</h1>
                <p className="text-text-secondary">Welcome back, {user?.name}</p>
              </div>
              <div className="w-10 h-10 rounded-avatar bg-blue-100 flex items-center justify-center cursor-pointer">
                <span className="text-sm font-medium text-blue-600">
                  {user?.name?.charAt(0)?.toUpperCase() || 'U'}
                </span>
              </div>
            </div>
          </div>
        </header>

        <main className="p-6">
          {error && (
            <div className="mb-6 p-3 bg-red-50 border border-red-200 rounded-input text-red-700 text-sm">
              {error}
            </div>
          )}

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Left Column - Today Tasks */}
            <div className="lg:col-span-2 space-y-6">
              {/* Today Tasks Section */}
              <div className="dashboard-section">
                <div className="flex justify-between items-center mb-4">
                  <h2 className="text-xl font-bold text-text-primary">Today</h2>
                  <div className="flex space-x-2">
                    <button
                      onClick={() => setSelectedFilter('all')}
                      className={`px-3 py-1 rounded-lg text-sm ${selectedFilter === 'all' ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-600'}`}
                    >
                      All ({tasks.length})
                    </button>
                    <button
                      onClick={() => setSelectedFilter('active')}
                      className={`px-3 py-1 rounded-lg text-sm ${selectedFilter === 'active' ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-600'}`}
                    >
                      Active ({tasks.filter(t => !t.is_completed).length})
                    </button>
                    <button
                      onClick={() => setSelectedFilter('completed')}
                      className={`px-3 py-1 rounded-lg text-sm ${selectedFilter === 'completed' ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-600'}`}
                    >
                      Completed ({tasks.filter(t => t.is_completed).length})
                    </button>
                  </div>
                </div>

                {loading ? (
                  <div className="flex justify-center py-8">
                    <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-blue-500"></div>
                  </div>
                ) : sortedTasks.length === 0 ? (
                  <div className="text-center py-8">
                    <p className="text-text-secondary">No tasks found. Add your first task!</p>
                  </div>
                ) : (
                  <div className="space-y-3">
                    {/* {sortedTasks.map((task) => (
                      <div
                        key={task.id}
                        className={`flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-all duration-200 ${
                          task.is_completed ? 'animate-taskComplete' : 'hover-lift'
                        }`}
                      >
                        <div className="flex items-center space-x-3">
                          <input
                            type="checkbox"
                            checked={task.is_completed}
                            onChange={() => toggleTaskCompletion(task.id, task.is_completed)}
                            className="h-5 w-5 text-blue-600 rounded focus:ring-blue-500 cursor-pointer transition-transform duration-150 hover:scale-110"
                          />
                          <div>
                            <span
                              className={`text-base transition-all duration-200 block ${
                                task.is_completed ? 'line-through text-text-tertiary' : 'text-text-primary'
                              }`}
                            >
                              {task.title}
                            </span>
                            {task.created_at && (
                              <span className="text-xs text-text-tertiary">
                                Added at {formatDate(task.created_at)}
                              </span>
                            )}
                          </div>
                        </div>
                        <div className="flex items-center space-x-2">
                          <button
                            onClick={() => startEditing(task)}
                            className="p-1 text-text-secondary hover:text-blue-600 transition-colors"
                          >
                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                            </svg>
                          </button>
                          <button
                            onClick={() => deleteTask(task.id)}
                            className="p-1 text-text-secondary hover:text-red-600 transition-colors"
                          >
                            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                            </svg>
                          </button>
                        </div>
                      </div>
                    ))}
                  </div> */}
                  
  {sortedTasks.map((task) => (
    <div
      key={task.id}
      className={`flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-all duration-200 ${
        task.is_completed ? 'opacity-70' : ''
      }`}
    >
      <div className="flex items-center space-x-3">
        <input
          type="checkbox"
          checked={task.is_completed}
          onChange={() => toggleTaskCompletion(task)}
          className="h-5 w-5 cursor-pointer"
        />

        <div>
          {editingTask === task.id ? (
            <input
              value={editTitle}
              onChange={(e) => setEditTitle(e.target.value)}
              className="border rounded px-2 py-1 text-sm"
              autoFocus
            />
          ) : (
            <span
              className={`block ${
                task.is_completed ? 'line-through text-gray-400' : ''
              }`}
            >
              {task.title}
            </span>
          )}

          {task.created_at && (
            <span className="text-xs text-gray-400">
              Added at {formatDate(task.created_at)}
            </span>
          )}
        </div>
      </div>

      <div className="flex items-center gap-2">
        {editingTask === task.id ? (
          <>
            <button onClick={saveEdit} className="text-green-600 text-sm">
              Save
            </button>
            <button onClick={cancelEdit} className="text-gray-500 text-sm">
              Cancel
            </button>
          </>
        ) : (
          <>
            <button
              onClick={() => startEditing(task)}
              className="text-blue-600"
            >
              ✏️
            </button>
            <button
              onClick={() => deleteTask(task.id)}
              className="text-red-600"
            >
              🗑
            </button>
          </>
        )}
      </div>
    </div>
  ))}
</div>
)}
</div>

              {/* Add Task Form */}
              <div className="dashboard-section">
                <form onSubmit={handleAddTask} className="flex gap-4">
                  <input
                    type="text"
                    value={newTask}
                    onChange={(e) => setNewTask(e.target.value)}
                    placeholder="Add a new task..."
                    className="input-field flex-1"
                  />
                  <button
                    type="submit"
                    className="btn-primary px-6"
                  >
                    Add
                  </button>
                </form>
              </div>
            </div>

            {/* Right Column - Timeline & Stats */}
            <div className="space-y-6">
              {/* Task Timeline */}
              <div className="dashboard-section">
                <div className="flex justify-between items-center mb-4">
                  <h3 className="font-bold text-text-primary">Task Timeline</h3>
                  <button className="text-sm text-blue-500 hover:text-blue-600">Today</button>
                </div>

                <div className="space-y-4">
                  {sortedTasks.slice(0, 5).map((task, index) => (
                    <div key={task.id} className="flex items-start">
                      <div className="flex flex-col items-center mr-4">
                        <div className={`w-3 h-3 rounded-full ${task.is_completed ? 'bg-green-500' : 'bg-blue-500'}`}></div>
                        {index < sortedTasks.length - 1 && <div className="w-0.5 h-8 bg-border"></div>}
                      </div>
                      <div className="flex-1">
                        <div className={`rounded-lg px-3 py-2 inline-block ${task.is_completed ? 'bg-green-50' : 'bg-blue-50'}`}>
                          <span className={`text-sm ${task.is_completed ? 'text-green-600' : 'text-blue-600'}`}>
                            {task.title}
                          </span>
                        </div>
                        <p className="text-xs text-text-tertiary mt-1">
                          {task.created_at ? formatDate(task.created_at) : 'Just now'}
                        </p>
                      </div>
                    </div>
                  ))}

                  {sortedTasks.length === 0 && (
                    <div className="text-center py-4 text-text-tertiary text-sm">
                      No tasks to show in timeline
                    </div>
                  )}
                </div>
              </div>

              {/* Task Statistics */}
              <div className="dashboard-section">
                <h3 className="font-bold text-text-primary mb-4">Statistics</h3>

                <div className="space-y-4">
                  <div className="bg-blue-50 rounded-lg p-4">
                    <div className="flex justify-between items-center mb-2">
                      <span className="text-sm text-text-secondary">Completed Tasks</span>
                      <span className="text-sm font-medium text-blue-600">
                        {tasks.filter(t => t.is_completed).length}/{tasks.length}
                      </span>
                    </div>
                    <div className="h-2 bg-blue-100 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-blue-500"
                        style={{ width: `${tasks.length > 0 ? (tasks.filter(t => t.is_completed).length / tasks.length) * 100 : 0}%` }}
                      ></div>
                    </div>
                  </div>

                  <div className="bg-green-50 rounded-lg p-4">
                    <div className="flex justify-between items-center mb-2">
                      <span className="text-sm text-text-secondary">Active Tasks</span>
                      <span className="text-sm font-medium text-green-600">
                        {tasks.filter(t => !t.is_completed).length}/{tasks.length}
                      </span>
                    </div>
                    <div className="h-2 bg-green-100 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-green-500"
                        style={{ width: `${tasks.length > 0 ? (tasks.filter(t => !t.is_completed).length / tasks.length) * 100 : 0}%` }}
                      ></div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </main>

        {/* Include the ChatInterface component */}
        <ChatInterface />
      </div>
    </div>
  );
}