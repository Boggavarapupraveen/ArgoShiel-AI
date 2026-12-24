import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
} from 'recharts';
import { ScanSearch, CheckCircle2, AlertTriangle, UserCheck, Clock, Cpu } from 'lucide-react';
import { api } from '../services/api';
import { DetectionSession } from '../types';

const PIE_COLORS = ['#22C55E', '#F59E0B', '#94A3B8'];

export const OverviewPage: React.FC = () => {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const [data, setData] = useState<any>(null);
  const [recent, setRecent] = useState<DetectionSession[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.get('/analytics/overview'), api.get('/detections?limit=5')])
      .then(([ov, det]) => {
        setData(ov.data);
        setRecent(det.data);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {[...Array(6)].map((_, i) => (
          <div key={i} className="h-28 animate-pulse rounded-2xl bg-slate-200 dark:bg-slate-800" />
        ))}
      </div>
    );
  }

  const cards = [
    { label: 'Total Scans', value: data?.cards?.total_scans ?? 0, icon: ScanSearch, color: 'text-[#166534]' },
    { label: 'Known Pest Detections', value: data?.cards?.known_pest_detections ?? 0, icon: CheckCircle2, color: 'text-[#22C55E]' },
    { label: 'Unknown Insect Detections', value: data?.cards?.unknown_insect_detections ?? 0, icon: AlertTriangle, color: 'text-[#F59E0B]' },
    { label: 'Expert Review Requests', value: data?.cards?.expert_review_requests ?? 0, icon: UserCheck, color: 'text-blue-600' },
    { label: 'Avg Inference Latency', value: `${data?.cards?.average_inference_latency_ms ?? 0} ms`, icon: Clock, color: 'text-purple-600' },
    { label: 'Connected Edge Devices', value: data?.cards?.connected_edge_devices ?? 0, icon: Cpu, color: 'text-emerald-600' },
  ];

  return (
    <div className="space-y-6">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {cards.map((c) => {
          const Icon = c.icon;
          return (
            <div key={c.label} className="rounded-2xl border border-emerald-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
              <div className="flex items-center justify-between">
                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">{c.label}</p>
                <Icon className={`h-5 w-5 ${c.color}`} />
              </div>
              <p className="mt-2 text-2xl font-bold">{c.value}</p>
            </div>
          );
        })}
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-emerald-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h2 className="text-sm font-bold">Pest Detection Trends</h2>
          <div className="mt-4 h-64">
            {data?.trends?.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={data.trends}>
                  <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Area type="monotone" dataKey="known" stackId="1" stroke="#22C55E" fill="#22C55E" fillOpacity={0.35} />
                  <Area type="monotone" dataKey="unknown" stackId="1" stroke="#F59E0B" fill="#F59E0B" fillOpacity={0.35} />
                </AreaChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-sm text-slate-400">
                No scan records yet. Upload an image in Detect Pest to populate real trends.
              </div>
            )}
          </div>
        </div>

        <div className="rounded-2xl border border-emerald-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h2 className="text-sm font-bold">Known vs Unknown Detections</h2>
          <div className="mt-4 h-64">
            {data?.cards?.total_scans ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={data.known_vs_unknown} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={80} label>
                    {data.known_vs_unknown.map((_: unknown, idx: number) => (
                      <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-sm text-slate-400">No scans recorded yet.</div>
            )}
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-emerald-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <h2 className="text-sm font-bold">Crop-Wise Pest Occurrences</h2>
          <div className="mt-4 h-56">
            {data?.crop_occurrences?.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.crop_occurrences}>
                  <XAxis dataKey="crop" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="count" fill="#166534" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-sm text-slate-400">No crop-tagged scans yet.</div>
            )}
          </div>
        </div>

        <div className="rounded-2xl border border-emerald-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-bold">Recent Detection Records</h2>
            <Link to="/dashboard/history" className="text-xs font-semibold text-[#166534]">View all</Link>
          </div>
          <div className="mt-4 space-y-2.5">
            {recent.length === 0 ? (
              <p className="text-sm text-slate-400">No detections yet. Start a scan!</p>
            ) : (
              recent.map((r) => (
                <div key={r.id} className="flex items-center justify-between rounded-xl border border-slate-100 px-3 py-2 text-sm dark:border-slate-800">
                  <div>
                    <p className="font-semibold">
                      #{r.id} — {r.objects[0]?.label || r.decision_state}
                    </p>
                    <p className="text-xs text-slate-500">
                      {r.crop_type || 'Crop unspecified'} • {r.inference_latency_ms} ms
                    </p>
                  </div>
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                      r.decision_state === 'known_pest'
                        ? 'bg-emerald-100 text-emerald-800'
                        : 'bg-amber-100 text-amber-800'
                    }`}
                  >
                    {r.decision_state}
                  </span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
