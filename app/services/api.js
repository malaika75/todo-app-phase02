// API service for the Todo App
const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

class ApiService {
  constructor() {
    this.baseURL = API_BASE_URL;
  }

  // Helper method to handle API requests
  async request(endpoint, options = {}, requireAuth = true) {
    const url = `${this.baseURL}${endpoint}`;
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    };

    // Add authorization header if token exists and auth is required
    if (requireAuth) {
      const token = localStorage.getItem('token');
      if (token) {
        config.headers['Authorization'] = `Bearer ${token}`;
      } else if (!endpoint.includes('/auth/')) {
        // For non-auth endpoints, if no token exists, throw an error
        throw new Error('No authentication token found');
      }
    }

    const response = await fetch(url, config);

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
    }

    return response.json();
  }

  // Authentication methods
  async login(email, password) {
    return this.request('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }, false); // Don't require auth for login
  }

  async register(name, email, password) {
    return this.request('/api/auth/register', {
      method: 'POST',
      body: JSON.stringify({ name, email, password }),
    }, false); // Don't require auth for registration
  }

  async logout() {
    // Clear the token from localStorage
    localStorage.removeItem('token');
    return { success: true };
  }

  // Task methods
async getTasks(userId) {
  return this.request(`/api/${userId}/tasks`, {}, true);
}

async createTask(userId, taskData) {
  return this.request(`/api/${userId}/tasks`, {
    method: 'POST',
    body: JSON.stringify(taskData),
  }, true);
}

async updateTask(userId, taskId, taskData) {
  return this.request(`/api/${userId}/tasks/${taskId}`, {
    method: 'PUT',
    body: JSON.stringify(taskData),
  }, true);
}

async deleteTask(userId, taskId) {
  return this.request(`/api/${userId}/tasks/${taskId}`, {
    method: 'DELETE',
  }, true);
}

}

const apiService = new ApiService();
export default apiService;