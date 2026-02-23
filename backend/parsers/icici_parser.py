"""
ICICI Bank statement parser
Handles balance tracking and extracts transaction details from ICICI Bank PDF statements
"""
import pdfplumber
import re
from datetime import datetime
from typing import Optional, List, Dict
from .utils import detect_transaction_type


def clean_amount(x):
    """Convert amount string to float, handling commas and special cases"""
    if not x or x == "-" or not str(x).strip():
        return None
    
    s = str(x).strip()
    
    # Remove commas
    s = s.replace(',', '')
    
    # Try to extract a valid decimal number
    # Look for pattern like 12345.67 or 123.45
    match = re.search(r'(\d+\.\d{2})', s)
    if match:
        try:
            return float(match.group(1))
        except:
            pass
    
    # Try without decimal
    match = re.search(r'(\d+)', s)
    if match:
        try:
            return float(match.group(1))
        except:
            pass
    
    return None


def extract_account_holder_icici(pdf_path: str) -> Optional[str]:
    """Extract account holder name from ICICI Bank statement"""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages[:2]:
            text = page.extract_text() or ""

            m = re.search(
                r"Account Number\s+\d+\s*\(.*?\)\s*-\s*([A-Z ]+)",
                text,
                re.IGNORECASE
            )
            if m:
                return m.group(1).strip()

            m = re.search(
                r"Transactions List\s*-\s*([A-Z ]+)\s*-\s*\d+",
                text,
                re.IGNORECASE
            )
            if m:
                return m.group(1).strip()

    return None


def extract_payee_icici(desc: str) -> str:
    """Extract payee name from ICICI transaction description"""
    desc = desc.replace("\n", " ").strip()
    t = desc.upper()

    if t.startswith("UPI/"):
        parts = desc.split("/")
        if len(parts) >= 2:
            return parts[1].strip()

    if t.startswith("UPI-"):
        parts = desc.split("-")
        if len(parts) >= 2:
            return parts[1].strip()

    if t.startswith("NEFT"):
        parts = desc.split("-")
        if len(parts) >= 3:
            return parts[2].strip()
        return desc.split(" ")[0]
    
    if t.startswith("RTGS"):
        parts = desc.split("-")
        if len(parts) >= 3:
            return parts[2].strip()
        return desc.split(" ")[0]
    
    if "INT.PD" in t or ":Int.Pd:" in desc:
        return "ICICI BANK (Interest)"

    return desc[:50]


def parse_icici_statement(pdf_path: str) -> List[Dict]:
    """
    Parse ICICI Bank statement and extract transactions
    Returns list of transaction dictionaries with balance tracking
    
    Expected ICICI statement format:
    Columns: S.No | Value Date | Transaction Date | Cheque Number | Transaction Remarks | 
             Withdrawal Amount(INR) | Deposit Amount(INR) | Balance(INR)
    """
    transactions = []
    header_found = False

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            table = page.extract_table({
                "vertical_strategy": "lines",
                "horizontal_strategy": "lines",
            })

            if not table or len(table) < 2:
                continue

            for row in table:
                if not row or len(row) < 7:
                    continue
                
                # Find and skip header row
                if not header_found:
                    row_text = " ".join([str(c).lower() for c in row if c])
                    if "transaction date" in row_text and "transaction remarks" in row_text:
                        header_found = True
                        continue
                
                if not header_found:
                    continue
                
                # ICICI format: S.No(0), Value Date(1), Txn Date(2), Cheque(3), 
                #               Remarks(4), Withdrawal(5), Deposit(6), Balance(7)
                
                # Get transaction date from column 2
                date_str = str(row[2]).strip() if len(row) > 2 else ""
                if not date_str:
                    continue
                
                try:
                    txn_date = datetime.strptime(date_str, "%d/%m/%Y").date()
                except:
                    continue

                # Get transaction remarks from column 4
                particulars = str(row[4] or "").replace("\n", " ").strip() if len(row) > 4 else ""
                if not particulars or len(particulars) < 3:
                    continue
                
                # Extract amounts - handle potential column misalignment
                withdrawal = clean_amount(row[5]) if len(row) > 5 else None
                deposit = clean_amount(row[6]) if len(row) > 6 else None
                balance = clean_amount(row[7]) if len(row) > 7 else None
                
                # Skip if we don't have either withdrawal or deposit
                if not withdrawal and not deposit:
                    continue
                
                # Determine transaction amount and direction
                if withdrawal and withdrawal > 0:
                    amount, direction = -withdrawal, "debit"
                elif deposit and deposit > 0:
                    amount, direction = deposit, "credit"
                else:
                    continue

                transactions.append({
                    "date": str(txn_date),
                    "amount": amount,
                    "direction": direction,
                    "balance": balance,
                    "transaction_type": detect_transaction_type(particulars),
                    "payee": extract_payee_icici(particulars),
                    "raw_description": particulars
                })

    # ICICI statements are typically in reverse chronological order (newest first)
    # Reverse to get chronological order (oldest first)
    transactions.reverse()
    return transactions