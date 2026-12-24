"""Export trained YOLOv8n weights to ONNX / TFLite / TensorRT and benchmark latency."""
import argparse
import json
import time
from pathlib import Path
import numpy as np


def export_onnx(weights: Path) -> Path:
    from ultralytics import YOLO

    model = YOLO(str(weights))
    exported = model.export(format="onnx", imgsz=640, simplify=True)
    return Path(exported)


def benchmark_onnx(onnx_path: Path, runs: int = 20) -> dict:
    import onnxruntime as ort

    sess = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
    input_name = sess.get_inputs()[0].name
    dummy = np.random.randn(1, 3, 640, 640).astype(np.float32)

    latencies = []
    for _ in range(runs):
        t0 = time.perf_counter()
        sess.run(None, {input_name: dummy})
        latencies.append((time.perf_counter() - t0) * 1000.0)

    return {
        "format": "ONNX Runtime (CPU)",
        "size_mb": round(onnx_path.stat().st_size / (1024 * 1024), 2),
        "avg_latency_ms": round(float(np.mean(latencies)), 2),
        "p95_latency_ms": round(float(np.percentile(latencies, 95)), 2),
        "fps": round(1000.0 / float(np.mean(latencies)), 2),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--output-json", type=Path, default=Path("machine_learning/results/edge_benchmarks.json"))
    args = parser.parse_args()
    onnx_file = export_onnx(args.weights)
    metrics = benchmark_onnx(onnx_file)
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(json.dumps({"status": "Evaluated", "models": [metrics]}, indent=2))
    print("Benchmark saved:", metrics)
