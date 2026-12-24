import React, { useEffect, useState } from 'react';
import { Cpu, Plus } from 'lucide-react';
import { api } from '../services/api';
import { useToast } from '../components/ToastProvider';

export const DevicesPage: React.FC = () => {
  const { showToast } = useToast();
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const [devices, setDevices] = useState<any[]>([]);
  const [uid, setUid] = useState('');
  const [name, setName] = useState('');
  const [hw, setHw] = useState('raspberry_pi_4');
  const [newToken, setNewToken] = useState<string | null>(null);

  const load = () => api.get('/devices').then((res) => setDevices(res.data));

  useEffect(() => {
    load();
    const timer = setInterval(load, 10000);
    return () => clearInterval(timer);
  }, []);

  const register = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const { data } = await api.post('/devices/register', {
        device_uid: uid,
        device_name: name,
        hardware_type: hw,
      });
      setNewToken(data.device_api_token);
      setUid('');
      setName('');
      showToast('Edge device registered!');
      load();
    } catch {
      showToast('Registration failed (UID may already exist)', 'error');
    }
  };

  return (
    <div className="space-y-6">
      <form onSubmit={register} className="grid gap-3 rounded-2xl border border-emerald-100 bg-white p-5 sm:grid-cols-4 dark:border-slate-800 dark:bg-slate-900">
        <input required placeholder="Device UID (e.g., rpi-field-01)" value={uid} onChange={(e) => setUid(e.target.value)} className="rounded-xl border px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800" />
        <input required placeholder="Device Name" value={name} onChange={(e) => setName(e.target.value)} className="rounded-xl border px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800" />
        <select value={hw} onChange={(e) => setHw(e.target.value)} className="rounded-xl border px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800">
          <option value="raspberry_pi_4">Raspberry Pi 4</option>
          <option value="raspberry_pi_5">Raspberry Pi 5</option>
          <option value="jetson_nano">NVIDIA Jetson Nano</option>
        </select>
        <button type="submit" className="inline-flex items-center justify-center gap-1.5 rounded-xl bg-[#166534] px-4 py-2 text-sm font-semibold text-white">
          <Plus className="h-4 w-4" /> Register Device
        </button>
      </form>

      {newToken && (
        <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
          <strong>Save your Edge Device API Token now:</strong> <code className="rounded bg-white px-2 py-0.5">{newToken}</code>
        </div>
      )}

      {devices.length === 0 ? (
        <div className="rounded-2xl border bg-white p-10 text-center text-sm text-slate-500 dark:border-slate-800 dark:bg-slate-900">
          No edge devices registered yet.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {devices.map((d) => (
            <div key={d.id} className="rounded-2xl border border-emerald-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Cpu className="h-5 w-5 text-[#166534]" />
                  <span className="font-bold">{d.device_name}</span>
                </div>
                <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${d.status === 'online' ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-200 text-slate-700'}`}>
                  {d.status}
                </span>
              </div>
              <p className="mt-1 text-xs text-slate-500">{d.device_uid} • {d.hardware_type}</p>
              <div className="mt-4 grid grid-cols-2 gap-2 text-xs">
                <div className="rounded-lg bg-slate-50 p-2 dark:bg-slate-800">CPU: {d.latest_metrics?.cpu_pct ?? 'N/A'}%</div>
                <div className="rounded-lg bg-slate-50 p-2 dark:bg-slate-800">RAM: {d.latest_metrics?.ram_pct ?? 'N/A'}%</div>
                <div className="rounded-lg bg-slate-50 p-2 dark:bg-slate-800">Temp: {d.latest_metrics?.temperature_c ?? 'N/A'} °C</div>
                <div className="rounded-lg bg-slate-50 p-2 dark:bg-slate-800">Latency: {d.latest_metrics?.inference_latency_ms ?? 'N/A'} ms</div>
              </div>
              <p className="mt-3 text-[11px] text-slate-400">Sync: {d.sync_status} • Processed: {d.total_processed_images}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
