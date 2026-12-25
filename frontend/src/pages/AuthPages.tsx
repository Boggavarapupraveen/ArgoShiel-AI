import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ShieldCheck } from 'lucide-react';
import { useAuth } from '../store/authContext';
import { useToast } from '../components/ToastProvider';
import { api } from '../services/api';

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await login(email, password);
      showToast('Welcome back to AgroShield AI!');
      navigate('/dashboard');
    } catch (err: unknown) {
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const status = (err as any)?.response?.status;
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const detail = (err as any)?.response?.data?.detail;
      if (status === 405 || status === 404) {
        showToast(
          'Backend API is not connected on this URL yet. Deploy backend/Dockerfile on Render and set VITE_API_BASE_URL in Vercel.',
          'error'
        );
      } else if (typeof detail === 'string') {
        showToast(detail, 'error');
      } else {
        showToast('Invalid email or password', 'error');
      }
    } finally {
      setLoading(false);
    }
  };

  const fillDemo = (demoEmail: string, demoPass: string) => {
    setEmail(demoEmail);
    setPassword(demoPass);
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#F8FAF7] px-4 dark:bg-slate-950">
      <div className="w-full max-w-md rounded-2xl border border-emerald-100 bg-white p-8 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <Link to="/" className="flex items-center gap-2 text-[#166534]">
          <ShieldCheck className="h-6 w-6" />
          <span className="text-lg font-bold">AgroShield AI</span>
        </Link>
        <h1 className="mt-4 text-2xl font-bold">Sign in to your account</h1>
        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label className="text-xs font-semibold uppercase text-slate-500">Email</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm outline-none focus:border-[#166534] dark:border-slate-700 dark:bg-slate-800"
            />
          </div>
          <div>
            <label className="text-xs font-semibold uppercase text-slate-500">Password</label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm outline-none focus:border-[#166534] dark:border-slate-700 dark:bg-slate-800"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-[#166534] py-2.5 text-sm font-semibold text-white hover:bg-emerald-800 disabled:opacity-50"
          >
            {loading ? 'Signing in...' : 'Login'}
          </button>
        </form>

        <div className="mt-4 flex justify-between text-xs text-slate-500">
          <Link to="/forgot-password" className="hover:text-[#166534]">Forgot password?</Link>
          <Link to="/register" className="font-semibold text-[#166534]">Create account</Link>
        </div>

        <div className="mt-6 border-t border-slate-100 pt-4 dark:border-slate-800">
          <p className="text-[11px] font-semibold uppercase text-slate-400">Demonstration Accounts (Seed Data)</p>
          <div className="mt-2 grid grid-cols-2 gap-2 text-xs">
            <button type="button" onClick={() => fillDemo('farmer@agroshield.ai', 'Farmer@2026!')} className="rounded-lg border px-2 py-1.5 hover:bg-emerald-50 dark:border-slate-700">Farmer</button>
            <button type="button" onClick={() => fillDemo('expert@agroshield.ai', 'Expert@2026!')} className="rounded-lg border px-2 py-1.5 hover:bg-emerald-50 dark:border-slate-700">Expert</button>
            <button type="button" onClick={() => fillDemo('researcher@agroshield.ai', 'Research@2026!')} className="rounded-lg border px-2 py-1.5 hover:bg-emerald-50 dark:border-slate-700">Researcher</button>
            <button type="button" onClick={() => fillDemo('admin@agroshield.ai', 'Admin@2026!')} className="rounded-lg border px-2 py-1.5 hover:bg-emerald-50 dark:border-slate-700">Admin</button>
          </div>
        </div>
      </div>
    </div>
  );
};

export const RegisterPage: React.FC = () => {
  const { register } = useAuth();
  const { showToast } = useToast();
  const navigate = useNavigate();
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    role: 'farmer',
    preferred_language: 'en',
  });
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await register(form);
      showToast('Account created successfully!');
      navigate('/dashboard');
    } catch (err: unknown) {
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const status = (err as any)?.response?.status;
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const detail = (err as any)?.response?.data?.detail;
      if (status === 405 || status === 404) {
        showToast(
          'Backend API is not connected on this URL yet. Deploy backend/Dockerfile on Render and set VITE_API_BASE_URL in Vercel.',
          'error'
        );
      } else if (typeof detail === 'string') {
        showToast(detail, 'error');
      } else {
        showToast('Registration failed. Check email or password (min 8 chars).', 'error');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#F8FAF7] px-4 dark:bg-slate-950">
      <div className="w-full max-w-md rounded-2xl border border-emerald-100 bg-white p-8 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <Link to="/" className="flex items-center gap-2 text-[#166534]">
          <ShieldCheck className="h-6 w-6" />
          <span className="text-lg font-bold">AgroShield AI</span>
        </Link>
        <h1 className="mt-4 text-2xl font-bold">Create your account</h1>
        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <input
            placeholder="Full Name"
            required
            value={form.full_name}
            onChange={(e) => setForm({ ...form, full_name: e.target.value })}
            className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm dark:border-slate-700 dark:bg-slate-800"
          />
          <input
            type="email"
            placeholder="Email Address"
            required
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
            className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm dark:border-slate-700 dark:bg-slate-800"
          />
          <input
            type="password"
            placeholder="Password (min 8 characters)"
            required
            minLength={8}
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm dark:border-slate-700 dark:bg-slate-800"
          />
          <div className="grid grid-cols-2 gap-3">
            <select
              value={form.role}
              onChange={(e) => setForm({ ...form, role: e.target.value })}
              className="rounded-xl border border-slate-200 px-3 py-2.5 text-sm dark:border-slate-700 dark:bg-slate-800"
            >
              <option value="farmer">Farmer</option>
              <option value="expert">Agricultural Expert</option>
              <option value="researcher">Researcher</option>
              <option value="admin">Administrator</option>
            </select>
            <select
              value={form.preferred_language}
              onChange={(e) => setForm({ ...form, preferred_language: e.target.value })}
              className="rounded-xl border border-slate-200 px-3 py-2.5 text-sm dark:border-slate-700 dark:bg-slate-800"
            >
              <option value="en">English</option>
              <option value="te">Telugu (తెలుగు)</option>
              <option value="hi">Hindi (हिन्दी)</option>
            </select>
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-[#166534] py-2.5 text-sm font-semibold text-white hover:bg-emerald-800"
          >
            {loading ? 'Creating...' : 'Get Started'}
          </button>
        </form>
        <p className="mt-4 text-center text-xs text-slate-500">
          Already registered? <Link to="/login" className="font-semibold text-[#166534]">Login</Link>
        </p>
      </div>
    </div>
  );
};

export const ForgotPasswordPage: React.FC = () => {
  const { showToast } = useToast();
  const [email, setEmail] = useState('');
  const [token, setToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [step, setStep] = useState<'request' | 'reset'>('request');

  const requestReset = async (e: React.FormEvent) => {
    e.preventDefault();
    const { data } = await api.post('/auth/forgot-password', { email });
    if (data.demo_reset_token) setToken(data.demo_reset_token);
    showToast(data.message);
    setStep('reset');
  };

  const submitReset = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.post('/auth/reset-password', { token, new_password: newPassword });
    showToast('Password reset successful! You can now log in.');
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#F8FAF7] px-4 dark:bg-slate-950">
      <div className="w-full max-w-md rounded-2xl border border-emerald-100 bg-white p-8 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h1 className="text-xl font-bold">Reset Password</h1>
        {step === 'request' ? (
          <form onSubmit={requestReset} className="mt-4 space-y-4">
            <input
              type="email"
              required
              placeholder="Enter your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-xl border px-3.5 py-2.5 text-sm dark:border-slate-700 dark:bg-slate-800"
            />
            <button className="w-full rounded-xl bg-[#166534] py-2.5 text-sm font-semibold text-white">
              Generate Reset Token
            </button>
          </form>
        ) : (
          <form onSubmit={submitReset} className="mt-4 space-y-4">
            <input
              required
              placeholder="Reset Token"
              value={token}
              onChange={(e) => setToken(e.target.value)}
              className="w-full rounded-xl border px-3.5 py-2.5 text-sm dark:border-slate-700 dark:bg-slate-800"
            />
            <input
              type="password"
              required
              minLength={8}
              placeholder="New Password"
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              className="w-full rounded-xl border px-3.5 py-2.5 text-sm dark:border-slate-700 dark:bg-slate-800"
            />
            <button className="w-full rounded-xl bg-[#166534] py-2.5 text-sm font-semibold text-white">
              Update Password
            </button>
          </form>
        )}
        <Link to="/login" className="mt-4 block text-center text-xs text-[#166534]">Back to Login</Link>
      </div>
    </div>
  );
};
