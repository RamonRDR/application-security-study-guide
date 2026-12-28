"""The other program. It prints the labels of one company, and --every-company is for the staff."""
import argparse

LABELS = {"Serra Azul": ["Paper boxes", "Packing tape"], "Vale Verde": ["Wooden pallets", "Labels"]}

parser = argparse.ArgumentParser()
parser.add_argument("--company", default="Serra Azul")
parser.add_argument("--every-company", action="store_true")
parser.add_argument("text", nargs="?", default="")
options = parser.parse_args()
for company, items in LABELS.items():
    for item in items:
        if (options.every_company or company == options.company) and options.text.lower() in item.lower():
            print(f"{company}: {item}")
