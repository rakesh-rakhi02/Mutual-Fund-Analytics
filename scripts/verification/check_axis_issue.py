import pandas as pd

df = pd.read_csv("data/raw/axis_large_cap_nav.csv")

invalid = df[df["nav"] <= 0]

print("Invalid Axis NAV records:")
print(invalid.to_string(index=False))

print("\nTotal invalid records:", len(invalid))