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

const UI_LANG_LABELS = {
  en: {
    heading: 'Detected Issue & Recommended Solution',
    selectLang: 'Language:',
    detailsTitle: 'Full Pest Details',
    preventive: 'Preventive Measures',
    biological: 'Biological Control (Recommended First)',
    cultural: 'Cultural Control',
    mechanical: 'Mechanical Control',
    bioIpm: 'Biological & IPM Solution',
    chemSpray: 'Chemical Spray (Last Resort)',
    advantages: 'Advantages',
    disadvantages: 'Disadvantages',
    chemStatus: 'Chemical Spray Status',
    download: 'Download Report',
  },
  hi: {
    heading: 'पहचाने गए कीट / रोग एवं समाधान',
    selectLang: 'भाषा:',
    detailsTitle: 'कीट की पूरी जानकारी',
    preventive: 'रोकथाम के उपाय',
    biological: 'जैविक नियंत्रण (प्रथम प्राथमिकता)',
    cultural: 'कृषिगत नियंत्रण',
    mechanical: 'यांत्रिक नियंत्रण',
    bioIpm: 'जैविक एवं IPM समाधान',
    chemSpray: 'रासायनिक छिड़काव (अंतिम विकल्प)',
    advantages: 'लाभ',
    disadvantages: 'हानियाँ',
    chemStatus: 'रासायनिक छिड़काव सुरक्षा स्थिति',
    download: 'रिपोर्ट डाउनलोड करें',
  },
  te: {
    heading: 'గుర్తించిన పురుగు / తెగులు & పరిష్కారం',
    selectLang: 'భాష:',
    detailsTitle: 'పురుగు పూర్తి వివరాలు',
    preventive: 'నివారణ చర్యలు',
    biological: 'జీవ నియంత్రణ (మొదటి ప్రాధాన్యత)',
    cultural: 'వ్యవసాయ పద్ధతులు',
    mechanical: 'యాంత్రిక నియంత్రణ',
    bioIpm: 'జీవ & IPM పరిష్కారం',
    chemSpray: 'రసాయన స్ప్రే (చివరి ప్రత్యామ్నాయం)',
    advantages: 'ప్రయోజనాలు',
    disadvantages: 'నష్టాలు',
    chemStatus: 'రసాయన స్ప్రే భద్రతా స్థితి',
    download: 'రిపోర్ట్ డౌన్‌లోడ్',
  },
} as const;

export const DetectPestPage: React.FC = () => {
  const { showToast } = useToast();
  const navigate = useNavigate();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [files, setFiles] = useState<File[]>([]);
  const [cropType, setCropType] = useState('');
  const [customCrop, setCustomCrop] = useState('');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState<DetectionSession[]>([]);
  const [activeIdx, setActiveIdx] = useState(0);
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const [solution, setSolution] = useState<any>(null);
  const [solutionLoading, setSolutionLoading] = useState(false);
  const [reportLang, setReportLang] = useState<'en' | 'hi' | 'te'>('en');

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
        farmer_notes: 'Requested review from detection screen',
        crop_type: (cropType === 'Other / Custom Crop' ? customCrop.trim() : cropType) || undefined,
      });
      showToast('Expert consultation request submitted!');
    } catch {
      showToast('Failed to submit expert request', 'error');
    }
  };

  const downloadReport = async (sessionId: number) => {
    const res = await api.get(`/reports/detection/${sessionId}?lang=${reportLang}`, { responseType: 'blob' });
    const url = URL.createObjectURL(res.data);
    const a = document.createElement('a');
    a.href = url;
    a.download = `AgroShield_Detection_Report_${sessionId}_${reportLang}.pdf`;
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
            <h2 className="text-sm font-bold">Select Crop Type</h2>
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

          {/* Language Bar (Only English, Hindi, Telugu) — shown immediately after Analyze */}
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-emerald-200 bg-white px-4 py-3 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs font-bold uppercase text-slate-500">{UI_LANG_LABELS[reportLang].selectLang}</span>
              {([
                { code: 'en', label: 'English' },
                { code: 'hi', label: 'हिन्दी (Hindi)' },
                { code: 'te', label: 'తెలుగు (Telugu)' },
              ] as const).map((opt) => (
                <button
                  key={opt.code}
                  type="button"
                  onClick={() => setReportLang(opt.code)}
                  className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                    reportLang === opt.code
                      ? 'bg-[#166534] text-white shadow-sm'
                      : 'border border-slate-200 bg-slate-50 text-slate-700 hover:bg-emerald-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200'
                  }`}
                >
                  {opt.label}
                </button>
              ))}
            </div>
            <button
              onClick={() => downloadReport(active.id)}
              className="inline-flex items-center gap-2 rounded-lg bg-[#166534] px-4 py-1.5 text-xs font-semibold text-white hover:bg-emerald-800"
            >
              <Download className="h-3.5 w-3.5" /> {UI_LANG_LABELS[reportLang].download}
            </button>
          </div>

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
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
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

          {/* Damage / Severity Estimation & Image Quality Card */}
          {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
          {((active as any).severity || (active as any).image_quality) && (
            <div className="grid gap-4 md:grid-cols-2">
              {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
              {(active as any).severity && (
                <div className="rounded-2xl border border-emerald-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
                  <div className="flex items-center justify-between">
                    <p className="text-xs font-bold uppercase text-slate-500">Estimated Damage / Severity Level</p>
                    <span
                      className={`rounded-full px-3 py-0.5 text-xs font-bold ${
                        // eslint-disable-next-line @typescript-eslint/no-explicit-any
                        (active as any).severity.level === 'HIGH'
                          ? 'bg-red-100 text-red-700'
                          : // eslint-disable-next-line @typescript-eslint/no-explicit-any
                          (active as any).severity.level === 'MEDIUM'
                          ? 'bg-amber-100 text-amber-800'
                          : 'bg-emerald-100 text-emerald-800'
                      }`}
                    >
                      {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
                      {(active as any).severity.level}
                    </span>
                  </div>
                  <p className="mt-2 text-sm">
                    {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
                    <strong>Coverage:</strong> {(active as any).severity.relative_area_pct}% of image area ({(active as any).severity.insect_count} insect(s))
                  </p>
                  {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
                  <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">{(active as any).severity.basis}</p>
                  {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
                  <p className="mt-1 text-[11px] italic text-slate-400">{(active as any).severity.disclaimer}</p>
                </div>
              )}

              {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
              {(active as any).image_quality && (
                <div className="rounded-2xl border border-emerald-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900">
                  <div className="flex items-center justify-between">
                    <p className="text-xs font-bold uppercase text-slate-500">Image Quality (OpenCV Laplacian)</p>
                    <span className="rounded-full bg-blue-100 px-3 py-0.5 text-xs font-bold text-blue-800">
                      {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
                      {(active as any).image_quality.quality_status}
                    </span>
                  </div>
                  <p className="mt-2 text-sm">
                    {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
                    <strong>Sharpness Score:</strong> {(active as any).image_quality.blur_score}
                  </p>
                  {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
                  <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">
                    {/* eslint-disable-next-line @typescript-eslint/no-explicit-any */}
                    {(active as any).image_quality.warning || 'Image sharpness is acceptable for analysis.'}
                  </p>
                </div>
              )}
            </div>
          )}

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
              {UI_LANG_LABELS[reportLang].heading}
            </h2>

            {solutionLoading ? (
              <p className="mt-3 text-sm text-slate-500">Loading verified solution...</p>
            ) : active.decision_state === 'no_insect_detected' ? (
              <div className="mt-3 space-y-2 text-sm text-slate-700 dark:text-slate-300">
                <p className="font-semibold">No pest or insect detected in this image.</p>
                <p>If your crop leaves show spots, yellowing, or wilting, upload a closer well-lit photo of the affected leaf or insect, or describe the symptoms to AgroBot.</p>
              </div>
            ) : solution?.ipm_recommendations ? (
              <div className="mt-3 space-y-4 text-sm">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="font-bold text-base">
                      {solution.ipm_recommendations.pest_common_name}{' '}
                      <span className="text-xs font-normal italic text-slate-500">
                        ({solution.ipm_recommendations.scientific_name})
                      </span>
                    </p>
                    {solution.ipm_recommendations.is_uncertain_candidate && (
                      <span className="rounded-full bg-amber-100 px-2.5 py-0.5 text-[11px] font-semibold text-amber-800">
                        Closest Match — Confirm Identification
                      </span>
                    )}
                  </div>
                  {solution.ipm_recommendations.affected_crops?.length > 0 && (
                    <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">
                      <strong>Affected Crops:</strong> {solution.ipm_recommendations.affected_crops.join(', ')}
                    </p>
                  )}
                </div>

                {/* Full Pest Details */}
                <div className="grid gap-3 rounded-xl border border-slate-200 bg-slate-50 p-3.5 text-xs md:grid-cols-2 dark:border-slate-700 dark:bg-slate-800/60">
                  {solution.ipm_recommendations.identification_characteristics && (
                    <p><strong>Identification:</strong> {solution.ipm_recommendations.identification_characteristics}</p>
                  )}
                  {solution.ipm_recommendations.life_cycle && (
                    <p><strong>Life Cycle:</strong> {solution.ipm_recommendations.life_cycle}</p>
                  )}
                  {solution.ipm_recommendations.typical_damage && (
                    <p><strong>Typical Damage:</strong> {solution.ipm_recommendations.typical_damage}</p>
                  )}
                  {solution.ipm_recommendations.symptoms && (
                    <p><strong>Symptoms:</strong> {solution.ipm_recommendations.symptoms}</p>
                  )}
                  {solution.ipm_recommendations.monitoring_techniques && (
                    <p><strong>Monitoring:</strong> {solution.ipm_recommendations.monitoring_techniques}</p>
                  )}
                  {solution.ipm_recommendations.economic_threshold && (
                    <p><strong>Economic Threshold (ETL):</strong> {solution.ipm_recommendations.economic_threshold}</p>
                  )}
                </div>

                {/* IPM Solutions */}
                <div className="grid gap-3 md:grid-cols-2">
                  <div className="rounded-xl bg-emerald-50 p-3 dark:bg-emerald-950/30">
                    <p className="text-xs font-bold uppercase text-[#166534] dark:text-emerald-300">{UI_LANG_LABELS[reportLang].preventive}</p>
                    <ul className="mt-1 list-disc pl-4 space-y-0.5 text-xs">
                      {(solution.ipm_recommendations.preventive_measures || []).map((item: string) => (
                        <li key={item}>{item}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-xl bg-emerald-50 p-3 dark:bg-emerald-950/30">
                    <p className="text-xs font-bold uppercase text-[#166534] dark:text-emerald-300">{UI_LANG_LABELS[reportLang].biological}</p>
                    <ul className="mt-1 list-disc pl-4 space-y-0.5 text-xs">
                      {(solution.ipm_recommendations.biological_control || []).map((item: string) => (
                        <li key={item}>{item}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800">
                    <p className="text-xs font-bold uppercase text-slate-600 dark:text-slate-300">{UI_LANG_LABELS[reportLang].cultural}</p>
                    <ul className="mt-1 list-disc pl-4 space-y-0.5 text-xs">
                      {(solution.ipm_recommendations.cultural_control || []).map((item: string) => (
                        <li key={item}>{item}</li>
                      ))}
                    </ul>
                  </div>
                  <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800">
                    <p className="text-xs font-bold uppercase text-slate-600 dark:text-slate-300">{UI_LANG_LABELS[reportLang].mechanical}</p>
                    <ul className="mt-1 list-disc pl-4 space-y-0.5 text-xs">
                      {(solution.ipm_recommendations.mechanical_control || []).map((item: string) => (
                        <li key={item}>{item}</li>
                      ))}
                    </ul>
                  </div>
                </div>

                {/* Advantages & Disadvantages Comparison */}
                {solution.ipm_recommendations.advantages_disadvantages && (
                  <div className="grid gap-3 md:grid-cols-2">
                    <div className="rounded-xl border border-emerald-200 bg-white p-3.5 text-xs dark:border-emerald-900 dark:bg-slate-900">
                      <p className="font-bold text-[#166534] dark:text-emerald-400">Biological &amp; IPM Solution</p>
                      <p className="mt-2 font-semibold text-emerald-700 dark:text-emerald-300">Advantages:</p>
                      <ul className="list-disc pl-4 space-y-0.5 mt-0.5">
                        {(solution.ipm_recommendations.advantages_disadvantages.biological_ipm?.advantages || []).map((a: string) => (
                          <li key={a}>{a}</li>
                        ))}
                      </ul>
                      <p className="mt-2 font-semibold text-amber-700 dark:text-amber-300">Disadvantages:</p>
                      <ul className="list-disc pl-4 space-y-0.5 mt-0.5">
                        {(solution.ipm_recommendations.advantages_disadvantages.biological_ipm?.disadvantages || []).map((d: string) => (
                          <li key={d}>{d}</li>
                        ))}
                      </ul>
                    </div>

                    <div className="rounded-xl border border-amber-200 bg-white p-3.5 text-xs dark:border-amber-900 dark:bg-slate-900">
                      <p className="font-bold text-amber-700 dark:text-amber-400">Chemical Spray (Last Resort)</p>
                      <p className="mt-2 font-semibold text-emerald-700 dark:text-emerald-300">Advantages:</p>
                      <ul className="list-disc pl-4 space-y-0.5 mt-0.5">
                        {(solution.ipm_recommendations.advantages_disadvantages.chemical_spray?.advantages || []).map((a: string) => (
                          <li key={a}>{a}</li>
                        ))}
                      </ul>
                      <p className="mt-2 font-semibold text-red-600 dark:text-red-400">Disadvantages:</p>
                      <ul className="list-disc pl-4 space-y-0.5 mt-0.5">
                        {(solution.ipm_recommendations.advantages_disadvantages.chemical_spray?.disadvantages || []).map((d: string) => (
                          <li key={d}>{d}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                )}

                {/* Chemical Spray Safety Gate */}
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs text-amber-900 dark:border-amber-900 dark:bg-amber-950/30 dark:text-amber-200">
                  <p><strong>Chemical Spray Status:</strong> {solution.chemical_allowed ? 'Verified CIB&RC products eligible (use only above ETL).' : 'Locked — requires confirmed identification & CIB&RC label verification.'}</p>
                  <p className="mt-1">{solution.safety_notice}</p>
                  {solution.ipm_recommendations.chemical_control_notes && (
                    <p className="mt-1 italic">{solution.ipm_recommendations.chemical_control_notes}</p>
                  )}
                </div>

                <p className="text-[11px] text-slate-500">
                  Source: {solution.ipm_recommendations.source_reference}
                </p>
              </div>
            ) : (
              <div className="mt-3 space-y-4 text-sm">
                <div className="rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs text-amber-900 dark:border-amber-900 dark:bg-amber-950/30 dark:text-amber-200">
                  <p className="font-semibold">
                    {solution?.safety_notice || 'Unknown or uncertain insect detected. Chemical treatment is not recommended without further identification.'}
                  </p>
                </div>

                {/* Safe Non-Chemical IPM Solutions & Suggestions */}
                <div className="grid gap-3 md:grid-cols-2">
                  <div className="rounded-xl bg-emerald-50 p-3 dark:bg-emerald-950/30">
                    <p className="text-xs font-bold uppercase text-[#166534] dark:text-emerald-300">{UI_LANG_LABELS[reportLang].preventive}</p>
                    <ul className="mt-1 list-disc pl-4 space-y-0.5 text-xs">
                      <li>Keep field bunds free of weed hosts</li>
                      <li>Install yellow/blue sticky traps or light traps for monitoring</li>
                      <li>Maintain balanced fertilizer and proper spacing</li>
                    </ul>
                  </div>
                  <div className="rounded-xl bg-emerald-50 p-3 dark:bg-emerald-950/30">
                    <p className="text-xs font-bold uppercase text-[#166534] dark:text-emerald-300">{UI_LANG_LABELS[reportLang].biological}</p>
                    <ul className="mt-1 list-disc pl-4 space-y-0.5 text-xs">
                      <li>Conserve beneficial predators (ladybirds, spiders, mirid bugs)</li>
                      <li>Protect honeybees — avoid broad-spectrum sprays until confirmed</li>
                    </ul>
                  </div>
                  <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800">
                    <p className="text-xs font-bold uppercase text-slate-600 dark:text-slate-300">{UI_LANG_LABELS[reportLang].cultural}</p>
                    <ul className="mt-1 list-disc pl-4 space-y-0.5 text-xs">
                      <li>Retake a sharper close-up photo in natural daylight</li>
                      <li>Scout undersides of leaves and stems early in the morning</li>
                    </ul>
                  </div>
                  <div className="rounded-xl bg-slate-50 p-3 dark:bg-slate-800">
                    <p className="text-xs font-bold uppercase text-slate-600 dark:text-slate-300">{UI_LANG_LABELS[reportLang].mechanical}</p>
                    <ul className="mt-1 list-disc pl-4 space-y-0.5 text-xs">
                      <li>Collect visible unknown specimens for expert inspection</li>
                      <li>Click <strong>Request Expert Review</strong> below for verified ID</li>
                    </ul>
                  </div>
                </div>

                {/* Advantages & Disadvantages Comparison */}
                <div className="grid gap-3 md:grid-cols-2">
                  <div className="rounded-xl border border-emerald-200 bg-white p-3.5 text-xs dark:border-emerald-900 dark:bg-slate-900">
                    <p className="font-bold text-[#166534] dark:text-emerald-400">{UI_LANG_LABELS[reportLang].bioIpm}</p>
                    <p className="mt-2 font-semibold text-emerald-700 dark:text-emerald-300">{UI_LANG_LABELS[reportLang].advantages}:</p>
                    <ul className="list-disc pl-4 space-y-0.5 mt-0.5">
                      <li>Protects beneficial pollinators (honeybees) and natural predators.</li>
                      <li>Zero chemical residue risk on crops, soil, or water.</li>
                      <li>Safe to apply immediately while awaiting expert confirmation.</li>
                    </ul>
                    <p className="mt-2 font-semibold text-amber-700 dark:text-amber-300">{UI_LANG_LABELS[reportLang].disadvantages}:</p>
                    <ul className="list-disc pl-4 space-y-0.5 mt-0.5">
                      <li>Slower knockdown than targeted chemical treatments.</li>
                      <li>Requires regular field scouting and photo monitoring.</li>
                    </ul>
                  </div>
                  <div className="rounded-xl border border-amber-200 bg-white p-3.5 text-xs dark:border-amber-900 dark:bg-slate-900">
                    <p className="font-bold text-amber-700 dark:text-amber-400">{UI_LANG_LABELS[reportLang].chemSpray}</p>
                    <p className="mt-2 font-semibold text-emerald-700 dark:text-emerald-300">{UI_LANG_LABELS[reportLang].advantages}:</p>
                    <ul className="list-disc pl-4 space-y-0.5 mt-0.5">
                      <li>Effective ONLY after exact pest species &amp; ETL are confirmed.</li>
                    </ul>
                    <p className="mt-2 font-semibold text-red-600 dark:text-red-400">{UI_LANG_LABELS[reportLang].disadvantages}:</p>
                    <ul className="list-disc pl-4 space-y-0.5 mt-0.5">
                      <li>Spraying blindly on unknown insects kills beneficial species.</li>
                      <li>Wastes money and accelerates pest resistance.</li>
                      <li>Creates unnecessary chemical residue and safety hazards.</li>
                    </ul>
                  </div>
                </div>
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
            <div className="inline-flex items-center gap-1.5 rounded-xl border border-emerald-200 bg-white p-1 dark:border-slate-700 dark:bg-slate-900">
              <select
                value={reportLang}
                onChange={(e) => setReportLang(e.target.value as 'en' | 'hi' | 'te')}
                aria-label="Report Language"
                className="rounded-lg bg-transparent px-2 py-1 text-xs font-semibold outline-none dark:text-slate-100"
              >
                <option value="en">English</option>
                <option value="hi">हिन्दी (Hindi)</option>
                <option value="te">తెలుగు (Telugu)</option>
              </select>
              <button
                onClick={() => downloadReport(active.id)}
                className="inline-flex items-center gap-2 rounded-lg bg-[#166534] px-3.5 py-1.5 text-sm font-semibold text-white hover:bg-emerald-800"
              >
                <Download className="h-4 w-4" /> Download Report
              </button>
            </div>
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
