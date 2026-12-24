import React, { useEffect, useState } from 'react';
import { Sprout, FileText, Download } from 'lucide-react';
import { api } from '../services/api';
import { useAuth } from '../store/authContext';
import { useToast } from '../components/ToastProvider';

export const CropsPage: React.FC = () => {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const [crops, setCrops] = useState<any[]>([]);
  const [query, setQuery] = useState('');
  const [seasonFilter, setSeasonFilter] = useState('');

  useEffect(() => {
    api.get('/crops').then((res) => setCrops(res.data));
  }, []);

  const filtered = crops.filter((c) => {
    const q = query.trim().toLowerCase();
    const matchesQuery =
      !q ||
      c.name.toLowerCase().includes(q) ||
      (c.scientific_name || '').toLowerCase().includes(q) ||
      (c.description || '').toLowerCase().includes(q);
    const matchesSeason = !seasonFilter || (c.season || '').toLowerCase().includes(seasonFilter.toLowerCase());
    return matchesQuery && matchesSeason;
  });

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap gap-3">
        <input
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder={`Search ${crops.length} supported crop fields (e.g., Wheat, Mango, Sugarcane, Rice)...`}
          className="flex-1 min-w-[240px] rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
        />
        <select
          value={seasonFilter}
          onChange={(e) => setSeasonFilter(e.target.value)}
          className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
        >
          <option value="">All Seasons</option>
          <option value="Kharif">Kharif</option>
          <option value="Rabi">Rabi</option>
          <option value="Summer">Summer</option>
          <option value="Perennial">Perennial / Orchard</option>
        </select>
      </div>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {filtered.map((c) => (
          <div key={c.id} className="rounded-2xl border border-emerald-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="flex items-center gap-2 text-[#166534]">
              <Sprout className="h-5 w-5" />
              <h3 className="font-bold">{c.name}</h3>
            </div>
            <p className="text-xs italic text-slate-500 mt-1">{c.scientific_name} • {c.season}</p>
            <p className="mt-2 text-sm text-slate-600 dark:text-slate-400">{c.description}</p>
          </div>
        ))}
      </div>
      {filtered.length === 0 && (
        <div className="rounded-2xl border border-dashed border-slate-300 p-8 text-center text-sm text-slate-500 dark:border-slate-700">
          No matching crop in the catalog yet — you can still type any custom crop field name in Detect Pest.
        </div>
      )}
    </div>
  );
};

export const ReportsPage: React.FC = () => {
  const downloadEval = async () => {
    const res = await api.get('/reports/evaluation', { responseType: 'blob' });
    const url = URL.createObjectURL(res.data);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'agroshield_evaluation_report.csv';
    a.click();
  };

  return (
    <div className="grid gap-4 md:grid-cols-2">
      <div className="rounded-2xl border border-emerald-100 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
        <FileText className="h-6 w-6 text-[#166534]" />
        <h3 className="mt-3 font-bold">Research Evaluation CSV</h3>
        <p className="mt-1 text-sm text-slate-500">Export model comparison metrics (Standard YOLOv8n vs Unknown Rejection methods).</p>
        <button onClick={downloadEval} className="mt-4 inline-flex items-center gap-2 rounded-xl bg-[#166534] px-4 py-2 text-sm font-semibold text-white">
          <Download className="h-4 w-4" /> Download CSV
        </button>
      </div>
      <div className="rounded-2xl border border-emerald-100 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
        <FileText className="h-6 w-6 text-[#166534]" />
        <h3 className="mt-3 font-bold">Detection PDF Reports</h3>
        <p className="mt-1 text-sm text-slate-500">Download per-scan PDF reports with bounding boxes, confidence, and IPM disclaimers from Detection History.</p>
      </div>
    </div>
  );
};

export const SettingsPage: React.FC = () => {
  const { user, refreshUser } = useAuth();
  const { showToast } = useToast();
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [lang, setLang] = useState(user?.preferred_language || 'en');
  const [district, setDistrict] = useState(user?.profile?.district || '');
  const [stateName, setStateName] = useState(user?.profile?.state || '');

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.patch('/auth/profile', {
      full_name: fullName,
      preferred_language: lang,
      district,
      state: stateName,
    });
    await refreshUser();
    showToast('Profile settings updated');
  };

  return (
    <form onSubmit={save} className="max-w-xl space-y-4 rounded-2xl border border-emerald-100 bg-white p-6 dark:border-slate-800 dark:bg-slate-900">
      <h2 className="text-lg font-bold">Profile &amp; Language Settings</h2>
      <div>
        <label className="text-xs font-semibold uppercase text-slate-500">Full Name</label>
        <input value={fullName} onChange={(e) => setFullName(e.target.value)} className="mt-1 w-full rounded-xl border px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800" />
      </div>
      <div>
        <label className="text-xs font-semibold uppercase text-slate-500">Preferred Language</label>
        <select value={lang} onChange={(e) => setLang(e.target.value as 'en' | 'te' | 'hi')} className="mt-1 w-full rounded-xl border px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800">
          <option value="en">English</option>
          <option value="te">Telugu (తెలుగు)</option>
          <option value="hi">Hindi (हिन्दी)</option>
        </select>
      </div>
      <div className="grid grid-cols-2 gap-3">
        <div>
          <label className="text-xs font-semibold uppercase text-slate-500">District</label>
          <input value={district} onChange={(e) => setDistrict(e.target.value)} className="mt-1 w-full rounded-xl border px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800" />
        </div>
        <div>
          <label className="text-xs font-semibold uppercase text-slate-500">State</label>
          <input value={stateName} onChange={(e) => setStateName(e.target.value)} className="mt-1 w-full rounded-xl border px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800" />
        </div>
      </div>
      <button type="submit" className="rounded-xl bg-[#166534] px-5 py-2 text-sm font-semibold text-white">Save Changes</button>
    </form>
  );
};
