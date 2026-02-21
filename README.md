export TF_PYTHON_VERSION=3.10
PYTHON=python3 tensorflow/lite/tools/pip_package/build_pip_package_with_bazel.sh
PYTHON=python3 tensorflow/lite/tools/pip_package/build_pip_package_with_cmake.sh
pip3 install --force-reinstall --no-deps /tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/dist/tflite_runtime*.whl
python3 tflite_run.py --model_path model.lite --output_name tflite219
python3 tflite_compare.py --files tflite216.npy tflite219-.npy

XNNPACK bisect repro
--------------------
1) Create a baseline output from a known-good commit:
  git checkout <good_commit>
  tools/xnnpack_bisect.sh --model model.lite --baseline ./baseline.npy --make_baseline --xnnpack auto --num_threads 1

2) Start a bisect and run the script on each commit:
  git bisect start <bad_commit> <good_commit>
  git bisect run tools/xnnpack_bisect.sh --model model.lite --baseline ./baseline.npy --xnnpack auto --num_threads 1

Notes:
- Use --input <path> to provide a fixed input .npy.
- Use --xnnpack off to confirm the mismatch disappears.
- The script uses tflite_run.py and tflite_compare.py with strict mismatch checking.
- Use --xnnpack_tag <hash> to bisect XNNPACK commits between the two TF pins.

XNNPACK-only bisect
-------------------
TF good commit (258b6d8ea11) pins XNNPACK: b66e1d7bf428c61e8d454e3f90c50b88d688c3f5
TF bad  commit (e519e6987ac) pins XNNPACK: 69149ecd8f06bf11fa126bf3bf83a27afcda920a

1) Generate the baseline from the good TF commit:
  git checkout 258b6d8ea11
  tools/xnnpack_bisect.sh --model model.lite --baseline ./baseline.npy --make_baseline --xnnpack auto --num_threads 1

2) Switch back to the bad TF commit for the XNNPACK bisect harness:
  git checkout e519e6987ac

3) Run the XNNPACK bisect between the two pinned commits:
  tools/xnnpack_repo_bisect.sh \
    --good b66e1d7bf428c61e8d454e3f90c50b88d688c3f5 \
    --bad  69149ecd8f06bf11fa126bf3bf83a27afcda920a \
    --model model.lite \
    --baseline ./baseline.npy \
    --xnnpack auto \
    --num_threads 1

flawed cmake no native --->  -DEIGEN_MPL2_ONLY -DNOMINMAX=1 -DPTHREADPOOL_NO_DEPRECATED_API=1 -DXNN_ENABLE_ARM_BF16=0 -DXNN_ENABLE_ARM_DOTPROD=0 -DXNN_ENABLE_ARM_FP16_SCALAR=0 -DXNN_ENABLE_ARM_FP16_VECTOR=0 -DXNN_ENABLE_ARM_I8MM=0 -DXNN_ENABLE_ARM_SME2=0 -DXNN_ENABLE_ARM_SME=0 -DXNN_ENABLE_ASSEMBLY=1 -DXNN_ENABLE_AVX256SKX=1 -DXNN_ENABLE_AVX256VNNI=1 -DXNN_ENABLE_AVX256VNNIGFNI=1 -DXNN_ENABLE_AVX512AMX=0 -DXNN_ENABLE_AVX512BF16=0 -DXNN_ENABLE_AVX512F=1 -DXNN_ENABLE_AVX512FP16=0 -DXNN_ENABLE_AVX512SKX=1 -DXNN_ENABLE_AVX512VBMI=1 -DXNN_ENABLE_AVX512VNNI=1 -DXNN_ENABLE_AVX512VNNIGFNI=1 -DXNN_ENABLE_AVXVNNI=1 -DXNN_ENABLE_AVXVNNIINT8=0 -DXNN_ENABLE_CPUINFO=1 -DXNN_ENABLE_DWCONV_MULTIPASS=0 -DXNN_ENABLE_GEMM_M_SPECIALIZATION=1 -DXNN_ENABLE_HVX=1 -DXNN_ENABLE_KLEIDIAI=0 -DXNN_ENABLE_MEMOPT=1 -DXNN_ENABLE_RISCV_VECTOR=1 -DXNN_ENABLE_SPARSE=1 -DXNN_ENABLE_VSX=1 -DXNN_LOG_LEVEL=0

/usr/bin/c++ -DCPUINFO_SUPPORTED_PLATFORM=1 -DEIGEN_MPL2_ONLY -DNOMINMAX=1 -DPTHREADPOOL_NO_DEPRECATED_API=1 -DXNN_LOG_LEVEL=0 -I/tensorflow/third_party/xla/third_party/tsl -I/tensorflow/third_party/xla -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/pthreadpool-source/include -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/FP16-source/include -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/xnnpack/include -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/cpuinfo -I/tensorflow -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/eigen -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/abseil-cpp -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/farmhash/src -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/flatbuffers/include -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/gemmlowp -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/ml_dtypes -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/ml_dtypes/ml_dtypes -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/ruy -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/cpuinfo/include -I/tensorflow/tensorflow/lite/tools/pip_package/gen/tflite_pip/python3/cmake_build/neon2sse -I/usr/include/python3.10 -I/usr/local/lib/python3.10/dist-packages/pybind11/include -I/usr/local/lib/python3.10/dist-packages/numpy/core/include -O3 -DNDEBUG -std=gnu++20 -fPIC -DEIGEN_NEON_GEBP_NR=4 -DTFLITE_KERNEL_USE_XNNPACK -DTFLITE_BUILD_WITH_XNNPACK_DELEGATE -DXNNPACK_DELEGATE_ENABLE_QS8 -DXNNPACK_DELEGATE_ENABLE_QU8 -DXNNPACK_DELEGATE_USE_LATEST_OPS -DXNNPACK_DELEGATE_ENABLE_SUBGRAPH_RESHAPING -DTFL_STATIC_LIBRARY_BUILD -pthread -MD -MT CMakeFiles/tensorflow-lite.dir/kernels/var_handle.cc.o -MF CMakeFiles/tensorflow-lite.dir/kernels/var_handle.cc.o.d -o CMakeFiles/tensorflow-lite.dir/kernels/var_handle.cc.o -c /tensorflow/tensorflow/lite/kernels/var_handle.cc

bazel no native
/usr/lib/llvm-18/bin/clang -U_FORTIFY_SOURCE -fstack-protector -Wall -Wthread-safety -Wself-assign -Wunused-but-set-parameter -Wno-free-nonheap-object -fcolor-diagnostics -fno-omit-frame-pointer -g0 -O2 '-D_FORTIFY_SOURCE=1' -DNDEBUG -ffunction-sections -fdata-sections -MD -MF bazel-out/k8-opt/bin/external/XNNPACK/_objs/scalar_prod_microkernels/qu8-vadd-minmax-scalar-u1.pic.d '-frandom-seed=bazel-out/k8-opt/bin/external/XNNPACK/_objs/scalar_prod_microkernels/qu8-vadd-minmax-scalar-u1.pic.o' -fPIC -DPTHREADPOOL_NO_DEPRECATED_API '-DXNN_LOG_LEVEL=0' '-DXNN_ENABLE_CPUINFO=1' '-DXNN_ENABLE_MEMOPT=1' '-DXNN_ENABLE_DWCONV_MULTIPASS=1' '-DXNN_ENABLE_GEMM_M_SPECIALIZATION=1' '-DXNN_ENABLE_SPARSE=1' '-DXNN_ENABLE_ASSEMBLY=1' '-DXNN_ENABLE_ARM_FP16_SCALAR=0' '-DXNN_ENABLE_ARM_FP16_VECTOR=0' '-DXNN_ENABLE_ARM_BF16=0' '-DXNN_ENABLE_ARM_DOTPROD=0' '-DXNN_ENABLE_ARM_I8MM=0' '-DXNN_ENABLE_RISCV_FP16_VECTOR=0' '-DXNN_ENABLE_AVX512AMX=1' '-DXNN_ENABLE_AVX512FP16=1' '-DXNN_ENABLE_AVX512BF16=1' '-DXNN_ENABLE_AVXVNNI=1' '-DXNN_ENABLE_AVXVNNIINT8=1' '-DXNN_ENABLE_AVX512F=1' '-DXNN_ENABLE_AVX256SKX=1' '-DXNN_ENABLE_AVX256VNNI=1' '-DXNN_ENABLE_AVX256VNNIGFNI=1' '-DXNN_ENABLE_AVX512SKX=1' '-DXNN_ENABLE_AVX512VBMI=1' '-DXNN_ENABLE_AVX512VNNI=1' '-DXNN_ENABLE_AVX512VNNIGFNI=1' '-DXNN_ENABLE_HVX=0' '-DXNN_ENABLE_KLEIDIAI=0' '-DXNN_ENABLE_SRM_SME=0' '-DXNN_ENABLE_ARM_SME2=0' '-DXNN_ENABLE_WASM_REVECTORIZE=0' '-DBAZEL_CURRENT_REPOSITORY="XNNPACK"' -iquote external/XNNPACK -iquote bazel-out/k8-opt/bin/external/XNNPACK -iquote external/pthreadpool -iquote bazel-out/k8-opt/bin/external/pthreadpool -iquote external/FXdiv -iquote bazel-out/k8-opt/bin/external/FXdiv -iquote external/cpuinfo -iquote bazel-out/k8-opt/bin/external/cpuinfo -Ibazel-out/k8-opt/bin/external/pthreadpool/_virtual_includes/pthreadpool -Ibazel-out/k8-opt/bin/external/FXdiv/_virtual_includes/FXdiv -Ibazel-out/k8-opt/bin/external/cpuinfo/_virtual_includes/cpuinfo -isystem external/XNNPACK/include -isystem bazel-out/k8-opt/bin/external/XNNPACK/include -isystem external/XNNPACK/src -isystem bazel-out/k8-opt/bin/external/XNNPACK/src -isystem external/pthreadpool/include -isystem bazel-out/k8-opt/bin/external/pthreadpool/include -isystem external/FXdiv/include -isystem bazel-out/k8-opt/bin/external/FXdiv/include -isystem external/cpuinfo/include -isystem bazel-out/k8-opt/bin/external/cpuinfo/include -isystem external/cpuinfo/src -isystem bazel-out/k8-opt/bin/external/cpuinfo/src -Wno-all -Wno-extra -Wno-deprecated -Wno-deprecated-declarations -Wno-ignored-attributes -Wno-array-bounds -Wunused-result '-Werror=unused-result' -Wswitch '-Werror=switch' -DAUTOLOAD_DYNAMIC_KERNELS -O3 -Iinclude -Isrc -fno-fast-math -fno-math-errno '-ffp-contract=off' '-std=c99' -O2 -no-canonical-prefixes -Wno-builtin-macro-redefined '-D__DATE__="redacted"' '-D__TIMESTAMP__="redacted"' '-D__TIME__="redacted"' -c external/XNNPACK/src/qu8-vadd/gen/qu8-vadd-minmax-scalar-u1.c -o bazel-out/k8-opt/bin/external/XNNPACK/_objs/scalar_prod_microkernels/qu8-vadd-minmax-scalar-u1.pic.o

  /usr/lib/llvm-18/bin/clang -U_FORTIFY_SOURCE -fstack-protector -Wall -Wthread-safety -Wself-assign -Wunused-but-set-parameter -Wno-free-nonheap-object -fcolor-diagnostics -fno-omit-frame-pointer -g0 -O2 '-D_FORTIFY_SOURCE=1' -DNDEBUG -ffunction-sections -fdata-sections '-std=c++14' -MD -MF bazel-out/k8-opt/bin/tensorflow/lite/kernels/_objs/builtin_op_kernels/add_n.pic.d '-frandom-seed=bazel-out/k8-opt/bin/tensorflow/lite/kernels/_objs/builtin_op_kernels/add_n.pic.o' -fPIC -DTFLITE_KERNEL_USE_XNNPACK -DPTHREADPOOL_NO_DEPRECATED_API '-DEIGEN_NEON_GEBP_NR=4' '-DEIGEN_MAX_ALIGN_BYTES=64' -DEIGEN_ALLOW_UNALIGNED_SCALARS '-DEIGEN_USE_AVX512_GEMM_KERNELS=0' -DFC_4BIT_SSE '-DXNNPACK_DELEGATE_ENABLE_QS8=1' '-DXNNPACK_DELEGATE_ENABLE_QU8=1' '-DEIGEN_ALTIVEC_USE_CUSTOM_PACK=0' '-DBAZEL_CURRENT_REPOSITORY=""' -iquote . -iquote bazel-out/k8-opt/bin -iquote external/ruy -iquote bazel-out/k8-opt/bin/external/ruy -iquote external/cpuinfo -iquote bazel-out/k8-opt/bin/external/cpuinfo -iquote external/gemmlowp -iquote bazel-out/k8-opt/bin/external/gemmlowp -iquote external/pthreadpool -iquote bazel-out/k8-opt/bin/external/pthreadpool -iquote external/FXdiv -iquote bazel-out/k8-opt/bin/external/FXdiv -iquote external/arm_neon_2_x86_sse -iquote bazel-out/k8-opt/bin/external/arm_neon_2_x86_sse -iquote external/eigen_archive -iquote bazel-out/k8-opt/bin/external/eigen_archive -iquote external/com_google_absl -iquote bazel-out/k8-opt/bin/external/com_google_absl -iquote external/local_xla -iquote bazel-out/k8-opt/bin/external/local_xla -iquote external/local_tsl -iquote bazel-out/k8-opt/bin/external/local_tsl -iquote external/flatbuffers -iquote bazel-out/k8-opt/bin/external/flatbuffers -iquote external/fft2d -iquote bazel-out/k8-opt/bin/external/fft2d -iquote external/farmhash_archive -iquote bazel-out/k8-opt/bin/external/farmhash_archive -Ibazel-out/k8-opt/bin/external/cpuinfo/_virtual_includes/cpuinfo -Ibazel-out/k8-opt/bin/external/pthreadpool/_virtual_includes/pthreadpool -Ibazel-out/k8-opt/bin/external/FXdiv/_virtual_includes/FXdiv -Ibazel-out/k8-opt/bin/external/flatbuffers/_virtual_includes/runtime_cc -Ibazel-out/k8-opt/bin/external/flatbuffers/_virtual_includes/flatbuffers -Ibazel-out/k8-opt/bin/external/flatbuffers/src/_virtual_includes/flatbuffers -Ibazel-out/k8-opt/bin/external/flatbuffers/src/_virtual_includes/code_generators -Ibazel-out/k8-opt/bin/external/flatbuffers/src/_virtual_includes/generate_fbs -isystem external/cpuinfo/include -isystem bazel-out/k8-opt/bin/external/cpuinfo/include -isystem external/cpuinfo/src -isystem bazel-out/k8-opt/bin/external/cpuinfo/src -isystem external/pthreadpool/include -isystem bazel-out/k8-opt/bin/external/pthreadpool/include -isystem external/FXdiv/include -isystem bazel-out/k8-opt/bin/external/FXdiv/include -isystem external/eigen_archive -isystem bazel-out/k8-opt/bin/external/eigen_archive -isystem external/eigen_archive/mkl_include -isystem bazel-out/k8-opt/bin/external/eigen_archive/mkl_include -isystem tensorflow/compiler/mlir/lite/schema -isystem bazel-out/k8-opt/bin/tensorflow/compiler/mlir/lite/schema -isystem tensorflow/lite/acceleration/configuration -isystem bazel-out/k8-opt/bin/tensorflow/lite/acceleration/configuration -isystem tensorflow/lite/schema -isystem bazel-out/k8-opt/bin/tensorflow/lite/schema -isystem external/farmhash_archive/src -isystem bazel-out/k8-opt/bin/external/farmhash_archive/src -Wno-all -Wno-extra -Wno-deprecated -Wno-deprecated-declarations -Wno-ignored-attributes -Wno-array-bounds -Wunused-result '-Werror=unused-result' -Wswitch '-Werror=switch' -DAUTOLOAD_DYNAMIC_KERNELS -O3 '-std=c++17' -DFARMHASH_NO_CXX_STRING -DEIGEN_ALLOW_UNALIGNED_SCALARS -msse4.2 -O3 -fno-exceptions '-Wno-error=reorder' -DTFLITE_HAVE_CPUINFO -no-canonical-prefixes -Wno-builtin-macro-redefined '-D__DATE__="redacted"' '-D__TIMESTAMP__="redacted"' '-D__TIME__="redacted"' -c tensorflow/lite/kernels/add_n.cc -o bazel-out/k8-opt/bin/tensorflow/lite/kernels/_objs/builtin_op_kernels/add_n.pic.o)

        -DXNN_ENABLE_AVX512AMX=ON \
      -DXNN_ENABLE_AVX512BF16=ON \
      -DXNN_ENABLE_AVX512FP16=ON \
      -DXNN_ENABLE_DWCONV_MULTIPASS=ON \
      -DXNN_ENABLE_AVXVNNIINT8=ON \
      -DXNN_ENABLE_HVX=0 \
      -DXNN_ENABLE_RISCV_FP16_VECTOR=0 \


Comparing tflite218-cmake-258b6d8ea11 and tflite218-cmake-e519e6987ac:
  Mismatch percentage: 51.67%
  First ten mismatches found at the following indices:
    Index: (0, 0, 0, 1), Value in tflite218-cmake-258b6d8ea11: -107, Value in tflite218-cmake-e519e6987ac: -100
    Index: (0, 0, 0, 2), Value in tflite218-cmake-258b6d8ea11: -105, Value in tflite218-cmake-e519e6987ac: -101
    Index: (0, 0, 0, 3), Value in tflite218-cmake-258b6d8ea11: -104, Value in tflite218-cmake-e519e6987ac: -97
    Index: (0, 0, 0, 4), Value in tflite218-cmake-258b6d8ea11: -98, Value in tflite218-cmake-e519e6987ac: -97
    Index: (0, 0, 0, 6), Value in tflite218-cmake-258b6d8ea11: -59, Value in tflite218-cmake-e519e6987ac: -57
    Index: (0, 0, 0, 9), Value in tflite218-cmake-258b6d8ea11: -90, Value in tflite218-cmake-e519e6987ac: -88
    Index: (0, 0, 0, 10), Value in tflite218-cmake-258b6d8ea11: -89, Value in tflite218-cmake-e519e6987ac: -94
    Index: (0, 0, 0, 12), Value in tflite218-cmake-258b6d8ea11: -85, Value in tflite218-cmake-e519e6987ac: -83
    Index: (0, 0, 0, 13), Value in tflite218-cmake-258b6d8ea11: -102, Value in tflite218-cmake-e519e6987ac: -104
    Index: (0, 0, 0, 14), Value in tflite218-cmake-258b6d8ea11: -60, Value in tflite218-cmake-e519e6987ac: -56