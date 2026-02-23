"""
HDFC Bank statement parser - FINAL WORKING VERSION
Fixes:
1. Handle "0.00" withdrawal amounts properly (treat as None)
2. Clean up narration contamination from multi-row transactions
3. Proper detection of STATEMENTSUMMARY
"""
import pdfplumber
import re
from datetime import datetime
from typing import Optional, List, Dict


# Regular expressions for pattern matching
DATE_RE = re.compile(r"^\d{2}/\d{2}/\d{2}$")
AMOUNT_RE = re.compile(r"^\d{1,3}(?:,\d{3})*(?:\.\d{2})$")


def clean_amount(x: str) -> Optional[float]:
    """Convert amount string to float, return None if 0.00"""
    if not x:
        return None
    val = float(x.replace(",", ""))
    # Treat 0.00 as None (no amount)
    return val if val != 0.0 else None


def detect_transaction_type(desc: str) -> str:
    """Detect transaction type from description"""
    d = desc.upper()
    if d.startswith("UPI"):
        return "UPI"
    if d.startswith("NEFT"):
        return "NEFT"
    if d.startswith("IMPS"):
        return "IMPS"
    if d.startswith("RTGS"):
        return "RTGS"
    if "INTEREST" in d:
        return "INTEREST"
    return "OTHER"


def extract_account_holder_hdfc(pdf_path: str) -> Optional[str]:
    """Extract account holder name from HDFC statement"""
    with pdfplumber.open(pdf_path) as pdf:
        text = pdf.pages[0].extract_text() or ""
        for line in text.split("\n"):
            line = line.strip()
            if line.startswith("MS.") or line.startswith("MR."):
                return (
                    line.replace("MS.", "")
                        .replace("MR.", "")
                        .strip()
                        .title()
                )
    return None


def extract_payee_hdfc(desc: str) -> str:
    """Extract payee name from transaction description"""
    if desc.startswith("UPI-"):
        parts = desc.split("-")
        if len(parts) >= 2:
            return parts[1].title()
    if desc.startswith(("NEFT", "IMPS", "RTGS")):
        parts = desc.split("-")
        if len(parts) >= 3:
            for i, part in enumerate(parts):
                if part.strip().upper() not in ["CR", "DR", "NEFT", "IMPS", "RTGS"]:
                    if len(part) > 15 and not part.replace("0", "").replace("1", "").isdigit():
                        return part.strip().title()
            return parts[2].title()
    return "UNKNOWN"


def parse_hdfc_statement(pdf_path: str) -> List[Dict]:
    """
    Parse HDFC bank statement using row-based grouping approach.
    """
    transactions = []
    
    # Column positions (persist across pages)
    date_x = withdraw_x = deposit_x = balance_x = ref_x = None
    
    # Current transaction (persist across pages for multi-page transactions)
    current_txn = None
    
    # Flag to track if we've hit the statement summary
    in_summary_section = False

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            # Skip processing if we've already hit the summary section
            if in_summary_section:
                break
                
            words = page.extract_words(use_text_flow=True)

            # --- Step 1: Detect column positions from header ---
            if date_x is None or withdraw_x is None or deposit_x is None:
                for w in words:
                    t = w["text"].lower()
                    x = w["x0"]
                    
                    if t == "date":
                        date_x = x
                    elif "withdrawal" in t:
                        withdraw_x = x
                    elif "deposit" in t:
                        deposit_x = x
                    elif "closing" in t.lower() or "balance" in t.lower():
                        if balance_x is None:
                            balance_x = x
                    elif "chq./ref.no" in t or "ref.no" in t:
                        ref_x = x

            # Skip page if headers still not found
            if not all([date_x, withdraw_x, deposit_x]):
                continue

            # Define column boundaries
            narration_start = date_x + 25
            narration_end = (ref_x - 10) if ref_x else (withdraw_x - 10)

            # --- Detect "STATEMENTSUMMARY" keyword ---
            summary_start_y = None
            
            for i, w in enumerate(words):
                word_upper = w["text"].upper()
                
                # Check for the exact keyword
                if word_upper == "STATEMENTSUMMARY":
                    summary_start_y = w["top"]
                    in_summary_section = True
                    break
                # Also check for "STATEMENT SUMMARY" (two words)
                elif "STATEMENT" in word_upper:
                    if i + 1 < len(words):
                        next_word = words[i + 1]["text"].upper()
                        if "SUMMARY" in next_word:
                            summary_start_y = w["top"]
                            in_summary_section = True
                            break
            
            # Filter out words that are part of the summary section
            if summary_start_y is not None:
                words = [w for w in words if w["top"] < summary_start_y - 10]

            # --- Step 2: Group words into rows by Y-position ---
            rows = {}
            
            for w in words:
                text = w["text"]
                x = w["x0"]
                y = w["top"]
                
                # Skip headers on first page
                if text.lower() in ["date", "narration", "chq./ref.no.", "valuedt", "value", "dt",
                                   "withdrawalamt.", "depositamt.", "closingbalance", "closing", "balance",
                                   "withdrawal", "deposit", "amt."] and page_num == 0:
                    continue
                
                # Skip footer elements in header/footer area
                if text.lower() in ["page", "no", "no.", ".:", "ms.", "mr."]:
                    if y < 50 or y > 750:
                        continue
                
                # Find or create row for this y-position
                row_key = None
                for existing_y in rows.keys():
                    if abs(y - existing_y) < 2:
                        row_key = existing_y
                        break
                
                if row_key is None:
                    row_key = y
                    rows[row_key] = []
                
                rows[row_key].append((x, text))
            
            # Sort rows by y-position (top to bottom)
            sorted_rows = sorted(rows.items())
            
            # --- Step 3: Group rows into transactions ---
            
            for row_idx, (row_y, words_in_row) in enumerate(sorted_rows):
                # Sort words by x position (left to right)
                words_in_row.sort()
                
                # Build row text
                row_text = " ".join(text for x, text in words_in_row)
                
                # Check for summary markers in this row
                row_upper = row_text.upper()
                if "STATEMENTSUMMARY" in row_upper.replace(" ", ""):
                    if current_txn:
                        transactions.append(current_txn)
                        current_txn = None
                    in_summary_section = True
                    break
                
                # Skip obvious footer/summary rows
                if any(marker in row_upper for marker in [
                    "GENERATED ON:",
                    "GENERATED BY:",
                    "THIS IS A COMPUTER GENERATED STATEMENT",
                    "REQUESTING BRANCH CODE",
                    "OPENING BALANCE",
                    "DR COUNT",
                    "CR COUNT",
                    "HDFCBANKLIMITED",
                    "CLOSINGBALANCEINCLUDESFUNDS",
                    "CONTENTSOFTHISSTATEMENT",
                    "STATEACCOUNTBRANCH",
                    "REGISTEREDOFFICEADDRESS"
                ]):
                    # If we have a current transaction and hit footer, save it before skipping
                    if current_txn and "HDFCBANKLIMITED" in row_upper:
                        transactions.append(current_txn)
                        current_txn = None
                    continue
                
                # Check if this row starts a new transaction (has date in date column)
                has_date_at_start = False
                for x, text in words_in_row:
                    if DATE_RE.match(text) and abs(x - date_x) < 15:
                        has_date_at_start = True
                        
                        # Save previous transaction
                        if current_txn:
                            transactions.append(current_txn)
                        
                        # Start new transaction
                        current_txn = {
                            "date": text,
                            "narration": [],
                            "ref_no": None,
                            "withdrawal": None,
                            "deposit": None,
                            "balance": None
                        }
                        break
                
                if not current_txn:
                    continue
                
                # Process all words in this row
                for x, text in words_in_row:
                    # Skip dates in date column (already processed)
                    if DATE_RE.match(text) and abs(x - date_x) < 15:
                        continue
                    
                    # Skip value dates
                    if DATE_RE.match(text) and x > 250:
                        continue
                    
                    # Classify word by column position
                    
                    # Narration text
                    if narration_start < x < narration_end:
                        current_txn["narration"].append(text)
                    
                    # Reference number
                    elif ref_x and abs(x - ref_x) < 50:
                        if not current_txn["ref_no"] and len(text) >= 10:
                            current_txn["ref_no"] = text
                    
                    # Withdrawal amount
                    elif abs(x - withdraw_x) < 45:
                        if AMOUNT_RE.match(text) and not current_txn["withdrawal"]:
                            current_txn["withdrawal"] = text
                    
                    # Deposit amount
                    elif abs(x - deposit_x) < 40:
                        if AMOUNT_RE.match(text) and not current_txn["deposit"]:
                            current_txn["deposit"] = text
                    
                    # Balance
                    elif balance_x and abs(x - balance_x) < 40:
                        if AMOUNT_RE.match(text):
                            is_withdrawal = abs(x - withdraw_x) < 40 if withdraw_x else False
                            is_deposit = abs(x - deposit_x) < 40 if deposit_x else False
                            
                            if not is_withdrawal and not is_deposit:
                                current_txn["balance"] = text
        
        # Save last transaction after all pages processed
        if current_txn and not in_summary_section:
            transactions.append(current_txn)

    # --- Step 4: Convert to final format ---
    final_transactions = []
    
    for txn in transactions:
        narration = " ".join(txn["narration"]).strip()
        
        # Skip if narration is empty or contains summary markers
        if not narration or "STATEMENTSUMMARY" in narration.replace(" ", "").upper():
            continue
        
        amount = None
        direction = None
        
        # CRITICAL FIX: Use clean_amount which treats 0.00 as None
        if txn["withdrawal"]:
            amt = clean_amount(txn["withdrawal"])
            if amt is not None:  # Only set if not 0.00
                amount = -amt
                direction = "debit"
        
        if txn["deposit"] and amount is None:  # Only check deposit if withdrawal didn't yield amount
            amt = clean_amount(txn["deposit"])
            if amt is not None:
                amount = amt
                direction = "credit"
        
        # Skip invalid transactions
        if amount is None or not txn["date"]:
            continue
        
        try:
            date_obj = datetime.strptime(txn["date"], "%d/%m/%y").date()
        except:
            continue
        
        # Extract balance
        balance = None
        if txn["balance"]:
            try:
                bal = clean_amount(txn["balance"])
                if bal is not None:
                    balance = bal
            except:
                pass
        
        final_transactions.append({
            "date": date_obj.isoformat(),
            "amount": amount,
            "direction": direction,
            "balance": balance,
            "transaction_type": detect_transaction_type(narration),
            "payee": extract_payee_hdfc(narration),
            "raw_description": narration,
        })

    return final_transactions
