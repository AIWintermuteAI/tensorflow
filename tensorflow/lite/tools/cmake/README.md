# Build TensorFlow Lite with CMake

Please refer [../../g3doc/guide/build_cmake.md](../../g3doc/guide/build_cmake.md)

## XNNPACK mismatch debugging

When debugging output drift across TensorFlow commits, you can pin the XNNPACK
revision used by CMake builds:

```bash
cmake -S tensorflow/lite -B build \
  -DTFLITE_XNNPACK_GIT_TAG=<xnnpack_git_sha>
```

For repeated commit testing, use
`tensorflow/lite/tools/cmake/xnnpack_bisect.py`.
The script performs a binary search over XNNPACK commits and executes your
build + validation command at each step with `TFLITE_XNNPACK_GIT_TAG`
injected.

Example:

```bash
python3 tensorflow/lite/tools/cmake/xnnpack_bisect.py \
  --good <known_good_xnnpack_sha> \
  --bad <known_bad_xnnpack_sha> \
  --cwd /path/to/your/test/project \
  --command "./build_and_validate_tflite_runtime.sh"
```

Your command must exit `0` for good behavior and non-zero for bad behavior.

## MobileNetV1 repro harness

Use `tensorflow/lite/tools/cmake/mobilenet_v1_xnnpack_repro.py` to:
1. generate a Keras pretrained MobileNetV1 feature extractor `.tflite`, and
2. compare model outputs across two `tflite_runtime` Python environments.

Generate an int8 feature extractor model:

```bash
python3 tensorflow/lite/tools/cmake/mobilenet_v1_xnnpack_repro.py generate-model \
  --output-model /tmp/mobilenet_v1_feature_int8.tflite \
  --int8
```

Compare two wheel environments (XNNPACK enabled):

```bash
python3 tensorflow/lite/tools/cmake/mobilenet_v1_xnnpack_repro.py compare \
  --python-a /path/to/env_a/bin/python \
  --python-b /path/to/env_b/bin/python \
  --model /tmp/mobilenet_v1_feature_int8.tflite
```

Run the same comparison with XNNPACK disabled:

```bash
python3 tensorflow/lite/tools/cmake/mobilenet_v1_xnnpack_repro.py compare \
  --python-a /path/to/env_a/bin/python \
  --python-b /path/to/env_b/bin/python \
  --model /tmp/mobilenet_v1_feature_int8.tflite \
  --disable-xnnpack
```
