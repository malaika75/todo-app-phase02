// API service for handling all API calls to the backend
class ApiService {
  constructor() {
    this.baseURL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
  }

  // Get the authentication token
  getToken() {
  // Optionally fallback to sessionStorage if localStorage empty
  return localStorage.getItem('token') || sessionStorage.getItem('token');
}

async login(email, password) {
  const response = await this.request('/api/auth/login', {
    method: 'POST',
    body: { email, password },
  });

  if (response && response.access_token) {
    localStorage.setItem('token', response.access_token);
    sessionStorage.setItem('token', response.access_token); // backup
  }

  return response;
}

async request(endpoint, options = {}) {
  const url = `${this.baseURL}${endpoint}`;
  const headers = this.getHeaders();

  const config = {
    headers,
    ...options,
  };

  if (options.body && typeof options.body !== 'string') {
    config.body = JSON.stringify(options.body);
  }

  try {
    const response = await fetch(url, config);
    if (response.status === 401) {
      // optional: better UX, instead of immediate redirect
      console.warn('Unauthorized. Please login again.');
      localStorage.removeItem('token');
      sessionStorage.removeItem('token');
      window.location.href = '/login';
      return null;
    }

    const contentType = response.headers.get('content-type');
    const data = contentType && contentType.includes('application/json')
      ? await response.json()
      : await response.text();

    if (!response.ok) throw new Error(data.message || `HTTP error! status: ${response.status}`);
    return data;
  } catch (error) {
    console.error('API request failed:', error);
    if (error.name === 'TypeError' && error.message.includes('fetch')) {
      throw new Error('Network error: Unable to connect to ' + this.baseURL);
    }
    throw error;
  }
}

// Authentication methods
  async register(name, email, password) {
    const response = await this.request('/api/auth/register', {
      method: 'POST',
      body: { name, email, password },
    });
    return response;
  }

  async login(email, password) {
    const response = await this.request('/api/auth/login', {
      method: 'POST',
      body: { email, password },
    });

    if (response && response.access_token) {
      localStorage.setItem('token', response.access_token);
    }

    return response;
  }

  async logout() {
    localStorage.removeItem('token');
    return { message: 'Successfully logged out' };
  }

  // Task methods
  async getTasks(userId) {
    return await this.request(`/api/${userId}/tasks`);
  }

  async createTask(userId, taskData) {
    return await this.request(`/api/${userId}/tasks`, {
      method: 'POST',
      body: taskData,
    });
  }

  async updateTask(userId, taskId, taskData) {
    return await this.request(`/api/${userId}/tasks/${taskId}`, {
      method: 'PUT',
      body: taskData,
    });
  }

  async deleteTask(userId, taskId) {
    return await this.request(`/api/${userId}/tasks/${taskId}`, {
      method: 'DELETE',
    });
  }
}

// Create a singleton instance
const apiService = new ApiService();
export default apiService;