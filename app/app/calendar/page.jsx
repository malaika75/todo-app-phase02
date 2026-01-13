'use client';

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import apiService from '../../services/api';

export default function CalendarPage() {
  const [user, setUser] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [currentDate, setCurrentDate] = useState(new Date());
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

  // 🗑️ DELETE TASK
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

  // Format date helper
  const formatDate = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
  };

  // Get tasks for a specific date
  const getTasksForDate = (date) => {
    return tasks.filter(task => {
      if (!task.created_at) return false;
      const taskDate = new Date(task.created_at).toDateString();
      return taskDate === date.toDateString();
    });
  };

  // Navigation functions for calendar
  const goToPreviousMonth = () => {
    setCurrentDate(prev => new Date(prev.getFullYear(), prev.getMonth() - 1, 1));
  };

  const goToNextMonth = () => {
    setCurrentDate(prev => new Date(prev.getFullYear(), prev.getMonth() + 1, 1));
  };

  const goToToday = () => {
    setCurrentDate(new Date());
  };

  // Generate calendar days
  const generateCalendarDays = () => {
    const year = currentDate.getFullYear();
    const month = currentDate.getMonth();

    // First day of the month
    const firstDay = new Date(year, month, 1);
    // Last day of the month
    const lastDay = new Date(year, month + 1, 0);
    // Start from the first Sunday of the month
    const startDate = new Date(firstDay);
    startDate.setDate(startDate.getDate() - firstDay.getDay());

    // End on the last Saturday after the month
    const endDate = new Date(lastDay);
    endDate.setDate(endDate.getDate() + (6 - lastDay.getDay()));

    const days = [];
    const currentDay = new Date(startDate);

    while (currentDay <= endDate) {
      days.push(new Date(currentDay));
      currentDay.setDate(currentDay.getDate() + 1);
    }

    return days;
  };

  // Check if a date is today
  const isToday = (date) => {
    const today = new Date();
    return date.toDateString() === today.toDateString();
  };

  // Check if a date is in the current month
  const isCurrentMonth = (date) => {
    return date.getMonth() === currentDate.getMonth() &&
           date.getFullYear() === currentDate.getFullYear();
  };

  const calendarDays = generateCalendarDays();
  const monthNames = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
  ];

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
            <a href="/all-tasks" className="flex items-center px-4 py-3 rounded-lg text-text-secondary hover:bg-gray-50 hover:text-text-primary transition-colors duration-200">
              <svg className="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
              </svg>
              All Tasks
            </a>
            <a href="/calendar" className="flex items-center px-4 py-3 rounded-lg bg-blue-50 text-blue-600 font-medium">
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
            <h1 className="text-3xl font-bold text-text-primary">Task Calendar</h1>
            <p className="text-text-secondary">View your tasks by date</p>
          </div>

          {error && (
            <div className="mb-6 p-3 bg-red-50 border border-red-200 rounded-input text-red-700 text-sm">
              {error}
            </div>
          )}

          {/* Calendar Header */}
          <div className="bg-white rounded-xl shadow-md p-6 mb-6">
            <div className="flex justify-between items-center mb-6">
              <h2 className="text-2xl font-bold text-text-primary">
                {monthNames[currentDate.getMonth()]} {currentDate.getFullYear()}
              </h2>
              <div className="flex space-x-2">
                <button
                  onClick={goToPreviousMonth}
                  className="px-4 py-2 bg-gray-100 hover:bg-gray-200 rounded-lg text-text-secondary"
                >
                  &lt; Prev
                </button>
                <button
                  onClick={goToToday}
                  className="px-4 py-2 bg-blue-500 text-white hover:bg-blue-600 rounded-lg"
                >
                  Today
                </button>
                <button
                  onClick={goToNextMonth}
                  className="px-4 py-2 bg-gray-100 hover:bg-gray-200 rounded-lg text-text-secondary"
                >
                  Next &gt;
                </button>
              </div>
            </div>

            {/* Calendar Grid */}
            <div className="grid grid-cols-7 gap-1">
              {/* Day headers */}
              {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(day => (
                <div key={day} className="p-3 text-center font-medium text-text-secondary bg-gray-50">
                  {day}
                </div>
              ))}

              {/* Calendar days */}
              {calendarDays.map((day, index) => {
                const dayTasks = getTasksForDate(day);
                const isCurrent = isCurrentMonth(day);
                const isDayToday = isToday(day);

                return (
                  <div
                    key={index}
                    className={`
                      min-h-32 p-2 border rounded-lg
                      ${isCurrent ? 'bg-white' : 'bg-gray-50 text-text-tertiary'}
                      ${isDayToday ? 'border-blue-500 border-2' : 'border-border'}
                    `}
                  >
                    <div className={`
                      text-right p-1 rounded-full w-8 h-8 flex items-center justify-center
                      ${isDayToday ? 'bg-blue-500 text-white' : 'text-text-primary'}
                    `}>
                      {day.getDate()}
                    </div>

                    <div className="mt-1 space-y-1 max-h-24 overflow-y-auto">
                      {dayTasks.slice(0, 3).map(task => (
                        <div
                          key={task.id}
                          className={`
                            text-xs p-1 rounded truncate
                            ${task.is_completed ? 'bg-green-100 text-green-800 line-through' : 'bg-blue-100 text-blue-800'}
                          `}
                          title={`${task.title} - ${formatDate(task.created_at)}`}
                        >
                          <div className="flex items-center">
                            <input
                              type="checkbox"
                              checked={task.is_completed}
                              onChange={() => toggleTaskCompletion(task)}
                              className="w-3 h-3 mr-1"
                            />
                            <span className="truncate">{task.title}</span>
                          </div>
                          <div className="text-[10px] ml-4">{formatDate(task.created_at)}</div>
                        </div>
                      ))}
                      {dayTasks.length > 3 && (
                        <div className="text-xs text-text-tertiary">
                          +{dayTasks.length - 3} more
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Task List by Date */}
          <div className="bg-white rounded-xl shadow-md p-6">
            <h3 className="text-xl font-bold text-text-primary mb-4">Tasks by Date</h3>

            {tasks.length === 0 ? (
              <div className="text-center py-8 text-text-secondary">
                No tasks found. Add some tasks to see them in the calendar!
              </div>
            ) : (
              <div className="space-y-6">
                {Array.from(
                  new Set(tasks.map(task => new Date(task.created_at).toDateString()))
                ).map(dateStr => {
                  const date = new Date(dateStr);
                  const dayTasks = getTasksForDate(date);

                  return (
                    <div key={dateStr} className="border-b pb-4 last:border-b-0">
                      <h4 className="text-lg font-semibold text-text-primary mb-3">
                        {date.toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
                      </h4>

                      <div className="space-y-2">
                        {dayTasks.map(task => (
                          <div
                            key={task.id}
                            className={`
                              flex justify-between items-center p-3 rounded-lg
                              ${task.is_completed ? 'bg-green-50' : 'bg-blue-50'}
                            `}
                          >
                            <div className="flex items-center space-x-3">
                              <input
                                type="checkbox"
                                checked={task.is_completed}
                                onChange={() => toggleTaskCompletion(task)}
                                className="h-4 w-4"
                              />
                              <span className={task.is_completed ? 'line-through text-text-tertiary' : 'text-text-primary'}>
                                {task.title}
                              </span>
                            </div>

                            <div className="flex items-center space-x-3">
                              <span className="text-sm text-text-tertiary">
                                {formatDate(task.created_at)}
                              </span>
                              <button
                                onClick={() => deleteTask(task.id)}
                                className="text-red-500 hover:text-red-700"
                              >
                                🗑
                              </button>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}