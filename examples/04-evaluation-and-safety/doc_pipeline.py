"""Documents into data: reading order, field extraction, checks, review routing.

Runs offline, no dependencies:

    python doc_pipeline.py

An OCR engine gives you text blocks with a confidence per block. Turning those
into a trustworthy record is four steps: put the blocks in reading order,
extract fields with an anchor and a pattern, check the record against rules the
document itself implies (line items must add up to the total), and send the
fields you are not sure about to a human with the page and the box they came
from.
"""

import re
from decimal import Decimal

# Two pages of a fictional invoice. `conf` is the OCR confidence for the block.
DOC_A = [
    {"page": 1, "x": 60,  "y": 80,  "text": "TAX INVOICE", "conf": 0.99},
    {"page": 1, "x": 60,  "y": 140, "text": "Invoice No: INV/2026/0841", "conf": 0.98},
    {"page": 1, "x": 60,  "y": 165, "text": "Date: 15/12/2026", "conf": 0.93},
    {"page": 1, "x": 60,  "y": 190, "text": "GSTIN: 27ABCDE1234F1Z5", "conf": 0.93},
    {"page": 1, "x": 60,  "y": 215, "text": "Bill to: Kirti Stores, Pune", "conf": 0.96},
    {"page": 1, "x": 340, "y": 140, "text": "Ship to: Same as billing", "conf": 0.97},
    {"page": 1, "x": 340, "y": 165, "text": "Payment terms: 15 days", "conf": 0.95},
    {"page": 1, "x": 60,  "y": 280, "text": "Description  Qty  Rate  Amount", "conf": 0.94},
    {"page": 1, "x": 60,  "y": 305, "text": "Widget A  2  250.00  500.00", "conf": 0.97},
    {"page": 1, "x": 60,  "y": 330, "text": "Widget B  1  1,250.00  1,250.00", "conf": 0.96},
    {"page": 1, "x": 60,  "y": 355, "text": "Widget C  3  99.50  298.50", "conf": 0.95},
    {"page": 1, "x": 340, "y": 400, "text": "Subtotal: Rs. 2,048.50", "conf": 0.97},
    {"page": 1, "x": 340, "y": 425, "text": "GST 18%: Rs. 368.73", "conf": 0.96},
    {"page": 1, "x": 340, "y": 450, "text": "Total: Rs. 2,417.23", "conf": 0.95},
    {"page": 1, "x": 300, "y": 760, "text": "Page 1 of 1", "conf": 0.99},
]

# The same invoice, scanned badly: a smudged GSTIN, a total with a digit read
# wrong, and one line item at low confidence.
DOC_B = [dict(b) for b in DOC_A]
for block in DOC_B:
    if block["text"].startswith("GSTIN"):
        block["text"], block["conf"] = "GSTIN: 27ABCDEI234F1Z5", 0.61
    if block["text"].startswith("Total"):
        block["text"] = "Total: Rs. 2,417.28"
    if block["text"].startswith("Date"):
        block["text"], block["conf"] = "Date: 05/12/2026", 0.86
    if block["text"].startswith("Widget C"):
        block["conf"] = 0.72

ROW = re.compile(r"^(?P<desc>.+?)\s{2,}(?P<qty>\d+)\s{2,}(?P<rate>[\d,]+\.\d{2})\s{2,}(?P<amount>[\d,]+\.\d{2})$")
AMOUNT = re.compile(r"^(?:rs\.?\s*)?([\d,]+\.\d{2})$", re.IGNORECASE)

RULES = {
    "invoice_no": r"invoice\s*(?:no|number|#)\s*[:.]?\s*([A-Z]{2,4}/\d{4}/\d{3,4})",
    "date": r"date\s*[:.]?\s*(\d{2}[/-]\d{2}[/-]\d{4})",
    "gstin": r"gstin\s*[:.]?\s*([0-9A-Z]{15})",
    "subtotal": r"\bsubtotal\b\s*[:.]?\s*((?:rs\.?\s*)?[\d,]+\.\d{2})",
    "tax": r"\bgst\b\s*\d{1,2}%\s*[:.]?\s*((?:rs\.?\s*)?[\d,]+\.\d{2})",
    "total": r"\btotal\b\s*[:.]?\s*((?:rs\.?\s*)?[\d,]+\.\d{2})",
}


def parse_amount(text):
    """Amounts in minor units, so the arithmetic is exact. Handles Indian grouping."""
    match = AMOUNT.match(text.strip())
    if not match:
        raise ValueError("not an amount: %r" % text)
    return int(Decimal(match.group(1).replace(",", "")) * 100)


def reading_order(blocks):
    """Header, two columns read top to bottom, footer. Naive y-then-x interleaves them."""
    header = [b for b in blocks if b["y"] < 100]
    footer = [b for b in blocks if b["y"] > 700]
    body = [b for b in blocks if 100 <= b["y"] <= 700]
    columns = {}
    for block in body:
        columns.setdefault(0 if block["x"] < 300 else 1, []).append(block)
    ordered = []
    for column in sorted(columns):
        ordered.extend(sorted(columns[column], key=lambda b: b["y"]))
    return header, ordered, footer


def naive_order(blocks):
    return sorted(blocks, key=lambda b: (b["y"], b["x"]))


def extract(blocks):
    """Field -> (value, page, y, confidence). First anchored match wins."""
    found = {}
    for block in blocks:
        for field, pattern in RULES.items():
            if field in found:
                continue
            match = re.search(pattern, block["text"], re.IGNORECASE)
            if match:
                found[field] = {"value": match.group(1).strip(), "page": block["page"],
                                "y": block["y"], "conf": block["conf"]}
    return found


def line_items(blocks):
    items = []
    for block in blocks:
        match = ROW.match(block["text"].strip())
        if not match:
            continue
        items.append({
            "desc": match.group("desc").strip(),
            "qty": int(match.group("qty")),
            "rate": parse_amount(match.group("rate")),
            "amount": parse_amount(match.group("amount")),
            "conf": block["conf"],
        })
    return items


def check_date(text):
    """dd/mm or mm/dd: both are legal here, so a day under 13 is ambiguous."""
    day, month, year = (int(p) for p in re.split(r"[/-]", text))
    problems = []
    if not (1 <= month <= 12 and 1 <= day <= 31):
        problems.append("date does not parse")
    if day <= 12 and month <= 12 and day != month:
        problems.append("05/12 reads as either 5 December or 12 May")
    return "iso", "%04d-%02d-%02d" % (year, month, day) if not problems else text, problems


def validate(found, items):
    """Checks the document implies about itself. Each returns (ok, message)."""
    checks = []
    subtotal = parse_amount(found["subtotal"]["value"]) if "subtotal" in found else None
    tax = parse_amount(found["tax"]["value"]) if "tax" in found else None
    total = parse_amount(found["total"]["value"]) if "total" in found else None

    if subtotal is not None and items:
        summed = sum(i["amount"] for i in items)
        checks.append((summed == subtotal, "line items sum to %d, subtotal says %d" % (summed, subtotal)))
    if None not in (subtotal, tax, total):
        checks.append((subtotal + tax == total,
                       "subtotal plus tax is %d, total says %d" % (subtotal + tax, total)))
    if "gstin" in found:
        ok = re.fullmatch(r"[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][0-9A-Z]Z[0-9A-Z]", found["gstin"]["value"]) is not None
        checks.append((ok, "GSTIN %r %s the 15-character shape"
                       % (found["gstin"]["value"], "matches" if ok else "does not match")))
    if "date" in found:
        _, _, problems = check_date(found["date"]["value"])
        checks.append((not problems, "; ".join(problems) if problems
                       else "date %r reads one way only" % found["date"]["value"]))
    for item in items:
        expected = item["qty"] * item["rate"]
        checks.append((expected == item["amount"],
                       "%s: %d x %d is %d, line says %d" % (item["desc"], item["qty"], item["rate"], expected, item["amount"])))
    return checks


def build_record(blocks, review_below=0.90):
    header, ordered, footer = reading_order(blocks)
    found = extract(ordered)
    items = line_items(ordered)
    checks = validate(found, items)

    failed = [message for ok, message in checks if not ok]
    record, review = {}, []
    for field, hit in found.items():
        conf = hit["conf"]
        record[field] = hit["value"]
        if conf < review_below:
            review.append({"field": field, "value": hit["value"], "page": hit["page"], "y": hit["y"],
                           "conf": round(conf, 2), "reason": "OCR confidence below %.2f" % review_below})
    for item in items:
        if item["conf"] < review_below:
            review.append({"field": "line item", "value": item["desc"], "page": 1, "y": None,
                           "conf": round(item["conf"], 2), "reason": "OCR confidence below %.2f" % review_below})
    for message in failed:
        review.append({"field": "document", "value": None, "page": 1, "y": None, "conf": None,
                       "reason": message})
    return {"record": record, "items": items, "checks": checks, "review": review,
            "header": header, "footer": footer}


if __name__ == "__main__":
    print("reading order, naive y-then-x on the first four body lines:")
    for block in naive_order(DOC_A)[3:7]:
        print("   ", block["text"])
    _, ordered, _ = reading_order(DOC_A)
    print("reading order, column aware:")
    for block in ordered[:4]:
        print("   ", block["text"])

    for name, doc in (("DOC_A clean scan", DOC_A), ("DOC_B bad scan", DOC_B)):
        out = build_record(doc)
        print("\n== %s" % name)
        print("record:", ", ".join("%s=%s" % (k, v) for k, v in out["record"].items()))
        print("items:", ", ".join("%s x%d = %d" % (i["desc"], i["qty"], i["amount"]) for i in out["items"]))
        for ok, message in out["checks"]:
            print("  %s %s" % ("ok  " if ok else "FAIL", message))
        print("review queue: %d field(s)" % len(out["review"]))
        for item in out["review"]:
            print("   - %s %r (page %s, y=%s, conf %s): %s"
                  % (item["field"], item["value"], item["page"], item["y"], item["conf"], item["reason"]))
