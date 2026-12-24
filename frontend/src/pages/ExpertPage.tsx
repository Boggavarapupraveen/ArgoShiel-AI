import React, { useEffect, useState } from 'react';
import { UserCheck, CheckCircle2 } from 'lucide-react';
import { api } from '../services/api';
import { useAuth } from '../store/authContext';
import { useToast } from '../components/ToastProvider';

export const ExpertPage: React.FC = () => {
  const { user } = useAuth();
  const { showToast } = useToast();
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const [requests, setRequests] = useState<any[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [ident, setIdent] = useState('');
  const [advice, setAdvice] = useState('');
  const [beneficial, setBeneficial] = useState(false);
  const [retrain, setRetrain] = useState(false);

  const load = () => api.get('/expert/requests').then((res) => setRequests(res.data));
  useEffect(() => {
    load();
  }, []);

  const submitReview = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeId) return;
    await api.patch(`/expert/requests/${activeId}`, {
      status: 'resolved',
      verified_identification: ident,
      is_beneficial: beneficial,
      management_advice: advice,
      approved_for_retraining: retrain,
    });
    showToast('Expert review saved');
    setActiveId(null);
    load();
  };

  const canReview = user?.role === 'expert' || user?.role === 'admin';

  return (
    <div className="space-y-6">
      {requests.length === 0 ? (
        <div className="rounded-2xl border bg-white p-10 text-center text-sm text-slate-500 dark:border-slate-800 dark:bg-slate-900">
          No expert consultation requests yet. Unknown insect detections can be escalated from the Detect Pest page.
        </div>
      ) : (
        <div className="grid gap-4 md:grid-cols-2">
          {requests.map((r) => (
            <div key={r.id} className="rounded-2xl border border-emerald-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-slate-400">Request #{r.id} (Scan #{r.session_id})</span>
                <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${r.status === 'resolved' ? 'bg-emerald-100 text-emerald-800' : 'bg-amber-100 text-amber-800'}`}>
                  {r.status}
                </span>
              </div>
              {r.annotated_image_url && (
                <img src={r.annotated_image_url} alt="Unknown insect" className="mt-3 h-40 w-full rounded-xl object-contain bg-slate-50" />
              )}
              <p className="mt-3 text-sm"><strong>Crop / District:</strong> {r.crop_type || 'N/A'} / {r.district || 'N/A'}</p>
              <p className="text-xs text-slate-600 dark:text-slate-400 mt-1">{r.farmer_notes}</p>
              {r.reviews?.length > 0 && (
                <div className="mt-3 rounded-xl bg-emerald-50 p-3 text-xs dark:bg-emerald-950/30">
                  <p className="font-bold flex items-center gap-1"><CheckCircle2 className="h-3.5 w-3.5" /> Verified: {r.reviews[0].verified_identification}</p>
                  <p className="mt-1">{r.reviews[0].management_advice}</p>
                </div>
              )}
              {canReview && r.status !== 'resolved' && (
                <button
                  onClick={() => setActiveId(r.id)}
                  className="mt-3 inline-flex items-center gap-1.5 rounded-xl bg-[#166534] px-3 py-1.5 text-xs font-semibold text-white"
                >
                  <UserCheck className="h-3.5 w-3.5" /> Review Case
                </button>
              )}
            </div>
          ))}
        </div>
      )}

      {activeId && (
        <form onSubmit={submitReview} className="rounded-2xl border border-emerald-200 bg-white p-6 space-y-4 dark:border-slate-700 dark:bg-slate-900">
          <h3 className="font-bold">Submit Expert Verification for Request #{activeId}</h3>
          <input
            required
            placeholder="Verified Species / Identification"
            value={ident}
            onChange={(e) => setIdent(e.target.value)}
            className="w-full rounded-xl border px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
          />
          <textarea
            required
            placeholder="IPM Management Advice"
            rows={3}
            value={advice}
            onChange={(e) => setAdvice(e.target.value)}
            className="w-full rounded-xl border px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
          />
          <div className="flex flex-wrap gap-4 text-sm">
            <label className="flex items-center gap-2">
              <input type="checkbox" checked={beneficial} onChange={(e) => setBeneficial(e.target.checked)} />
              Beneficial Species
            </label>
            <label className="flex items-center gap-2">
              <input type="checkbox" checked={retrain} onChange={(e) => setRetrain(e.target.checked)} />
              Approve for Future Retraining Export
            </label>
          </div>
          <div className="flex gap-2">
            <button type="submit" className="rounded-xl bg-[#166534] px-4 py-2 text-sm font-semibold text-white">Submit Review</button>
            <button type="button" onClick={() => setActiveId(null)} className="rounded-xl border px-4 py-2 text-sm">Cancel</button>
          </div>
        </form>
      )}
    </div>
  );
};
