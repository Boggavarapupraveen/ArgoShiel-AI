import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import {
  ShieldCheck,
  Mail,
  Lock,
  Eye,
  EyeOff,
  User as UserIcon,
  ScanSearch,
  CheckCircle2,
  Languages,
  ArrowLeft,
  Sprout,
  Stethoscope,
  FlaskConical,
  Shield,
} from 'lucide-react';
import { useAuth } from '../store/authContext';
import { useToast } from '../components/ToastProvider';
import { api } from '../services/api';
import { LangCode, SUPPORTED_LANGUAGES, useLanguage } from '../store/languageContext';

const AuthShell: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { lang, setLang } = useLanguage();

  return (
    <div className="min-h-screen bg-[#F8FAF7] dark:bg-slate-950 lg:grid lg:grid-cols-12">
      {/* Left Brand Showcase Panel */}
      <div className="relative hidden flex-col justify-between overflow-hidden bg-gradient-to-br from-[#166534] via-[#14532D] to-[#14281D] p-10 text-white lg:col-span-5 lg:flex xl:p-14">
        <div className="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-[#22C55E]/15 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-24 -left-24 h-72 w-72 rounded-full bg-emerald-400/10 blur-3xl" />

        <div className="relative z-10">
          <Link to="/" className="inline-flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-white/15 backdrop-blur ring-1 ring-white/25">
              <ShieldCheck className="h-6 w-6 text-[#22C55E]" />
            </div>
            <div>
              <p className="text-xl font-extrabold tracking-tight">
                AgroShield <span className="text-[#22C55E]">AI</span>
              </p>
              <p className="text-[11px] font-medium uppercase tracking-widest text-emerald-200">
                Crop Protection Platform
              </p>
            </div>
          </Link>

          <h2 className="mt-12 text-3xl font-extrabold leading-tight xl:text-4xl">
            Detect Smart.
            <br />
            Protect Crops.
            <br />
            <span className="text-[#22C55E]">Grow Better.</span>
          </h2>
          <p className="mt-4 max-w-md text-sm leading-relaxed text-emerald-100/90">
            Unknown-aware crop pest detection powered by lightweight YOLO, OpenCV quality checks,
            verified IPM advisories, and expert escalation for Indian agriculture.
          </p>

          <div className="mt-10 space-y-4">
            {[
              { icon: ScanSearch, title: 'Unknown-Aware Detection', desc: 'Flags unseen & beneficial insects instead of forcing false pesticide sprays.' },
              { icon: CheckCircle2, title: 'Verified IPM Solutions', desc: 'Full pest details, biological controls, pros/cons & table-based PDF reports.' },
              { icon: Languages, title: 'Multilingual Experience', desc: 'English, Telugu, Hindi & extensible regional language support.' },
            ].map((item) => {
              const Icon = item.icon;
              return (
                <div key={item.title} className="flex items-start gap-3.5 rounded-2xl bg-white/10 p-4 backdrop-blur-sm ring-1 ring-white/15">
                  <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-[#22C55E]/20 text-[#22C55E]">
                    <Icon className="h-4 w-4" />
                  </div>
                  <div>
                    <p className="text-sm font-bold">{item.title}</p>
                    <p className="mt-0.5 text-xs text-emerald-100/80">{item.desc}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="relative z-10 mt-10 flex items-center justify-between border-t border-white/15 pt-5 text-xs text-emerald-200/80">
          <span>Supports 50+ Indian Crop Fields</span>
          <span>ICAR • NIPHM • CIB&amp;RC</span>
        </div>
      </div>

      {/* Right Auth Form Panel */}
      <div className="flex min-h-screen flex-col lg:col-span-7">
        <div className="flex items-center justify-between px-6 py-4 sm:px-10">
          <Link
            to="/"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-[#166534] dark:text-slate-400"
          >
            <ArrowLeft className="h-4 w-4" /> Back to Home
          </Link>
          <select
            value={lang}
            onChange={(e) => setLang(e.target.value as LangCode)}
            aria-label="Select Language"
            className="rounded-lg border border-emerald-200 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700 outline-none dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
          >
            {SUPPORTED_LANGUAGES.map((l) => (
              <option key={l.code} value={l.code}>
                {l.label}
              </option>
            ))}
          </select>
        </div>

        <div className="flex flex-1 items-center justify-center px-4 pb-10 sm:px-8">
          <div className="w-full max-w-md rounded-3xl border border-emerald-100 bg-white p-7 shadow-xl shadow-emerald-950/5 sm:p-9 dark:border-slate-800 dark:bg-slate-900">
            {children}
          </div>
        </div>
      </div>
    </div>
  );
};

export const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const { showToast } = useToast();
  const { t } = useLanguage();
  const navigate = useNavigate();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPwd, setShowPwd] = useState(false);
  const [loading, setLoading] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setFormError(null);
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
      let msg = 'Invalid email or password. Please check your credentials and try again.';
      if (status === 405 || status === 404) {
        msg = 'Backend API is not connected on this URL yet. Deploy backend/Dockerfile on Render and set VITE_API_BASE_URL in Vercel.';
      } else if (typeof detail === 'string') {
        msg = detail;
      }
      setFormError(msg);
      showToast(msg, 'error');
    } finally {
      setLoading(false);
    }
  };

  const demoAccounts = [
    { label: 'Farmer', email: 'farmer@agroshield.ai', pass: 'Farmer@2026!', icon: Sprout },
    { label: 'Expert', email: 'expert@agroshield.ai', pass: 'Expert@2026!', icon: Stethoscope },
    { label: 'Researcher', email: 'researcher@agroshield.ai', pass: 'Research@2026!', icon: FlaskConical },
    { label: 'Admin', email: 'admin@agroshield.ai', pass: 'Admin@2026!', icon: Shield },
  ];

  return (
    <AuthShell>
      <div className="mb-6 flex items-center gap-2.5 lg:hidden">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#166534] text-white">
          <ShieldCheck className="h-5 w-5" />
        </div>
        <span className="text-lg font-extrabold text-[#166534]">AgroShield AI</span>
      </div>

      {/* Mode Switch Tabs */}
      <div className="mb-6 grid grid-cols-2 rounded-xl bg-slate-100 p-1 text-xs font-semibold dark:bg-slate-800">
        <span className="rounded-lg bg-white py-2 text-center text-[#166534] shadow-sm dark:bg-slate-900 dark:text-emerald-400">
          {t('auth.login_btn')}
        </span>
        <Link to="/register" className="rounded-lg py-2 text-center text-slate-500 hover:text-slate-800 dark:hover:text-slate-200">
          {t('auth.create_btn')}
        </Link>
      </div>

      <h1 className="text-2xl font-extrabold tracking-tight">{t('auth.login_title')}</h1>
      <p className="mt-1 text-xs text-slate-500">Access pest detection, reports, and AgroBot assistant.</p>

      {formError && (
        <div className="mt-4 rounded-xl border border-red-200 bg-red-50 px-3.5 py-2.5 text-xs font-medium text-red-700 dark:border-red-900 dark:bg-red-950/40 dark:text-red-300">
          {formError}
        </div>
      )}

      <form onSubmit={handleSubmit} className="mt-5 space-y-4">
        <div>
          <label className="text-xs font-semibold text-slate-600 dark:text-slate-300">{t('auth.email')}</label>
          <div className="relative mt-1.5">
            <Mail className="pointer-events-none absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
            <input
              type="email"
              required
              autoComplete="email"
              placeholder="name@example.com"
              value={email}
              onChange={(e) => {
                setEmail(e.target.value);
                if (formError) setFormError(null);
              }}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 py-2.5 pl-10 pr-3.5 text-sm outline-none transition focus:border-[#166534] focus:bg-white focus:ring-2 focus:ring-[#166534]/15 dark:border-slate-700 dark:bg-slate-800"
            />
          </div>
        </div>

        <div>
          <div className="flex items-center justify-between">
            <label className="text-xs font-semibold text-slate-600 dark:text-slate-300">{t('auth.password')}</label>
            <Link to="/forgot-password" className="text-xs font-semibold text-[#166534] hover:underline dark:text-emerald-400">
              {t('auth.forgot')}
            </Link>
          </div>
          <div className="relative mt-1.5">
            <Lock className="pointer-events-none absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
            <input
              type={showPwd ? 'text' : 'password'}
              required
              autoComplete="current-password"
              placeholder="Enter your password"
              value={password}
              onChange={(e) => {
                setPassword(e.target.value);
                if (formError) setFormError(null);
              }}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 py-2.5 pl-10 pr-10 text-sm outline-none transition focus:border-[#166534] focus:bg-white focus:ring-2 focus:ring-[#166534]/15 dark:border-slate-700 dark:bg-slate-800"
            />
            <button
              type="button"
              onClick={() => setShowPwd(!showPwd)}
              aria-label={showPwd ? 'Hide password' : 'Show password'}
              className="absolute right-3 top-2.5 text-slate-400 hover:text-slate-600"
            >
              {showPwd ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
            </button>
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="mt-2 w-full rounded-xl bg-[#166534] py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-emerald-800 disabled:opacity-60"
        >
          {loading ? 'Signing in...' : t('auth.login_btn')}
        </button>
      </form>

      <div className="mt-6 border-t border-slate-100 pt-5 dark:border-slate-800">
        <p className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Quick Demo Sign-In</p>
        <div className="mt-2.5 grid grid-cols-2 gap-2 text-xs">
          {demoAccounts.map((acc) => {
            const Icon = acc.icon;
            return (
              <button
                key={acc.label}
                type="button"
                onClick={() => {
                  setEmail(acc.email);
                  setPassword(acc.pass);
                }}
                className="flex items-center justify-center gap-1.5 rounded-xl border border-slate-200 bg-slate-50/70 px-3 py-2 font-semibold text-slate-700 transition hover:border-[#166534] hover:bg-emerald-50 hover:text-[#166534] dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
              >
                <Icon className="h-3.5 w-3.5" /> {acc.label}
              </button>
            );
          })}
        </div>
      </div>
    </AuthShell>
  );
};

export const RegisterPage: React.FC = () => {
  const { register } = useAuth();
  const { showToast } = useToast();
  const { t } = useLanguage();
  const navigate = useNavigate();

  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    role: 'farmer',
    preferred_language: 'en',
  });
  const [showPwd, setShowPwd] = useState(false);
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
    <AuthShell>
      <div className="mb-6 flex items-center gap-2.5 lg:hidden">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#166534] text-white">
          <ShieldCheck className="h-5 w-5" />
        </div>
        <span className="text-lg font-extrabold text-[#166534]">AgroShield AI</span>
      </div>

      {/* Mode Switch Tabs */}
      <div className="mb-6 grid grid-cols-2 rounded-xl bg-slate-100 p-1 text-xs font-semibold dark:bg-slate-800">
        <Link to="/login" className="rounded-lg py-2 text-center text-slate-500 hover:text-slate-800 dark:hover:text-slate-200">
          {t('auth.login_btn')}
        </Link>
        <span className="rounded-lg bg-white py-2 text-center text-[#166534] shadow-sm dark:bg-slate-900 dark:text-emerald-400">
          {t('auth.create_btn')}
        </span>
      </div>

      <h1 className="text-2xl font-extrabold tracking-tight">{t('auth.register_title')}</h1>
      <p className="mt-1 text-xs text-slate-500">Join AgroShield AI to scan crops and track field history.</p>

      <form onSubmit={handleSubmit} className="mt-6 space-y-4">
        <div>
          <label className="text-xs font-semibold text-slate-600 dark:text-slate-300">Full Name</label>
          <div className="relative mt-1.5">
            <UserIcon className="pointer-events-none absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
            <input
              placeholder="Your full name"
              required
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 py-2.5 pl-10 pr-3.5 text-sm outline-none transition focus:border-[#166534] focus:bg-white focus:ring-2 focus:ring-[#166534]/15 dark:border-slate-700 dark:bg-slate-800"
            />
          </div>
        </div>

        <div>
          <label className="text-xs font-semibold text-slate-600 dark:text-slate-300">{t('auth.email')}</label>
          <div className="relative mt-1.5">
            <Mail className="pointer-events-none absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
            <input
              type="email"
              placeholder="name@example.com"
              required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 py-2.5 pl-10 pr-3.5 text-sm outline-none transition focus:border-[#166534] focus:bg-white focus:ring-2 focus:ring-[#166534]/15 dark:border-slate-700 dark:bg-slate-800"
            />
          </div>
        </div>

        <div>
          <label className="text-xs font-semibold text-slate-600 dark:text-slate-300">{t('auth.password')}</label>
          <div className="relative mt-1.5">
            <Lock className="pointer-events-none absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
            <input
              type={showPwd ? 'text' : 'password'}
              placeholder="Minimum 8 characters"
              required
              minLength={8}
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 py-2.5 pl-10 pr-10 text-sm outline-none transition focus:border-[#166534] focus:bg-white focus:ring-2 focus:ring-[#166534]/15 dark:border-slate-700 dark:bg-slate-800"
            />
            <button
              type="button"
              onClick={() => setShowPwd(!showPwd)}
              aria-label={showPwd ? 'Hide password' : 'Show password'}
              className="absolute right-3 top-2.5 text-slate-400 hover:text-slate-600"
            >
              {showPwd ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
            </button>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="text-xs font-semibold text-slate-600 dark:text-slate-300">Role</label>
            <select
              value={form.role}
              onChange={(e) => setForm({ ...form, role: e.target.value })}
              className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2.5 text-sm outline-none focus:border-[#166534] dark:border-slate-700 dark:bg-slate-800"
            >
              <option value="farmer">Farmer</option>
              <option value="expert">Agricultural Expert</option>
              <option value="researcher">Researcher</option>
              <option value="admin">Administrator</option>
            </select>
          </div>
          <div>
            <label className="text-xs font-semibold text-slate-600 dark:text-slate-300">Language</label>
            <select
              value={form.preferred_language}
              onChange={(e) => setForm({ ...form, preferred_language: e.target.value })}
              className="mt-1.5 w-full rounded-xl border border-slate-200 bg-slate-50/50 px-3 py-2.5 text-sm outline-none focus:border-[#166534] dark:border-slate-700 dark:bg-slate-800"
            >
              <option value="en">English</option>
              <option value="te">తెలుగు (Telugu)</option>
              <option value="hi">हिन्दी (Hindi)</option>
            </select>
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="mt-2 w-full rounded-xl bg-[#166534] py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-emerald-800 disabled:opacity-60"
        >
          {loading ? 'Creating...' : t('auth.create_btn')}
        </button>
      </form>
    </AuthShell>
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
    <AuthShell>
      <h1 className="text-2xl font-extrabold tracking-tight">Reset Password</h1>
      <p className="mt-1 text-xs text-slate-500">Recover access to your AgroShield AI account.</p>
      {step === 'request' ? (
        <form onSubmit={requestReset} className="mt-6 space-y-4">
          <div className="relative">
            <Mail className="pointer-events-none absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
            <input
              type="email"
              required
              placeholder="Enter your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/50 py-2.5 pl-10 pr-3.5 text-sm outline-none focus:border-[#166534] dark:border-slate-700 dark:bg-slate-800"
            />
          </div>
          <button className="w-full rounded-xl bg-[#166534] py-2.5 text-sm font-semibold text-white hover:bg-emerald-800">
            Generate Reset Token
          </button>
        </form>
      ) : (
        <form onSubmit={submitReset} className="mt-6 space-y-4">
          <input
            required
            placeholder="Reset Token"
            value={token}
            onChange={(e) => setToken(e.target.value)}
            className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm dark:border-slate-700 dark:bg-slate-800"
          />
          <input
            type="password"
            required
            minLength={8}
            placeholder="New Password (min 8 chars)"
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm dark:border-slate-700 dark:bg-slate-800"
          />
          <button className="w-full rounded-xl bg-[#166534] py-2.5 text-sm font-semibold text-white hover:bg-emerald-800">
            Update Password
          </button>
        </form>
      )}
      <Link to="/login" className="mt-5 block text-center text-xs font-semibold text-[#166534] hover:underline">
        Back to Login
      </Link>
    </AuthShell>
  );
};
