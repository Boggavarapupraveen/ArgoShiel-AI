import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { ShieldCheck, Menu, X, Sun, Moon } from 'lucide-react';
import { useAuth } from '../store/authContext';
import { SUPPORTED_LANGUAGES, LangCode, useLanguage } from '../store/languageContext';

export const Navbar: React.FC = () => {
  const { user } = useAuth();
  const { lang, setLang, t } = useLanguage();
  const [open, setOpen] = useState(false);
  const [dark, setDark] = useState(() => document.documentElement.classList.contains('dark'));

  const toggleTheme = () => {
    document.documentElement.classList.toggle('dark');
    setDark(!dark);
  };

  const links = [
    { label: t('nav.home'), href: '/' },
    { label: t('nav.detect'), href: '/dashboard/detect' },
    { label: t('nav.library'), href: '/pest-library' },
    { label: t('nav.how'), href: '/#how-it-works' },
    { label: t('nav.assistant'), href: '/dashboard/assistant' },
    { label: t('nav.about'), href: '/#about' },
  ];

  return (
    <header className="sticky top-0 z-40 border-b border-emerald-100 bg-white/90 backdrop-blur dark:border-slate-800 dark:bg-slate-950/90">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6 lg:px-8">
        <Link to="/" className="flex items-center gap-2.5">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#166534] text-white shadow-sm">
            <ShieldCheck className="h-5 w-5" />
          </div>
          <div>
            <span className="text-lg font-bold tracking-tight text-[#14281D] dark:text-white">
              AgroShield <span className="text-[#22C55E]">AI</span>
            </span>
          </div>
        </Link>

        <nav className="hidden items-center gap-6 md:flex">
          {links.map((l) =>
            l.href.startsWith('/#') ? (
              <a
                key={l.label}
                href={l.href}
                className="text-sm font-medium text-slate-700 hover:text-[#166534] dark:text-slate-300 dark:hover:text-[#22C55E]"
              >
                {l.label}
              </a>
            ) : (
              <Link
                key={l.label}
                to={l.href}
                className="text-sm font-medium text-slate-700 hover:text-[#166534] dark:text-slate-300 dark:hover:text-[#22C55E]"
              >
                {l.label}
              </Link>
            )
          )}
        </nav>

        <div className="hidden items-center gap-3 md:flex">
          <select
            value={lang}
            onChange={(e) => setLang(e.target.value as LangCode)}
            aria-label="Select Language"
            className="rounded-lg border border-emerald-200 bg-white px-2 py-1.5 text-xs font-medium text-slate-700 outline-none dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200"
          >
            {SUPPORTED_LANGUAGES.map((l) => (
              <option key={l.code} value={l.code}>{l.label}</option>
            ))}
          </select>
          <button
            onClick={toggleTheme}
            className="rounded-lg p-2 text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
            aria-label="Toggle theme"
          >
            {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
          </button>
          {user ? (
            <>
              <Link
                to="/login"
                className="rounded-xl px-3.5 py-2 text-sm font-semibold text-[#166534] hover:bg-emerald-50 dark:text-emerald-400 dark:hover:bg-slate-800"
              >
                {t('nav.login')}
              </Link>
              <Link
                to="/dashboard"
                className="rounded-xl bg-[#166534] px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-800"
              >
                {t('nav.dashboard')}
              </Link>
            </>
          ) : (
            <>
              <Link
                to="/login"
                className="rounded-xl px-4 py-2 text-sm font-semibold text-[#166534] hover:bg-emerald-50 dark:text-emerald-400 dark:hover:bg-slate-800"
              >
                {t('nav.login')}
              </Link>
              <Link
                to="/register"
                className="rounded-xl bg-[#166534] px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-emerald-800"
              >
                {t('nav.register')}
              </Link>
            </>
          )}
        </div>

        <button className="md:hidden" onClick={() => setOpen(!open)} aria-label="Menu">
          {open ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </button>
      </div>

      {open && (
        <div className="border-t border-slate-100 bg-white px-4 py-4 md:hidden dark:border-slate-800 dark:bg-slate-950">
          <div className="flex flex-col gap-3">
            {links.map((l) =>
              l.href.startsWith('/#') ? (
                <a key={l.label} href={l.href} onClick={() => setOpen(false)} className="text-sm font-medium">
                  {l.label}
                </a>
              ) : (
                <Link key={l.label} to={l.href} onClick={() => setOpen(false)} className="text-sm font-medium">
                  {l.label}
                </Link>
              )
            )}
            <div className="mt-2 flex gap-2">
              <Link to="/login" className="flex-1 rounded-xl border border-[#166534] py-2 text-center text-sm font-semibold text-[#166534]">
                Login
              </Link>
              <Link to="/register" className="flex-1 rounded-xl bg-[#166534] py-2 text-center text-sm font-semibold text-white">
                Get Started
              </Link>
            </div>
          </div>
        </div>
      )}
    </header>
  );
};
