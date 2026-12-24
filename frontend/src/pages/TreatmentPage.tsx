import React, { useState } from 'react';
import { useLocation } from 'react-router-dom';
import { AlertTriangle, CheckCircle2, ShieldAlert } from 'lucide-react';
import { api } from '../services/api';
import { DetectionSession } from '../types';
import { ALL_CROPS } from '../utils/crops';
import { useToast } from '../components/ToastProvider';

export const TreatmentPage: React.FC = () => {
  const { showToast } = useToast();
  const location = useLocation();
  const passedSession = (location.state as { session?: DetectionSession } | null)?.session;

  const [pestName, setPestName] = useState(passedSession?.objects[0]?.label || 'Fall Armyworm');
  const [cropName, setCropName] = useState(passedSession?.crop_type || 'Maize');
  const [decisionState, setDecisionState] = useState<string>(passedSession?.decision_state || 'known_pest');
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const fetchRecs = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const { data } = await api.post('/recommendations', {
        pest_common_name: pestName,
        crop_name: cropName || null,
        decision_state: decisionState,
      });
      setResult(data);
    } catch {
      showToast('Failed to retrieve recommendations. Please verify backend connection.', 'error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <form onSubmit={fetchRecs} className="grid gap-3 rounded-2xl border border-emerald-100 bg-white p-5 sm:grid-cols-4 dark:border-slate-800 dark:bg-slate-900">
        <input
          value={pestName}
          onChange={(e) => setPestName(e.target.value)}
          placeholder="Pest Name"
          className="rounded-xl border px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
        />
        <input
          list="all-crops-datalist"
          value={cropName}
          onChange={(e) => setCropName(e.target.value)}
          placeholder="Any Crop Field (e.g., Maize, Wheat, Mango)"
          className="rounded-xl border px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
        />
        <datalist id="all-crops-datalist">
          {ALL_CROPS.filter((c) => c !== 'Other / Custom Crop').map((c) => (
            <option key={c} value={c} />
          ))}
        </datalist>
        <select
          value={decisionState}
          onChange={(e) => setDecisionState(e.target.value)}
          className="rounded-xl border px-3 py-2 text-sm dark:border-slate-700 dark:bg-slate-800"
        >
          <option value="known_pest">Known Pest</option>
          <option value="unknown_insect">Unknown Insect</option>
          <option value="uncertain_detection">Uncertain Detection</option>
        </select>
        <button type="submit" disabled={loading} className="rounded-xl bg-[#166534] px-4 py-2 text-sm font-semibold text-white">
          {loading ? 'Checking...' : 'Get Verified IPM'}
        </button>
      </form>

      {result && (
        <div className="space-y-4">
          <div
            className={`rounded-2xl border p-4 flex items-start gap-3 ${
              result.chemical_allowed
                ? 'border-emerald-200 bg-emerald-50 text-emerald-900'
                : 'border-amber-200 bg-amber-50 text-amber-900 dark:border-amber-900 dark:bg-amber-950/30 dark:text-amber-200'
            }`}
          >
            {result.chemical_allowed ? <CheckCircle2 className="h-5 w-5 shrink-0" /> : <ShieldAlert className="h-5 w-5 shrink-0" />}
            <div>
              <p className="text-sm font-bold">{result.chemical_allowed ? 'Verified Product Eligible (IPM First)' : 'Chemical Recommendation Disabled'}</p>
              <p className="mt-1 text-sm">{result.safety_notice}</p>
            </div>
          </div>

          {result.ipm_recommendations && (
            <div className="rounded-2xl border border-emerald-100 bg-white p-5 space-y-2 text-sm dark:border-slate-800 dark:bg-slate-900">
              <h3 className="font-bold text-base">IPM Protocol: {result.ipm_recommendations.pest_common_name}</h3>
              <p><strong>Preventive:</strong> {result.ipm_recommendations.preventive_measures?.join(', ')}</p>
              <p><strong>Cultural:</strong> {result.ipm_recommendations.cultural_control?.join(', ')}</p>
              <p><strong>Mechanical:</strong> {result.ipm_recommendations.mechanical_control?.join(', ')}</p>
              <p><strong>Biological:</strong> {result.ipm_recommendations.biological_control?.join(', ')}</p>
              <p className="text-xs text-slate-500">Source: {result.ipm_recommendations.source_reference}</p>
            </div>
          )}

          {!result.chemical_allowed && (
            <div className="rounded-2xl border border-dashed border-slate-300 p-6 text-center text-sm text-slate-500 dark:border-slate-700">
              <AlertTriangle className="mx-auto h-6 w-6 text-amber-500" />
              <p className="mt-2 font-medium">Pesticide product cards are locked until pest, crop, and CIB&amp;RC registration are verified.</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
