import os

with open("similarity.pkl", "rb") as f:
    data = f.read()

os.makedirs("similarity_parts", exist_ok=True)
chunk_size = 40 * 1024 * 1024  # 40 MB

for i in range(0, len(data), chunk_size):
    part_name = f"similarity_parts/part_{i // chunk_size}.bin"
    with open(part_name, "wb") as out:
        out.write(data[i : i + chunk_size])

print("Parts ban gaye!")