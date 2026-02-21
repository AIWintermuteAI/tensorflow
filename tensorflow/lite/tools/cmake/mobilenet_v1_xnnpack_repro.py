#!/usr/bin/env python3
"""Repro harness for MobileNetV1 XNNPACK output mismatches."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def _np():
  import numpy as np
  return np


def generate_mobilenet_tflite(output_model: Path, int8: bool) -> None:
  try:
    import tensorflow as tf
  except ImportError as exc:
    raise RuntimeError("TensorFlow is required to generate the model.") from exc

  np = _np()
  model = tf.keras.applications.MobileNet(
      include_top=False,
      weights="imagenet",
      input_shape=(224, 224, 3),
      pooling=None,
      classifier_activation=None,
  )
  converter = tf.lite.TFLiteConverter.from_keras_model(model)
  if int8:
    converter.optimizations = [tf.lite.Optimize.DEFAULT]

    def representative_dataset():
      rng = np.random.default_rng(1234)
      for _ in range(100):
        sample = rng.uniform(0.0, 255.0, size=(1, 224, 224, 3)).astype(np.float32)
        sample = tf.keras.applications.mobilenet.preprocess_input(sample)
        yield [sample]

    converter.representative_dataset = representative_dataset
    converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    converter.inference_input_type = tf.int8
    converter.inference_output_type = tf.int8

  output_model.parent.mkdir(parents=True, exist_ok=True)
  output_model.write_bytes(converter.convert())


def run_inference(python_exe: str, model_path: Path, input_npy_path: Path, enable_xnnpack: bool):
  np = _np()
  runner = r'''
import json
import numpy as np
import os
from tflite_runtime.interpreter import Interpreter

interp = Interpreter(model_path=os.environ["MODEL_PATH"], num_threads=1)
interp.allocate_tensors()
input_details = interp.get_input_details()[0]
output_details = interp.get_output_details()[0]
x = np.load(os.environ["INPUT_PATH"]).astype(input_details["dtype"], copy=False)
interp.set_tensor(input_details["index"], x)
interp.invoke()
out = interp.get_tensor(output_details["index"])
np.save(os.environ["OUTPUT_PATH"], out)
print(json.dumps({"shape": out.shape, "dtype": str(out.dtype)}))
'''
  env = os.environ.copy()
  env["TFLITE_ENABLE_XNNPACK"] = "1" if enable_xnnpack else "0"
  env["MODEL_PATH"] = str(model_path)
  env["INPUT_PATH"] = str(input_npy_path)
  with tempfile.TemporaryDirectory() as tmp_dir:
    output_path = Path(tmp_dir) / "output.npy"
    env["OUTPUT_PATH"] = str(output_path)
    subprocess.check_call([python_exe, "-c", runner], env=env)
    return np.load(output_path)


def compare_arrays(a, b, max_examples: int) -> dict[str, object]:
  np = _np()
  mism = np.argwhere(a != b)
  result: dict[str, object] = {
      "mismatch_count": int(mism.shape[0]),
      "total_elements": int(a.size),
      "mismatch_percentage": float(mism.shape[0] * 100.0 / a.size),
      "examples": [],
  }
  for idx in mism[:max_examples]:
    i = tuple(int(v) for v in idx)
    result["examples"].append({"index": i, "a": int(a[i]), "b": int(b[i])})
  return result


def parse_args() -> argparse.Namespace:
  p = argparse.ArgumentParser(description=__doc__)
  s = p.add_subparsers(dest="cmd", required=True)
  g = s.add_parser("generate-model")
  g.add_argument("--output-model", required=True)
  g.add_argument("--int8", action="store_true")

  c = s.add_parser("compare")
  c.add_argument("--python-a", required=True)
  c.add_argument("--python-b", required=True)
  c.add_argument("--model", required=True)
  c.add_argument("--input", default=None)
  c.add_argument("--seed", type=int, default=1234)
  c.add_argument("--output-json", default=None)
  c.add_argument("--max-examples", type=int, default=10)
  c.add_argument("--disable-xnnpack", action="store_true")
  return p.parse_args()


def main() -> int:
  args = parse_args()
  if args.cmd == "generate-model":
    generate_mobilenet_tflite(Path(args.output_model), int8=args.int8)
    print(f"Saved model to {args.output_model}")
    return 0

  np = _np()
  model_path = Path(args.model)
  remove_input = False
  if args.input:
    input_path = Path(args.input)
  else:
    x = np.random.default_rng(args.seed).integers(-128, 127, size=(1, 224, 224, 3), dtype=np.int8)
    with tempfile.NamedTemporaryFile(suffix=".npy", delete=False) as tmp:
      np.save(tmp.name, x)
      input_path = Path(tmp.name)
      remove_input = True

  try:
    xnnpack = not args.disable_xnnpack
    out_a = run_inference(args.python_a, model_path, input_path, xnnpack)
    out_b = run_inference(args.python_b, model_path, input_path, xnnpack)
    summary = compare_arrays(out_a, out_b, args.max_examples)
    summary["xnnpack_enabled"] = xnnpack
    print(json.dumps(summary, indent=2))
    if args.output_json:
      Path(args.output_json).write_text(json.dumps(summary, indent=2) + "\n")
    return 1 if summary["mismatch_count"] else 0
  finally:
    if remove_input and input_path.exists():
      input_path.unlink()


if __name__ == "__main__":
  sys.exit(main())
