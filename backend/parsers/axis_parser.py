"""
AXIS Bank statement parser
"""
import pdfplumber
from datetime import datetime
from typing import Optional, List, Dict
from .utils import clean_amount, detect_transaction_type, normalize_header


def extract_account_holder_axis(pdf_path: str) -> Optional[str]:
    """Extract account holder name from AXIS Bank statement"""
    with pdfplumber.open(pdf_path) as pdf:
        text = pdf.pages[0].extract_text() or ""
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        if lines and len(lines[0].split()) > 1:
            return lines[0]
    return None


def extract_payee_axis(desc: str) -> str:
    """Extract payee name from AXIS transaction description"""
    desc = desc.replace("\n", " ").strip()
    t = desc.upper()

    if t.startswith("UPI"):
        parts = desc.split("/")
        if len(parts) >= 4:
            return parts[3].strip()

    if t.startswith("RTGS") or t.startswith("NEFT"):
        parts = desc.split("/")
        if len(parts) >= 3:
            return parts[2].strip()

    if "INT.PD" in t:
        return "AXIS BANK (Interest)"

    return desc[:50]


def parse_axis_statement(pdf_path: str) -> List[Dict]:
    """
    Parse AXIS Bank statement and extract transactions
    Returns list of transaction dictionaries
    """
    transactions = []
    header_map = None

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables({
                "vertical_strategy": "lines",
                "horizontal_strategy": "lines",
                "snap_tolerance": 3,
                "intersection_tolerance": 3,
            })

            for table in tables or []:
                if not table or len(table) < 2:
                    continue

                if header_map is None:
                    temp = {normalize_header(h): i for i, h in enumerate(table[0]) if h}
                    required = ["tran date", "particulars", "debit", "credit", "balance"]
                    if not all(r in temp for r in required):
                        continue
                    header_map = temp
                    rows = table[1:]
                else:
                    rows = table

                for row in rows:
                    if not row or not row[header_map["tran date"]]:
                        continue

                    date_raw = row[header_map["tran date"]].strip()
                    if "TRANSACTION TOTAL" in date_raw.upper():
                        return transactions

                    try:
                        txn_date = datetime.strptime(date_raw, "%d-%m-%Y").date()
                    except:
                        continue

                    particulars = (row[header_map["particulars"]] or "").replace("\n", " ").strip()
                    debit = clean_amount(row[header_map["debit"]])
                    credit = clean_amount(row[header_map["credit"]])
                    balance = clean_amount(row[header_map["balance"]])

                    if debit is None and credit is None:
                        continue

                    amount = -debit if debit else credit
                    direction = "debit" if debit else "credit"

                    transactions.append({
                        "date": str(txn_date),
                        "amount": amount,
                        "direction": direction,
                        "balance": balance,
                        "transaction_type": detect_transaction_type(particulars),
                        "payee": extract_payee_axis(particulars),
                        "raw_description": particulars
                    })

    return transactions