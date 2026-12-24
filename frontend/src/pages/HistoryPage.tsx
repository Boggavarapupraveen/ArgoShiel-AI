import React, { useEffect, useState } from 'react';
import { Trash2, Download, Filter } from 'lucide-react';
import { api } from '../services/api';
import { DetectionSession } from '../types';
import { useToast } from '../components/ToastProvider';

export const HistoryPage: React.FC = () => {
  const { showToast } = useToast();
  const [items, setItems] = useState<DetectionSession[]>([]);
  const [stateFilter, setStateFilter] = useState('');
  const [loading, setLoading] = useState(true);

  const load = () => {
    setLoading(true);
    const params = stateFilter ? `?decision_state=${stateFilter}` : '';
    api
      .get(`/detections${params}`)
      .then((res) => setItems(res.data))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    load();
  }, [stateFilter]);

  const remove = async (id: number) => {
    await api.delete(`/detections/${id}`);
    showToast('Detection record deleted');
    load();
  };

  const downloadPdf = async (id: number) => {
    const res = await api.get(`/reports/detection/${id}`, { responseType: 'blob' });
    const url = URL.createObjectURL(res.data);
    const a = document.createElement('a');
    a.href = url;
    a.download = `AgroShield_Detection_Report_${id}.pdf`;
    a.click();
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Filter className="h-4 w-4 text-slate-500" />
          <select
            value={stateFilter}
            onChange={(e) => setStateFilter(e.target.value)}
            className="rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-900"
          >
            <option value="">All Decision States</option>
            <option value="known_pest">Known Pest</option>
            <option value="unknown_insect">Unknown Insect</option>
            <option value="uncertain_detection">Uncertain Detection</option>
            <option value="no_insect_detected">No Insect Detected</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="h-40 animate-pulse rounded-2xl bg-slate-200 dark:bg-slate-800" />
      ) : items.length === 0 ? (
        <div className="rounded-2xl border bg-white p-10 text-center text-sm text-slate-500 dark:border-slate-800 dark:bg-slate-900">
          No detection history found.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {items.map((item) => (
            <div key={item.id} className="overflow-hidden rounded-2xl border border-emerald-100 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
              <img
                src={item.annotated_image_url || item.original_image_url}
                alt={`Scan ${item.id}`}
                className="h-44 w-full object-cover bg-slate-100"
              />
              <div className="p-4">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-400">#{item.id}</span>
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-[11px] font-bold ${
                      item.decision_state === 'known_pest'
                        ? 'bg-emerald-100 text-emerald-800'
                        : 'bg-amber-100 text-amber-800'
                    }`}
                  >
                    {item.decision_state}
                  </span>
                </div>
                <p className="mt-2 font-bold">{item.objects[0]?.label || 'No Insect'}</p>
                <p className="text-xs text-slate-500">
                  {item.crop_type || 'Unspecified crop'} • {item.inference_latency_ms} ms
                </p>
                <div className="mt-4 flex justify-between border-t pt-3 dark:border-slate-800">
                  <button onClick={() => downloadPdf(item.id)} className="inline-flex items-center gap-1 text-xs font-semibold text-[#166534]">
                    <Download className="h-3.5 w-3.5" /> PDF
                  </button>
                  <button onClick={() => remove(item.id)} className="inline-flex items-center gap-1 text-xs font-semibold text-red-600">
                    <Trash2 className="h-3.5 w-3.5" /> Delete
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
