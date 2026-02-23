"""
Common utility functions shared across all bank parsers
"""
from datetime import datetime


def clean_amount(x):
    """Convert amount string to float, handling commas and special cases"""
    if not x or x == "-":
        return None
    try:
        return float(str(x).replace(",", "").strip())
    except:
        return None


def detect_transaction_type(text: str) -> str:
    """Detect transaction type from description text"""
    t = text.upper()
    if "UPI" in t:
        return "UPI"
    if "RTGS" in t:
        return "RTGS"
    if "NEFT" in t:
        return "NEFT"
    if "IMPS" in t:
        return "IMPS"
    if "INT.PD" in t or "INTEREST" in t:
        return "INTEREST"
    if "ATM" in t:
        return "ATM"
    if "POS" in t or "CARD" in t:
        return "CARD"
    return "OTHER"


def normalize_header(h: str) -> str:
    """Normalize table header text for comparison"""
    return (
        h.lower()
        .replace("\n", " ")
        .replace(".", "")
        .replace("(", "")
        .replace(")", "")
        .strip()
    )


def find_header_row(table, required_keywords):
    """
    Find the header row in a table based on required keywords
    Returns (row_index, header_map) or (None, None)
    """
    for idx, row in enumerate(table[:3]):
        if not row:
            continue

        normalized = [normalize_header(c) for c in row if c]

        if all(any(req in h for h in normalized) for req in required_keywords):
            header_map = {
                normalize_header(c): i
                for i, c in enumerate(row)
                if c
            }
            return idx, header_map

    return None, None