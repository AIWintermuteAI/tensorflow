import tflite_runtime
import tflite_runtime.interpreter as tflite
import numpy as np
import argparse
import os

git_version = getattr(tflite_runtime, '__git_version__', 'Not available')
git_hash = git_version.split('-g')[-1] if '-g' in git_version else git_version
print(f'TFLite Runtime Git hash: {git_hash}')

parser = argparse.ArgumentParser(description='Run TFLite model inference and save results.')
parser.add_argument('--model_path', type=str, help='Path to the TFLite model file.')
parser.add_argument('--output_name', type=str, default="output.npy", help='Output name.')
args = parser.parse_args()

# Load the TFLite model
interpreter = tflite.Interpreter(model_path=args.model_path)
interpreter.allocate_tensors()

# Get input and output details
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# Prepare input data (replace with your actual input data)
# For example, if your model expects a float32 tensor of shape (1, 224, 224, 3)
input_shape = input_details[0]['shape']
input_data = np.array(np.ones(input_shape), dtype=np.int8)

# Set the tensor to be processed
interpreter.set_tensor(input_details[0]['index'], input_data)

# Run inference
interpreter.invoke()

# Get the output tensor
output_data = interpreter.get_tensor(output_details[0]['index'])

# Save the results with a name based on the model file
model_name = os.path.splitext(os.path.basename(args.model_path))[0]
output_filename = f"{args.output_name}-{git_hash}.npy"
np.save(output_filename, output_data)

print(f"Inference complete and results saved to {output_filename}")