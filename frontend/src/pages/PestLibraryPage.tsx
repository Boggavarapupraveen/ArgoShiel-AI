import React, { useEffect, useState } from 'react';
import { Search, ShieldCheck, Bug, X } from 'lucide-react';
import { api } from '../services/api';
import { PestEntry } from '../types';
import { CROP_CATEGORIES } from '../utils/crops';

export const PestLibraryPage: React.FC = () => {
  const [pests, setPests] = useState<PestEntry[]>([]);
  const [search, setSearch] = useState('');
  const [crop, setCrop] = useState('');
  const [selected, setSelected] = useState<PestEntry | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const params = new URLSearchParams();
    if (search) params.set('search', search);
    if (crop) params.set('crop', crop);
    setError(null);
    api
      .get(`/pests?${params.toString()}`)
      .then((res) => setPests(res.data))
      .catch(() => setError('Unable to load pest library right now. Make sure the backend server is running.'));
  }, [search, crop]);

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap gap-3">
        <div className="relative flex-1 min-w-[220px]">
          <Search className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by common or scientific name..."
            className="w-full rounded-xl border border-slate-200 bg-white pl-9 pr-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
          />
        </div>
        <select
          value={crop}
          onChange={(e) => setCrop(e.target.value)}
          className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
        >
          <option value="">All Crop Fields</option>
          {CROP_CATEGORIES.map((group) => (
            <optgroup key={group.category} label={group.category}>
              {group.crops.map((c) => (
                <option key={c} value={c}>{c}</option>
              ))}
            </optgroup>
          ))}
        </select>
      </div>

      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700 dark:border-red-900 dark:bg-red-950/30 dark:text-red-300">
          {error}
        </div>
      )}

      {!error && pests.length === 0 && (
        <div className="rounded-2xl border border-dashed border-slate-300 p-8 text-center text-sm text-slate-500 dark:border-slate-700">
          No pest entries match this crop filter yet. AgroShield AI still supports scanning unknown insects from any crop field in Detect Pest.
        </div>
      )}

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {pests.map((p) => (
          <div
            key={p.id}
            onClick={() => setSelected(p)}
            className="cursor-pointer rounded-2xl border border-emerald-100 bg-white p-5 shadow-sm transition hover:border-[#166534] dark:border-slate-800 dark:bg-slate-900"
          >
            <div className="flex items-center justify-between gap-2">
              {p.is_supported_model_class ? (
                <span className="inline-flex items-center gap-1 rounded-full bg-emerald-100 px-2.5 py-0.5 text-[11px] font-bold text-[#166534]">
                  <ShieldCheck className="h-3 w-3" /> Model Class #{p.class_index}
                </span>
              ) : (
                <span className="inline-flex items-center gap-1 rounded-full bg-blue-100 px-2.5 py-0.5 text-[11px] font-bold text-blue-800">
                  <Bug className="h-3 w-3" /> {p.is_beneficial ? 'Beneficial Insect' : 'Library Entry'}
                </span>
              )}
            </div>
            <h3 className="mt-3 text-base font-bold">{p.common_name}</h3>
            <p className="text-xs italic text-slate-500">{p.scientific_name}</p>
            <p className="mt-2 line-clamp-2 text-xs text-slate-600 dark:text-slate-400">{p.symptoms}</p>
            <div className="mt-3 flex flex-wrap gap-1.5">
              {p.affected_crops.map((c) => (
                <span key={c} className="rounded-md bg-slate-100 px-2 py-0.5 text-[11px] dark:bg-slate-800">{c}</span>
              ))}
            </div>
          </div>
        ))}
      </div>

      {selected && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
          <div className="max-h-[85vh] w-full max-w-2xl overflow-y-auto rounded-2xl bg-white p-6 shadow-2xl dark:bg-slate-900">
            <div className="flex items-start justify-between">
              <div>
                <h2 className="text-xl font-bold">{selected.common_name}</h2>
                <p className="text-sm italic text-slate-500">{selected.scientific_name}</p>
              </div>
              <button onClick={() => setSelected(null)}><X className="h-5 w-5" /></button>
            </div>
            <div className="mt-4 space-y-3 text-sm">
              <p><strong>Identification:</strong> {selected.identification_characteristics}</p>
              <p><strong>Life Cycle:</strong> {selected.life_cycle}</p>
              <p><strong>Damage &amp; Symptoms:</strong> {selected.typical_damage} — {selected.symptoms}</p>
              <p><strong>Monitoring:</strong> {selected.monitoring_techniques}</p>
              {selected.economic_threshold && <p><strong>Economic Threshold (ETL):</strong> {selected.economic_threshold}</p>}
              <div className="rounded-xl bg-emerald-50 p-4 dark:bg-emerald-950/30">
                <p className="font-bold text-[#166534] dark:text-emerald-300">Integrated Pest Management (IPM)</p>
                <p className="mt-1"><strong>Preventive:</strong> {selected.management.preventive_measures.join('; ')}</p>
                <p className="mt-1"><strong>Cultural:</strong> {selected.management.cultural_control.join('; ')}</p>
                <p className="mt-1"><strong>Mechanical:</strong> {selected.management.mechanical_control.join('; ')}</p>
                <p className="mt-1"><strong>Biological:</strong> {selected.management.biological_control.join('; ')}</p>
                <p className="mt-2 text-xs text-slate-500">Source: {selected.management.source_reference}</p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
