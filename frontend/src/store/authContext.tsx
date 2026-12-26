import React, { createContext, useContext, useEffect, useState } from 'react';
import { api } from '../services/api';
import { User } from '../types';

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (payload: {
    email: string;
    full_name: string;
    password: string;
    role: string;
    preferred_language: string;
  }) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const refreshUser = async () => {
    const token = localStorage.getItem('agroshield_access_token');
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const { data } = await api.get('/auth/me');
      setUser(data);
    } catch {
      localStorage.removeItem('agroshield_access_token');
      localStorage.removeItem('agroshield_refresh_token');
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    refreshUser();
  }, []);

  const login = async (email: string, password: string) => {
    const { data } = await api.post('/auth/login', { email: email.trim().toLowerCase(), password });
    localStorage.setItem('agroshield_access_token', data.access_token);
    localStorage.setItem('agroshield_refresh_token', data.refresh_token);
    setUser(data.user);
  };

  const register = async (payload: {
    email: string;
    full_name: string;
    password: string;
    role: string;
    preferred_language: string;
  }) => {
    const { data } = await api.post('/auth/register', {
      ...payload,
      email: payload.email.trim().toLowerCase(),
      full_name: payload.full_name.trim(),
    });
    localStorage.setItem('agroshield_access_token', data.access_token);
    localStorage.setItem('agroshield_refresh_token', data.refresh_token);
    setUser(data.user);
  };

  const logout = async () => {
    try {
      await api.post('/auth/logout');
    } catch {
      // ignore network errors on logout
    }
    localStorage.removeItem('agroshield_access_token');
    localStorage.removeItem('agroshield_refresh_token');
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
};
