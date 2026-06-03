'use client';

import { useState, useEffect } from 'react';

// Simple auth hook to manage user authentication state
export const useAuth = () => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check for stored token on component mount
    const storedToken = localStorage.getItem('token') || sessionStorage.getItem('token');

    if (storedToken) {
      // In a real implementation, you might want to decode the token or make a whoami API call
      // For now, we'll just assume the token is valid
      setToken(storedToken);

      // Try to get user info if possible
      // You might want to call an API endpoint to get user details
      // For now, we'll just set a placeholder user
      try {
        // Decode JWT token to get user info if it's a JWT
        const tokenParts = storedToken.split('.');
        if (tokenParts.length === 3) {
          try {
            const payload = JSON.parse(atob(tokenParts[1]));
            setUser({
              id: payload.userId || payload.sub || 'unknown',
              email: payload.email || 'unknown@example.com',
              name: payload.name || payload.username || 'User',
            });
          } catch (e) {
            console.warn('Could not decode token payload:', e);
            setUser({ id: 'unknown', email: 'unknown@example.com', name: 'User' });
          }
        } else {
          setUser({ id: 'unknown', email: 'unknown@example.com', name: 'User' });
        }
      } catch (error) {
        console.error('Error getting user from token:', error);
      }
    }

    setLoading(false);
  }, []);

  const login = (userData, authToken) => {
    localStorage.setItem('token', authToken);
    sessionStorage.setItem('token', authToken); // backup
    setToken(authToken);
    setUser(userData);
  };

  const logout = () => {
    localStorage.removeItem('token');
    sessionStorage.removeItem('token');
    setToken(null);
    setUser(null);
  };

  return {
    user,
    token,
    loading,
    login,
    logout,
    isAuthenticated: !!token
  };
};