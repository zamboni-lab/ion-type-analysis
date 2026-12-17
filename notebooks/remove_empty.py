import argparse
import os

parser = argparse.ArgumentParser(
    description="Remove all files with only a single line in the specified directory."
)
parser.add_argument("-d", type=str, help="Path to the directory")

args = parser.parse_args()
directory = args.d

checked = 0
removed = 0

for filename in sorted(os.listdir(directory)):
    file_path = os.path.join(directory, filename)

    if os.path.isfile(file_path):
        checked += 1
        with open(file_path, encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()

            if len(lines) <= 1:
                os.remove(file_path)
                removed += 1
                print(f"Removed: {file_path}")

print(
    f"Summary for {directory}: checked={checked}, removed={removed}, kept={checked - removed}"
)
