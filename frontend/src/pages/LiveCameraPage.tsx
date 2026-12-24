import React, { useEffect, useRef, useState } from 'react';
import { Camera, StopCircle, ScanSearch } from 'lucide-react';
import { api } from '../services/api';
import { DetectionSession } from '../types';
import { useToast } from '../components/ToastProvider';

export const LiveCameraPage: React.FC = () => {
  const { showToast } = useToast();
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [streaming, setStreaming] = useState(false);
  const [result, setResult] = useState<DetectionSession | null>(null);
  const [busy, setBusy] = useState(false);

  const startCamera = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        setStreaming(true);
      }
    } catch {
      showToast('Camera permission denied or unavailable', 'error');
    }
  };

  const stopCamera = () => {
    const stream = videoRef.current?.srcObject as MediaStream | null;
    stream?.getTracks().forEach((t) => t.stop());
    setStreaming(false);
  };

  useEffect(() => () => stopCamera(), []);

  const captureAndDetect = async () => {
    if (!videoRef.current || !canvasRef.current) return;
    setBusy(true);
    const canvas = canvasRef.current;
    canvas.width = videoRef.current.videoWidth || 640;
    canvas.height = videoRef.current.videoHeight || 480;
    canvas.getContext('2d')?.drawImage(videoRef.current, 0, 0);
    canvas.toBlob(async (blob) => {
      if (!blob) return;
      const fd = new FormData();
      fd.append('file', blob, 'webcam_capture.jpg');
      try {
        const { data } = await api.post('/detect/image', fd);
        setResult(data);
        showToast(`Frame analyzed: ${data.decision_state}`);
      } catch {
        showToast('Detection failed', 'error');
      } finally {
        setBusy(false);
      }
    }, 'image/jpeg');
  };

  return (
    <div className="grid gap-6 lg:grid-cols-2">
      <div className="rounded-2xl border border-emerald-100 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
        <video ref={videoRef} autoPlay playsInline className="w-full rounded-xl bg-slate-950 aspect-video object-cover" />
        <canvas ref={canvasRef} className="hidden" />
        <div className="mt-4 flex flex-wrap gap-3">
          {!streaming ? (
            <button onClick={startCamera} className="inline-flex items-center gap-2 rounded-xl bg-[#166534] px-4 py-2 text-sm font-semibold text-white">
              <Camera className="h-4 w-4" /> Start Live Camera
            </button>
          ) : (
            <>
              <button onClick={captureAndDetect} disabled={busy} className="inline-flex items-center gap-2 rounded-xl bg-[#166534] px-4 py-2 text-sm font-semibold text-white">
                <ScanSearch className="h-4 w-4" /> {busy ? 'Analyzing...' : 'Capture & Detect'}
              </button>
              <button onClick={stopCamera} className="inline-flex items-center gap-2 rounded-xl bg-red-600 px-4 py-2 text-sm font-semibold text-white">
                <StopCircle className="h-4 w-4" /> Stop Camera
              </button>
            </>
          )}
        </div>
      </div>

      <div className="rounded-2xl border border-emerald-100 bg-white p-5 dark:border-slate-800 dark:bg-slate-900">
        <h2 className="text-sm font-bold">Live Frame Analysis</h2>
        {result ? (
          <div className="mt-4 space-y-3">
            <img src={result.annotated_image_url || result.original_image_url} alt="Live detection" className="w-full rounded-xl max-h-64 object-contain bg-slate-50" />
            <p className="text-sm font-semibold">Decision: {result.decision_state}</p>
            <p className="text-xs text-slate-600 dark:text-slate-300">{result.explanation}</p>
          </div>
        ) : (
          <p className="mt-6 text-sm text-slate-400">Start camera and capture a frame to run unknown-aware detection.</p>
        )}
      </div>
    </div>
  );
};
