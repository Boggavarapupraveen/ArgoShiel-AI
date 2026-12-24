import React, { useState } from 'react';
import { Link, Outlet, useLocation, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  ScanSearch,
  Camera,
  History,
  BookOpen,
  Sprout,
  FlaskConical,
  Bot,
  UserCheck,
  Cpu,
  BarChart3,
  Activity,
  FileText,
  Settings,
  LogOut,
  ShieldCheck,
  Menu,
  X,
  Sun,
  Moon,
} from 'lucide-react';
import { useAuth } from '../store/authContext';
import { FloatingAgroBot } from '../components/FloatingAgroBot';

const NAV_ITEMS = [
  { label: 'Overview', path: '/dashboard', icon: LayoutDashboard },
  { label: 'Detect Pest', path: '/dashboard/detect', icon: ScanSearch },
  { label: 'Live Camera', path: '/dashboard/live-camera', icon: Camera },
  { label: 'Detection History', path: '/dashboard/history', icon: History },
  { label: 'Pest Library', path: '/dashboard/library', icon: BookOpen },
  { label: 'Crop Management', path: '/dashboard/crops', icon: Sprout },
  { label: 'Treatment Recommendations', path: '/dashboard/treatments', icon: FlaskConical },
  { label: 'AI Agriculture Assistant', path: '/dashboard/assistant', icon: Bot },
  { label: 'Expert Consultation', path: '/dashboard/expert', icon: UserCheck },
  { label: 'Edge Devices', path: '/dashboard/devices', icon: Cpu },
  { label: 'Analytics', path: '/dashboard/analytics', icon: BarChart3 },
  { label: 'Model Performance', path: '/dashboard/model-performance', icon: Activity },
  { label: 'Reports', path: '/dashboard/reports', icon: FileText },
  { label: 'Settings', path: '/dashboard/settings', icon: Settings },
];

export const DashboardLayout: React.FC = () => {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [dark, setDark] = useState(() => document.documentElement.classList.contains('dark'));

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const toggleDark = () => {
    document.documentElement.classList.toggle('dark');
    setDark(!dark);
  };

  return (
    <div className="flex min-h-screen bg-[#F8FAF7] text-[#14281D] dark:bg-slate-950 dark:text-slate-100">
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-emerald-100 bg-white transition-transform lg:static lg:translate-x-0 dark:border-slate-800 dark:bg-slate-900 ${
          mobileOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex items-center justify-between border-b border-emerald-100 px-5 py-4 dark:border-slate-800">
          <Link to="/" className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#166534] text-white">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div>
              <p className="text-sm font-bold">AgroShield AI</p>
              <p className="text-[11px] uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
                {user?.role || 'user'}
              </p>
            </div>
          </Link>
          <button className="lg:hidden" onClick={() => setMobileOpen(false)}>
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const active = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                onClick={() => setMobileOpen(false)}
                className={`flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
                  active
                    ? 'bg-[#166534] text-white shadow-sm'
                    : 'text-slate-700 hover:bg-emerald-50 hover:text-[#166534] dark:text-slate-300 dark:hover:bg-slate-800'
                }`}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </Link>
            );
          })}
        </nav>

        <div className="border-t border-emerald-100 p-3 dark:border-slate-800">
          <button
            onClick={handleLogout}
            className="flex w-full items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium text-red-600 hover:bg-red-50 dark:hover:bg-red-950/30"
          >
            <LogOut className="h-4 w-4" />
            <span>Logout</span>
          </button>
        </div>
      </aside>

      <div className="flex flex-1 flex-col min-w-0">
        <header className="sticky top-0 z-30 flex items-center justify-between border-b border-emerald-100 bg-white/90 px-4 py-3 backdrop-blur lg:px-8 dark:border-slate-800 dark:bg-slate-900/90">
          <div className="flex items-center gap-3">
            <button className="lg:hidden" onClick={() => setMobileOpen(true)} aria-label="Open sidebar">
              <Menu className="h-6 w-6" />
            </button>
            <h1 className="text-base font-bold sm:text-lg">
              {NAV_ITEMS.find((n) => n.path === location.pathname)?.label || 'Dashboard'}
            </h1>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={toggleDark}
              className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
              aria-label="Toggle theme"
            >
              {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
            <div className="hidden text-right sm:block">
              <p className="text-xs font-semibold">{user?.full_name}</p>
              <p className="text-[11px] text-slate-500">{user?.email}</p>
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8">
          <Outlet />
        </main>
      </div>

      <FloatingAgroBot />
    </div>
  );
};
