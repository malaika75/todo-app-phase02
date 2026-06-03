'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import apiService from '../../services/api';

export default function AllTasksPage() {
  const [user, setUser] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [editingTask, setEditingTask] = useState(null);
  const [editTitle, setEditTitle] = useState('');
  const [selectedFilter, setSelectedFilter] = useState('all'); // all, active, completed
  const router = useRouter();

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

  if (loading && !user) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
        Loading...
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background-light">
      {/* Sidebar */}
      <div className="fixed inset-y-0 left-0 w-64 bg-white shadow-md z-10">
        <div className="p-6">
          <h1 className="text-xl font-bold text-text-primary mb-8">Todo App</h1>
          <nav className="space-y-2">
            <a href="/dashboard" className="flex items-center px-4 py-3 rounded-lg text-text-secondary hover:bg-gray-50 hover:text-text-primary transition-colors duration-200">
              <svg className="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 7v10a2 2 0 002 2h14a2 2 0 002-2V9a2 2 0 00-2-2H5a2 2 0 00-2-2z" />
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 5a2 2 0 012-2h4a2 2 0 012 2v6H8V5z" />
              </svg>
              Dashboard
            </a>
            <a href="/all-tasks" className="flex items-center px-4 py-3 rounded-lg bg-blue-50 text-blue-600 font-medium">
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
          </nav>
        </div>
      </div>

      {/* Main Content */}
      <div className="ml-64">
        <div className="p-6">
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-text-primary">All Tasks</h1>
            <p className="text-text-secondary">Manage all your tasks in one place</p>
          </div>

          {error && (
            <div className="mb-6 p-3 bg-red-50 border border-red-200 rounded-input text-red-700 text-sm">
              {error}
            </div>
          )}

          <div className="mb-6">
            <div className="flex space-x-2">
              <button
                onClick={() => setSelectedFilter('all')}
                className={`px-4 py-2 rounded-lg text-sm ${selectedFilter === 'all' ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-600'}`}
              >
                All ({tasks.length})
              </button>
              <button
                onClick={() => setSelectedFilter('active')}
                className={`px-4 py-2 rounded-lg text-sm ${selectedFilter === 'active' ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-600'}`}
              >
                Active ({tasks.filter(t => !t.is_completed).length})
              </button>
              <button
                onClick={() => setSelectedFilter('completed')}
                className={`px-4 py-2 rounded-lg text-sm ${selectedFilter === 'completed' ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-600'}`}
              >
                Completed ({tasks.filter(t => t.is_completed).length})
              </button>
            </div>
          </div>

          <div className="space-y-4">
            {loading ? (
              <div className="flex justify-center py-8">
                <div className="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-blue-500"></div>
              </div>
            ) : sortedTasks.length === 0 ? (
              <div className="text-center py-12">
                <p className="text-text-secondary text-lg">No tasks found. Add your first task!</p>
              </div>
            ) : (
              sortedTasks.map((task) => (
                <div
                  key={task.id}
                  className={`flex items-center justify-between p-4 bg-white rounded-lg shadow-sm hover:shadow-md transition-all duration-200 ${
                    task.is_completed ? 'opacity-70' : ''
                  }`}
                >
                  <div className="flex items-center space-x-4">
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
                          className="border rounded px-3 py-1 text-sm"
                          autoFocus
                        />
                      ) : (
                        <span
                          className={`block text-base ${
                            task.is_completed ? 'line-through text-gray-400' : 'text-text-primary'
                          }`}
                        >
                          {task.title}
                        </span>
                      )}

                      {task.created_at && (
                        <div className="flex items-center space-x-2 text-xs text-gray-400">
                          <span>Created: {new Date(task.created_at).toLocaleDateString()}</span>
                          <span>at {formatDate(task.created_at)}</span>
                        </div>
                      )}
                    </div>
                  </div>

                  <div className="flex items-center gap-3">
                    {editingTask === task.id ? (
                      <>
                        <button onClick={saveEdit} className="text-green-600 text-sm font-medium">
                          Save
                        </button>
                        <button onClick={cancelEdit} className="text-gray-500 text-sm font-medium">
                          Cancel
                        </button>
                      </>
                    ) : (
                      <>
                        <button
                          onClick={() => startEditing(task)}
                          className="text-blue-600 hover:text-blue-800"
                        >
                          ✏️
                        </button>
                        <button
                          onClick={() => deleteTask(task.id)}
                          className="text-red-600 hover:text-red-800"
                        >
                          🗑
                        </button>
                      </>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}