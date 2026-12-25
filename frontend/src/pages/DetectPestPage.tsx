import React, { useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  UploadCloud,
  Camera,
  AlertTriangle,
  CheckCircle2,
  Download,
  UserCheck,
  Bot,
  BookOpen,
  RotateCcw,
  FlaskConical,
} from 'lucide-react';
import { api } from '../services/api';
import { DetectionSession } from '../types';
import { useToast } from '../components/ToastProvider';
import { CROP_CATEGORIES } from '../utils/crops';

export const DetectPestPage: React.FC = () => {
  const { showToast } = useToast();
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [files, setFiles] = useState<File[]>([]);
  const [cropType, setCropType] = useState('');
  const [customCrop, setCustomCrop] = useState('');
  const [growthStage, setGrowthStage] = useState('');
  const [district, setDistrict] = useState('');
  const [symptoms, setSymptoms] = useState('');
  const [affectedArea, setAffectedArea] = useState('');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<DetectionSession[]>([]);
  const [activeIdx, setActiveIdx] = useState(0);
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const [solution, setSolution] = useState<any>(null);
  const [solutionLoading, setSolutionLoading] = useState(false);

  const active = results[activeIdx];

  useEffect(() => {
    if (!active) {
      setSolution(null);
      return;
    }
    const label = active.objects[0]?.label || '';
    if (!label || active.decision_state === 'no_insect_detected') {
      setSolution(null);
      return;
    }
    setSolutionLoading(true);
    api
      .post('/recommendations', {
        pest_common_name: label,
        crop_name: active.crop_type || null,
        decision_state: active.decision_state,
      })
      .then((res) => setSolution(res.data))
      .catch(() => setSolution(null))
      .finally(() => setSolutionLoading(false));
  }, [active]);

  const handleFiles = (selected: FileList | null) => {
    if (!selected) return;
    setFiles(Array.from(selected));
  };

  const runDetection = async () => {
    if (!files.length) {
      showToast('Please select at least one image (JPG, PNG, WebP)', 'warning');
      return;
    }
    setLoading(true);
    const resolvedCrop = cropType === 'Other / Custom Crop' ? customCrop.trim() : cropType;
    try {
      if (files.length === 1) {
        const fd = new FormData();
        fd.append('file', files[0]);
        if (resolvedCrop) fd.append('crop_type', resolvedCrop);
        if (growthStage) fd.append('growth_stage', growthStage);
        if (district) fd.append('district', district);
        if (symptoms) fd.append('observed_symptoms', symptoms);
        if (affectedArea) fd.append('affected_area_pct', affectedArea);
        const { data } = await api.post('/detect/image', fd);
        setResults([data]);
        setActiveIdx(0);
      } else {
        const fd = new FormData();
        files.forEach((f) => fd.append('files', f));
        if (resolvedCrop) fd.append('crop_type', resolvedCrop);
        const { data } = await api.post('/detect/batch', fd);
        setResults(data);
        setActiveIdx(0);
      }
      showToast('Detection completed');
    } catch (err: unknown) {
      // eslint-disable-next-line @typescript-eslint/no-explicit-any
      const msg = (err as any)?.response?.data?.detail || 'Detection failed';
      showToast(msg, 'error');
    } finally {
      setLoading(false);
    }
  };

  const requestExpert = async (sessionId: number) => {
    try {
      await api.post('/expert/requests', {
        session_id: sessionId,
        farmer_notes: symptoms || 'Requested review from detection screen',
        crop_type: cropType || undefined,
        district: district || undefined,
      });
      showToast('Expert consultation request submitted!');
    } catch {
      showToast('Failed to submit expert request', 'error');
    }
  };

  const downloadReport = async (sessionId: number) => {
    const res = await api.get(`/reports/detection/${sessionId}`, { responseType: 'blob' });
    const url = URL.createObjectURL(res.data);
    const a = document.createElement('a');
    a.href = url;
    a.download = `AgroShield_Detection_Report_${sessionId}.pdf`;
    a.click();
  };


  return (
    <div className="space-y-6">
      {!active ? (
        <div className="grid gap-6 lg:grid-cols-3">
          <div className="lg:col-span-2 rounded-2xl border-2 border-dashed border-emerald-300 bg-white p-8 text-center dark:border-slate-700 dark:bg-slate-900">
            <div
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault();
                handleFiles(e.dataTransfer.files);
              }}
              className="flex flex-col items-center justify-center py-6"
            >
              <UploadCloud className="h-12 w-12 text-[#166534]" />
              <p className="mt-3 text-base font-bold">Drag &amp; drop crop or insect images</p>
              <p className="mt-1 text-xs text-slate-500">Supports JPG, JPEG, PNG, WebP (Single or Batch up to 10)</p>
              <div className="mt-5 flex flex-wrap justify-center gap-3">
                <button
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  className="rounded-xl bg-[#166534] px-5 py-2.5 text-sm font-semibold text-white hover:bg-emerald-800"
                >
                  Browse Files
                </button>
                <button
                  type="button"
                  onClick={() => navigate('/dashboard/live-camera')}
                  className="inline-flex items-center gap-2 rounded-xl border border-emerald-200 px-5 py-2.5 text-sm font-semibold text-[#166534] hover:bg-emerald-50 dark:border-slate-700 dark:text-emerald-300"
                >
                  <Camera className="h-4 w-4" /> Capture via Camera
                </button>
              </div>
              <input
                ref={fileInputRef}
                type="file"
                multiple
                accept=".jpg,.jpeg,.png,.webp"
                className="hidden"
                onChange={(e) => handleFiles(e.target.files)}
              />
              {files.length > 0 && (
                <div className="mt-4 text-sm font-medium text-[#166534]">
                  Selected: {files.map((f) => f.name).join(', ')}
                </div>
              )}
            </div>
          </div>

          <div className="rounded-2xl border border-emerald-100 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <h2 className="text-sm font-bold">Optional Field Context</h2>
            <div className="mt-4 space-y-3 text-sm">
              <select
                value={cropType}
                onChange={(e) => setCropType(e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 dark:border-slate-700 dark:bg-slate-800"
              >
                <option value="">Select Any Crop Field Type</option>
                {CROP_CATEGORIES.map((group) => (
                  <optgroup key={group.category} label={group.category}>
                    {group.crops.map((c) => (
                      <option key={c} value={c}>{c}</option>
                    ))}
                  </optgroup>
                ))}
              </select>
              {cropType === 'Other / Custom Crop' && (
                <input
                  placeholder="Enter your crop field name (e.g., Dragon Fruit, Quinoa)"
                  value={customCrop}
                  onChange={(e) => setCustomCrop(e.target.value)}
                  className="w-full rounded-xl border border-slate-200 px-3 py-2 dark:border-slate-700 dark:bg-slate-800"
                />
              )}
              <input
                placeholder="Growth Stage (e.g., Vegetative, Flowering)"
                value={growthStage}
                onChange={(e) => setGrowthStage(e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 dark:border-slate-700 dark:bg-slate-800"
              />
              <input
                placeholder="District (e.g., Guntur, Warangal)"
                value={district}
                onChange={(e) => setDistrict(e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 dark:border-slate-700 dark:bg-slate-800"
              />
              <input
                type="number"
                placeholder="Estimated Affected Area (%)"
                value={affectedArea}
                onChange={(e) => setAffectedArea(e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 dark:border-slate-700 dark:bg-slate-800"
              />
              <textarea
                placeholder="Observed crop symptoms..."
                rows={2}
                value={symptoms}
                onChange={(e) => setSymptoms(e.target.value)}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 dark:border-slate-700 dark:bg-slate-800"
              />
              <button
                onClick={runDetection}
                disabled={loading}
                className="w-full rounded-xl bg-[#166534] py-2.5 font-semibold text-white hover:bg-emerald-800 disabled:opacity-50"
              >
                {loading ? 'Analyzing Image...' : 'Run Unknown-Aware Detection'}
              </button>
            </div>
          </div>
        </div>
      ) : (
        <div className="space-y-6">
          {results.length > 1 && (
            <div className="flex gap-2 overflow-x-auto">
              {results.map((r, idx) => (
                <button
                  key={r.id}
                  onClick={() => setActiveIdx(idx)}
                  className={`rounded-xl px-3 py-1.5 text-xs font-semibold ${
                    idx === activeIdx ? 'bg-[#166534] text-white' : 'bg-white border dark:bg-slate-900'
                  }`}
                >
                  Image #{idx + 1} ({r.decision_state})
                </button>
              ))}
            </div>
          )}

          {/* Decision Banner */}
          <div
            className={`rounded-2xl border p-4 ${
              active.decision_state === 'known_pest'
                ? 'border-emerald-200 bg-emerald-50 text-emerald-900 dark:border-emerald-900 dark:bg-emerald-950/40 dark:text-emerald-200'
                : 'border-amber-200 bg-amber-50 text-amber-900 dark:border-amber-900 dark:bg-amber-950/40 dark:text-amber-200'
            }`}
          >
            <div className="flex items-start gap-3">
              {active.decision_state === 'known_pest' ? (
                <CheckCircle2 className="h-5 w-5 shrink-0 text-emerald-600 mt-0.5" />
              ) : (
                <AlertTriangle className="h-5 w-5 shrink-0 text-amber-600 mt-0.5" />
              )}
              <div>
                <p className="font-bold uppercase text-xs tracking-wider">
                  Decision: {active.decision_state.replace('_', ' ')}
                </p>
                <p className="mt-1 text-sm">{active.explanation}</p>
              </div>
            </div>
          </div>

          {/* Side-by-side Images */}
          <div className="grid gap-6 md:grid-cols-2">
            <div className="rounded-2xl border border-emerald-100 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
              <p className="mb-2 text-xs font-bold uppercase text-slate-500">Original Image</p>
              <img src={active.original_image_url} alt="Original" className="max-h-80 w-full rounded-xl object-contain bg-slate-50 dark:bg-slate-950" />
            </div>
            <div className="rounded-2xl border border-emerald-100 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
              <div className="mb-2 flex items-center justify-between">
                <p className="text-xs font-bold uppercase text-slate-500">Processed Image (Green = Known, Amber = Unknown/Uncertain)</p>
              </div>
              <img
                src={active.annotated_image_url || active.original_image_url}
                alt="Annotated"
                className="max-h-80 w-full rounded-xl object-contain bg-slate-50 dark:bg-slate-950"
              />
            </div>
          </div>

          {/* Telemetry & Detected Objects */}
          <div className="grid gap-4 sm:grid-cols-4">
            <div className="rounded-xl border bg-white p-3.5 text-sm dark:border-slate-800 dark:bg-slate-900">
              <p className="text-xs text-slate-500">Insects Detected</p>
              <p className="font-bold text-lg">{active.insect_count}</p>
            </div>
            <div className="rounded-xl border bg-white p-3.5 text-sm dark:border-slate-800 dark:bg-slate-900">
              <p className="text-xs text-slate-500">Inference Latency</p>
              <p className="font-bold text-lg">{active.inference_latency_ms} ms</p>
            </div>
            <div className="rounded-xl border bg-white p-3.5 text-sm dark:border-slate-800 dark:bg-slate-900">
              <p className="text-xs text-slate-500">Model Version</p>
              <p className="font-bold text-xs mt-1">{active.model_version}</p>
            </div>
            <div className="rounded-xl border bg-white p-3.5 text-sm dark:border-slate-800 dark:bg-slate-900">
              <p className="text-xs text-slate-500">Timestamp</p>
              <p className="font-bold text-xs mt-1">{new Date(active.created_at).toLocaleString()}</p>
            </div>
          </div>

          {active.objects.length > 0 && (
            <div className="overflow-x-auto rounded-2xl border border-emerald-100 bg-white dark:border-slate-800 dark:bg-slate-900">
              <table className="w-full text-left text-sm">
                <thead className="border-b bg-slate-50 text-xs uppercase text-slate-500 dark:border-slate-800 dark:bg-slate-800">
                  <tr>
                    <th className="px-4 py-3">Pest / Label</th>
                    <th className="px-4 py-3">Scientific Name</th>
                    <th className="px-4 py-3">Confidence</th>
                    <th className="px-4 py-3">Unknown Score</th>
                    <th className="px-4 py-3">Feature Distance</th>
                  </tr>
                </thead>
                <tbody>
                  {active.objects.map((o) => (
                    <tr key={o.id} className="border-b last:border-0 dark:border-slate-800">
                      <td className="px-4 py-3 font-semibold">{o.label}</td>
                      <td className="px-4 py-3 italic text-slate-500">{o.scientific_name || '-'}</td>
                      <td className="px-4 py-3">{(o.confidence * 100).toFixed(1)}%</td>
                      <td className="px-4 py-3">{o.unknown_score.toFixed(3)}</td>
                      <td className="px-4 py-3">{o.feature_distance?.toFixed(3) ?? 'N/A'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {/* Inline Detected Pest / Disease & Solution Card */}
          <div className="rounded-2xl border border-emerald-200 bg-white p-5 shadow-sm dark:border-emerald-900 dark:bg-slate-900">
            <h2 className="text-base font-bold flex items-center gap-2 text-[#166534] dark:text-emerald-400">
              <FlaskConical className="h-5 w-5" />
              Detected Issue &amp; Recommended Solution
            </h2>

            {solutionLoading ? (
              <p className="mt-3 text-sm text-slate-500">Loading verified solution...</p>
            ) : active.decision_state === 'no_insect_detected' ? (
              <div className="mt-3 space-y-2 text-sm text-slate-700 dark:text-slate-300">
                <p className="font-semibold">No pest or insect detected in this image.</p>
                <p>If your crop leaves show spots, yellowing, or wilting, upload a closer well-lit photo of the affected leaf or insect, or describe the symptoms to AgroBot.</p>
              </div>
            ) : solution?.ipm_recommendations ? (
              <div className="mt-3 space-y-3 text-sm">
                <div>
                  <p className="font-bold text-base">
                    {solution.ipm_recommendations.pest_common_name}{' '}
                    <span className="text-xs font-normal italic text-slate-500">
                      ({solution.ipm_recommendations.scientific_name})
                    </span>
                  </p>
                  {solution.ipm_recommendations.economic_threshold && (
                    <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">
                      <strong>Economic Threshold (ETL):</strong> {solution.ipm_recommendations.economic_threshold}
                    </p>
                  )}
                </div>

                <div className="grid gap-3 md:grid-cols-2">
                  <div className="rounded-xl bg-emerald-50 p-3 dark:bg-emerald-950/30">
                    <p className="text-xs font-bold uppercase text-[#166534] dark:text-emerald-300">Preventive Measures</p>
                    <ul className="mt-1 list-disc pl-4 space-y-0.5 text-xs">
                      {(solution.ipm_recommendations.preventive_measures || []).map((item: string) => (
                        <li key={item}>{item}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-xl bg-emerald-50 p-3 dark:bg-emerald-950/30">
                    <p className="text-xs font-bold uppercase text-[#166534] dark:text-emerald-300">Biological Control (Recommended First)</p>
                    <ul className="mt-1 list-disc pl-4 space-y-0.5 text-xs">
                      {(solution.ipm_recommendations.biological_control || []).map((item: string) => (
                        <li key={item}>{item}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800">
                    <p className="text-xs font-bold uppercase text-slate-600 dark:text-slate-300">Cultural Control</p>
                    <ul className="mt-1 list-disc pl-4 space-y-0.5 text-xs">
                      {(solution.ipm_recommendations.cultural_control || []).map((item: string) => (
                        <li key={item}>{item}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800">
                    <p className="text-xs font-bold uppercase text-slate-600 dark:text-slate-300">Mechanical Control</p>
                    <ul className="mt-1 list-disc pl-4 space-y-0.5 text-xs">
                      {(solution.ipm_recommendations.mechanical_control || []).map((item: string) => (
                        <li key={item}>{item}</li>
                      ))}
                    </ul>
                  </div>
                </div>

                <div className="rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs text-amber-900 dark:border-amber-900 dark:bg-amber-950/30 dark:text-amber-200">
                  <strong>Safety Note:</strong> {solution.safety_notice}
                </div>
                <p className="text-[11px] text-slate-500">
                  Source: {solution.ipm_recommendations.source_reference}
                </p>
              </div>
            ) : (
              <div className="mt-3 space-y-2 text-sm text-amber-900 dark:text-amber-200">
                <p className="font-semibold">
                  {solution?.safety_notice || 'Unknown or uncertain insect detected. Chemical treatment is not recommended without further identification.'}
                </p>
                <ul className="list-disc pl-5 space-y-1 text-xs text-slate-700 dark:text-slate-300">
                  <li>Do <strong>not</strong> spray broad-spectrum pesticides — this insect may be a beneficial pollinator or predator.</li>
                  <li>Retake a sharper close-up photo in natural daylight if blurry or dark.</li>
                  <li>Click <strong>Request Expert Review</strong> below to get a verified identification and solution from an agricultural officer.</li>
                </ul>
              </div>
            )}
          </div>

          {/* Action Buttons */}
          <div className="flex flex-wrap gap-3">
            <button
              onClick={() => navigate('/dashboard/library')}
              className="inline-flex items-center gap-2 rounded-xl border border-emerald-200 bg-white px-4 py-2 text-sm font-semibold hover:bg-emerald-50 dark:border-slate-700 dark:bg-slate-900"
            >
              <BookOpen className="h-4 w-4" /> View Pest Details
            </button>
            <button
              onClick={() => navigate('/dashboard/treatments', { state: { session: active } })}
              className="inline-flex items-center gap-2 rounded-xl border border-emerald-200 bg-white px-4 py-2 text-sm font-semibold hover:bg-emerald-50 dark:border-slate-700 dark:bg-slate-900"
            >
              <FlaskConical className="h-4 w-4" /> View Management Solutions
            </button>
            <button
              onClick={() => navigate('/dashboard/assistant', { state: { sessionId: active.id } })}
              className="inline-flex items-center gap-2 rounded-xl border border-emerald-200 bg-white px-4 py-2 text-sm font-semibold hover:bg-emerald-50 dark:border-slate-700 dark:bg-slate-900"
            >
              <Bot className="h-4 w-4" /> Ask AI Assistant
            </button>
            <button
              onClick={() => downloadReport(active.id)}
              className="inline-flex items-center gap-2 rounded-xl bg-[#166534] px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-800"
            >
              <Download className="h-4 w-4" /> Download Report
            </button>
            <button
              onClick={() => requestExpert(active.id)}
              className="inline-flex items-center gap-2 rounded-xl bg-amber-500 px-4 py-2 text-sm font-semibold text-white hover:bg-amber-600"
            >
              <UserCheck className="h-4 w-4" /> Request Expert Review
            </button>
            <button
              onClick={() => {
                setResults([]);
                setFiles([]);
              }}
              className="inline-flex items-center gap-2 rounded-xl border px-4 py-2 text-sm font-semibold hover:bg-slate-100 dark:border-slate-700"
            >
              <RotateCcw className="h-4 w-4" /> Scan Another Image
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
