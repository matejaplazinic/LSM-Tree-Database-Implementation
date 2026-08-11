import csv
import random
import string

import csv
import random

def generate_csv(filename, num_rows):
    headers = ["ID", "D1", "D2", "D3", "Fact1", "Fact2"]
    D1_vals = ["A", "B", "C"]
    D2_vals = ["D","E","F"]

    with open(filename, mode="w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for i in range(1, num_rows + 1):
            row = {
                "ID": i,
                "D1": random.choice(D1_vals),
                "D2": random.choice(D2_vals),
                "D3": f"U{i}",          # jedinstvena vrednost za svaki red
                "Fact1": random.randint(1, 100),
                "Fact2": random.randint(100, 1000)
            }
            writer.writerow(row)


def load_csv(filename):
    """Učitaj CSV i vrati listu dict-ova"""
    with open(filename, newline='') as f:
        reader = csv.DictReader(f)
        return [row for row in reader]
