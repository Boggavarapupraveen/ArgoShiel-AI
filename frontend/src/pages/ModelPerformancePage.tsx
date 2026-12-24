import React, { useEffect, useState } from 'react';
import { Download, Info } from 'lucide-react';
import { api } from '../services/api';

export const ModelPerformancePage: React.FC = () => {
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const [perf, setPerf] = useState<any>(null);
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const [bench, setBench] = useState<any>(null);

  useEffect(() => {
    Promise.all([api.get('/analytics/model-performance'), api.get('/analytics/benchmarks')]).then(([p, b]) => {
      setPerf(p.data);
      setBench(b.data);
    });
  }, []);

  const exportCsv = async () => {
    const res = await api.get('/reports/evaluation', { responseType: 'blob' });
    const url = URL.createObjectURL(res.data);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'agroshield_evaluation_report.csv';
    a.click();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2 rounded-xl border border-blue-200 bg-blue-50 px-4 py-2 text-xs text-blue-900 dark:border-blue-900 dark:bg-blue-950/30 dark:text-blue-200">
          <Info className="h-4 w-4 shrink-0" />
          <span>{perf?.message || 'Showing evaluation metrics from machine_learning/results/.'}</span>
        </div>
        <button onClick={exportCsv} className="inline-flex items-center gap-2 rounded-xl bg-[#166534] px-4 py-2 text-sm font-semibold text-white">
          <Download className="h-4 w-4" /> Export CSV
        </button>
      </div>

      <div className="overflow-x-auto rounded-2xl border border-emerald-100 bg-white dark:border-slate-800 dark:bg-slate-900">
        <div className="border-b px-5 py-3 font-bold text-sm dark:border-slate-800">Unknown Rejection &amp; Detection Comparison</div>
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase text-slate-500 dark:bg-slate-800">
            <tr>
              <th className="px-4 py-3">Method</th>
              <th className="px-4 py-3">mAP@0.5</th>
              <th className="px-4 py-3">Known Acc</th>
              <th className="px-4 py-3">AUROC</th>
              <th className="px-4 py-3">AUPR</th>
              <th className="px-4 py-3">FPR@95TPR</th>
              <th className="px-4 py-3">Unknown Recall</th>
              <th className="px-4 py-3">Latency (ms)</th>
            </tr>
          </thead>
          <tbody>
            {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
            {(perf?.methods || []).map((m: any) => (
              <tr key={m.method} className="border-b last:border-0 dark:border-slate-800">
                <td className="px-4 py-3 font-semibold">{m.method}</td>
                <td className="px-4 py-3">{m.map_50}</td>
                <td className="px-4 py-3">{m.known_accuracy}</td>
                <td className="px-4 py-3">{m.auroc}</td>
                <td className="px-4 py-3">{m.aupr}</td>
                <td className="px-4 py-3">{m.fpr_95_tpr}</td>
                <td className="px-4 py-3">{m.unknown_recall}</td>
                <td className="px-4 py-3">{m.latency_ms}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="overflow-x-auto rounded-2xl border border-emerald-100 bg-white dark:border-slate-800 dark:bg-slate-900">
        <div className="border-b px-5 py-3 font-bold text-sm dark:border-slate-800">Edge Deployment Hardware Benchmarks</div>
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 text-xs uppercase text-slate-500 dark:bg-slate-800">
            <tr>
              <th className="px-4 py-3">Model Format</th>
              <th className="px-4 py-3">Size (MB)</th>
              <th className="px-4 py-3">Avg Latency (ms)</th>
              <th className="px-4 py-3">P95 Latency (ms)</th>
              <th className="px-4 py-3">FPS</th>
              <th className="px-4 py-3">RAM (MB)</th>
              <th className="px-4 py-3">Accuracy</th>
            </tr>
          </thead>
          <tbody>
            {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
            {(bench?.models || []).map((b: any) => (
              <tr key={b.format} className="border-b last:border-0 dark:border-slate-800">
                <td className="px-4 py-3 font-semibold">{b.format}</td>
                <td className="px-4 py-3">{b.size_mb}</td>
                <td className="px-4 py-3">{b.avg_latency_ms}</td>
                <td className="px-4 py-3">{b.p95_latency_ms}</td>
                <td className="px-4 py-3">{b.fps}</td>
                <td className="px-4 py-3">{b.ram_mb}</td>
                <td className="px-4 py-3">{b.accuracy}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
