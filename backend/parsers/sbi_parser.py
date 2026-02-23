"""
State Bank of India (SBI) statement parser
"""
import pdfplumber
import re
from datetime import datetime
from typing import Optional, List, Dict
from .utils import clean_amount, detect_transaction_type


def extract_account_holder_sbi(pdf_path: str) -> Optional[str]:
    """Extract account holder name from SBI statement"""
    with pdfplumber.open(pdf_path) as pdf:
        text = pdf.pages[0].extract_text() or ""
        for line in text.split("\n"):
            line = line.strip()
            if line.startswith("Ms.") or line.startswith("Mr."):
                return (
                    line.replace("Ms.", "")
                        .replace("Mr.", "")
                        .strip()
                )
    return None


def clean_sbi_description(desc: str) -> str:
    """Clean SBI transaction description"""
    desc = desc.replace("\n", " ")

    # Remove common SBI transaction markers
    desc = re.sub(r"\bWDL TFR\b", "", desc, flags=re.I)
    desc = re.sub(r"\bDEP TFR\b", "", desc, flags=re.I)

    # Remove trailing location / terminal info
    desc = re.sub(r"\bAT\s+\d+\b.*", "", desc, flags=re.I)

    # Remove page/footer noise
    desc = re.sub(r"Page\s+no\.\s*\d+", "", desc, flags=re.I)
    desc = re.sub(r"\bBalance\b.*", "", desc, flags=re.I)

    return " ".join(desc.split())


def extract_payee_sbi(desc: str) -> str:
    """Extract payee name from SBI transaction description"""
    desc = clean_sbi_description(desc)

    if "UPI/" in desc:
        parts = desc.split("UPI/")[-1].split("/")
        if len(parts) >= 3:
            return parts[2].strip().title()

    return "UNKNOWN"


def parse_sbi_statement(pdf_path: str) -> List[Dict]:
    """
    Parse SBI bank statement and extract transactions
    Returns list of transaction dictionaries
    """
    transactions = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables({
                "vertical_strategy": "lines",
                "horizontal_strategy": "lines",
                "snap_tolerance": 3,
                "intersection_tolerance": 3,
            })

            for table in tables or []:
                for row in table:
                    if not row or not row[0]:
                        continue

                    # Date (first column)
                    try:
                        txn_date = datetime.strptime(
                            row[0].strip(), "%d/%m/%Y"
                        ).date()
                    except:
                        continue

                    # Particulars (3rd column, index 2)
                    particulars = (row[2] or "").strip()

                    # Debit (5th column, index 4)
                    debit = clean_amount(row[4])
                    
                    # Credit (6th column, index 5)
                    credit = clean_amount(row[5])
                    
                    # Balance (7th column, index 6) - the rightmost column
                    balance = clean_amount(row[6]) if len(row) > 6 else None

                    if debit is not None:
                        amount = -abs(debit)
                        direction = "debit"
                    elif credit is not None:
                        amount = abs(credit)
                        direction = "credit"
                    else:
                        continue

                    transactions.append({
                        "date": str(txn_date),
                        "amount": amount,
                        "direction": direction,
                        "balance": balance,
                        "transaction_type": detect_transaction_type(particulars),
                        "payee": extract_payee_sbi(particulars),
                        "raw_description": clean_sbi_description(particulars)
                    })

    return transactions