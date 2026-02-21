import numpy as np
import itertools
import os
import argparse

def main():
    parser = argparse.ArgumentParser(description="Compare multiple .npy files element-wise.")
    parser.add_argument("--files", nargs="+", help="Paths to .npy files to compare")
    args = parser.parse_args()

    files = {}
    for filename in args.files:
        key = os.path.splitext(os.path.basename(filename))[0]
        files[key] = np.load(filename)

    for (name1, data1), (name2, data2) in itertools.combinations(files.items(), 2):
        print(f"Comparing {name1} and {name2}:")
        if data1.shape != data2.shape:
            print(f"  Shapes differ: {data1.shape} vs {data2.shape}")
            print("-" * 30)
            continue

        mismatches = np.where(data1 != data2)
        if len(mismatches[0]) > 0:
            total_elements = data1.size
            mismatch_count = len(mismatches[0])
            mismatch_percentage = (mismatch_count / total_elements) * 100

            print(f"  Mismatch percentage: {mismatch_percentage:.2f}%")
            print("  First ten mismatches found at the following indices:")
            for i in range(min(10, mismatch_count)):
                index = tuple(mismatches[axis][i] for axis in range(len(mismatches)))
                print(f"    Index: {index}, Value in {name1}: {data1[index]}, Value in {name2}: {data2[index]}")
        else:
            print("  The two numpy files have the same content.")
        print("-" * 30)

if __name__ == "__main__":
    main()