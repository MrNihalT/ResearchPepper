"""Create a deterministic product-only fixture from UCI Online Retail.xlsx."""
import argparse
import hashlib
import json
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from openpyxl import load_workbook

SOURCE_ZIP_SHA256 = "f5385cbb54bbebf7196389109c6b0621faab0c304e3702548165e71c84aede8b"
SOURCE_URL = "https://archive.ics.uci.edu/static/public/352/online+retail.zip"
CODE = re.compile(r"^\d{5}[A-Z]?$")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    workbook = load_workbook(args.source, read_only=True, data_only=True)
    sheet = workbook.active
    headers = next(sheet.values)
    assert headers[:6] == ("InvoiceNo", "StockCode", "Description", "Quantity", "InvoiceDate", "UnitPrice"), headers
    first = {}
    scanned = 0
    for row in sheet.iter_rows(min_row=2, values_only=True):
        scanned += 1
        code = str(row[1] or "").strip()
        name = " ".join(str(row[2] or "").split())
        try:
            price = Decimal(str(row[5]))
        except Exception:
            continue
        if code not in first and CODE.fullmatch(code) and name and price > 0:
            first[code] = (name, price)
    selected = sorted(first)[:48]
    assert len(selected) == 48
    categories = ("lighting", "furniture", "decor")
    products = []
    for index, code in enumerate(selected):
        name, price = first[code]
        products.append({
            "id": f"p-{index+1:03d}",
            "source_stock_code": code,
            "name": name,
            "category": categories[index % 3],
            "price_cents": int((price * 100).quantize(Decimal("1"), rounding=ROUND_HALF_UP)),
            "description": f"UCI Online Retail stock code {code}; category label assigned for benchmark UI parity."
        })
    fixture = {
        "schema_version": 1,
        "source": "UCI Online Retail (Chen, 2015), CC BY 4.0, DOI:10.24432/C5BW33",
        "source_url": SOURCE_URL,
        "source_zip_sha256": SOURCE_ZIP_SHA256,
        "currency": "GBP",
        "article": {
            "id": "article-001",
            "title": "A Guide to Thoughtful Spaces",
            "paragraphs": [
                "A room can change with a small adjustment to light, proportion, or texture.",
                "This fixed article is shared across rendering modes so the content comparison is controlled.",
                "Products in this catalogue are sampled from the historical UCI Online Retail transaction dataset."
            ]
        },
        "products": products
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(fixture, indent=2, ensure_ascii=False) + "\n")
    canonical_hash = hashlib.sha256(json.dumps(fixture, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    print(json.dumps({"source_rows_scanned": scanned, "distinct_valid_codes": len(first), "selected": len(selected), "first_code": selected[0], "last_code": selected[-1], "canonical_fixture_sha256": canonical_hash, "pretty_fixture_sha256": hashlib.sha256(args.output.read_bytes()).hexdigest()}))


if __name__ == "__main__":
    main()
