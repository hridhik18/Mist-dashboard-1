"""
Bank Statement Detection Module - Production Version
=====================================================

This module identifies which bank a PDF statement belongs to using robust,
generalized detection strategies that work across different:
- Account holders
- Branch locations  
- Account types
- Statement periods

Supported Banks:
- State Bank of India (SBI)
- Axis Bank (AXIS)
- HDFC Bank (HDFC)
- ICICI Bank (ICICI)

Detection Strategy:
------------------
Uses multiple indicators for each bank:
1. Bank name in text
2. IFSC code patterns (bank-specific prefixes)
3. Unique column headers and transaction codes
4. Statement structure and format
5. Registered office markers

Each bank requires at least 2 positive indicators for confident detection,
preventing false positives from casual mentions of bank names in transactions.

Author: Auto-generated
Version: 2.0
"""

import pdfplumber
from typing import Optional
import re


def extract_text_from_pdf(pdf_path: str, num_pages: int = 3) -> str:
    """
    Extract text from first N pages of PDF
    
    Args:
        pdf_path: Path to the PDF file
        num_pages: Number of pages to extract text from (default: 3)
        
    Returns:
        Concatenated text from all pages
    """
    try:
        with pdfplumber.open(pdf_path) as pdf:
            all_text = ""
            for page in pdf.pages[:min(num_pages, len(pdf.pages))]:
                text = page.extract_text() or ""
                all_text += text + "\n"
            return all_text
    except Exception:
        return ""


def detect_axis_bank(text: str) -> bool:
    """
    Detect Axis Bank statements
    
    Key Indicators:
    - Bank name: "AXIS BANK" or "AXIS BANK LTD"
    - IFSC pattern: UTIB followed by 7 digits
    - Unique phrase: "Statement of Axis Account"
    - Registered office mentions with "TRISHUL"
    
    Args:
        text: Extracted text from PDF
        
    Returns:
        True if text appears to be from Axis Bank statement
    """
    text_upper = text.upper()
    
    indicators = [
        # Primary: Bank name
        "AXIS BANK" in text_upper,
        
        # Primary: IFSC code (UTIB = Axis Bank)
        bool(re.search(r'UTIB\d{7}', text)),
        
        # Secondary: Unique statement header
        "STATEMENT OF AXIS ACCOUNT" in text_upper,
        
        # Secondary: Full bank name
        "AXIS BANK LTD" in text_upper,
        
        # Tertiary: Registered office indicator
        ("REGISTERED OFFICE" in text_upper and "AXIS BANK" in text_upper),
        
        # Tertiary: Known registered office location
        ("TRISHUL" in text_upper and "AXIS" in text_upper),
    ]
    
    # Require at least 2 positive indicators for confident detection
    return sum(indicators) >= 2


def detect_hdfc_bank(text: str) -> bool:
    """
    Detect HDFC Bank statements
    
    Key Indicators:
    - Bank name: "HDFC BANK" or "HDFC BANK LIMITED"
    - IFSC pattern: HDFC followed by 7 digits
    - Unique columns: "Narration" + "Chq./Ref.No."
    - Column: "Value Dt" + "Withdrawal Amt."
    - Registered office: "Senapati Bapat Marg, Lower Parel"
    
    Args:
        text: Extracted text from PDF
        
    Returns:
        True if text appears to be from HDFC Bank statement
    """
    text_upper = text.upper()
    
    indicators = [
        # Primary: Bank name
        "HDFC BANK" in text_upper,
        
        # Primary: IFSC code (HDFC = HDFC Bank)
        bool(re.search(r'HDFC\d{7}', text)),
        
        # Secondary: Unique column combination
        ("NARRATION" in text_upper and "CHQ./REF.NO" in text_upper),
        
        # Secondary: Unique column format
        ("VALUE DT" in text_upper and "WITHDRAWAL AMT" in text_upper),
        
        # Tertiary: Full bank name
        "HDFC BANK LIMITED" in text_upper,
        
        # Tertiary: Known registered office location
        ("SENAPATI BAPAT MARG" in text_upper and "LOWER PAREL" in text_upper),
        
        # Tertiary: Statement structure
        ("STATEMENT OF ACCOUNT" in text_upper and "HDFC" in text_upper),
    ]
    
    # Require at least 2 positive indicators
    return sum(indicators) >= 2


def detect_sbi(text: str) -> bool:
    """
    Detect State Bank of India statements
    
    Key Indicators:
    - Bank name: "STATE BANK OF INDIA"
    - IFSC pattern: SBIN followed by 7 digits
    - Unique codes: "WDL TFR" (withdrawal) + "DEP TFR" (deposit)
    - Header: "STATEMENT OF ACCOUNT" with SBI context
    - Fields: "CIF NUMBER" + "Branch Name"
    - Account number: 11 digits
    
    Args:
        text: Extracted text from PDF
        
    Returns:
        True if text appears to be from SBI statement
    """
    text_upper = text.upper()
    
    indicators = [
        # Primary: Bank name
        "STATE BANK OF INDIA" in text_upper,
        
        # Primary: IFSC code (SBIN = State Bank of India)
        bool(re.search(r'SBIN\d{7}', text)),
        
        # Secondary: Unique transaction codes
        ("WDL TFR" in text_upper and "DEP TFR" in text_upper),
        
        # Secondary: Statement header with context
        ("STATEMENT OF ACCOUNT" in text_upper and "STATE BANK" in text_upper),
        
        # Tertiary: Unique field combination
        ("BRANCH NAME" in text_upper and "CIF NUMBER" in text_upper),
        
        # Tertiary: IFSC mentioned with SBIN
        ("ACCOUNT NUMBER" in text_upper and "IFSC CODE" in text_upper and "SBIN" in text),
        
        # Tertiary: SBI account number pattern (11 digits)
        bool(re.search(r'ACCOUNT NUMBER\s*:?\s*\d{11}', text_upper)),
    ]
    
    # Require at least 2 positive indicators
    return sum(indicators) >= 2


def detect_icici_bank(text: str) -> bool:
    """
    Detect ICICI Bank statements
    
    Key Indicators:
    - Bank name: "ICICI BANK"
    - IFSC pattern: ICIC followed by 7 digits
    - Unique header: "DETAILED STATEMENT"
    - Unique phrase: "Transaction Date from" + "Transaction Remarks"
    - Column: "Withdrawal Amount(INR)" or "Deposit Amount(INR)"
    - Account number: 12 digits
    
    Args:
        text: Extracted text from PDF
        
    Returns:
        True if text appears to be from ICICI Bank statement
    """
    text_upper = text.upper()
    
    indicators = [
        # Primary: Bank name
        "ICICI BANK" in text_upper,
        
        # Primary: IFSC code (ICIC = ICICI Bank)
        bool(re.search(r'ICIC\d{7}', text)),
        
        # Secondary: Very unique header (rarely used by other banks)
        "DETAILED STATEMENT" in text_upper,
        
        # Secondary: Unique phrase combination
        ("TRANSACTION DATE FROM" in text_upper and "TRANSACTION REMARKS" in text_upper),
        
        # Tertiary: Unique column format with (INR)
        ("WITHDRAWAL AMOUNT(INR)" in text_upper or "DEPOSIT AMOUNT(INR)" in text_upper),
        
        # Tertiary: Context check
        ("ICICI" in text_upper and "DETAILED" in text_upper),
        
        # Tertiary: ICICI account number pattern (12 digits)
        bool(re.search(r'ACCOUNT NUMBER\s*\d{12}', text_upper)),
    ]
    
    # Require at least 2 positive indicators
    return sum(indicators) >= 2


def detect_bank(pdf_path: str) -> Optional[str]:
    """
    Detect which bank a PDF statement belongs to
    
    This function is completely generalized and does not rely on:
    - Specific branch names or codes
    - Account holder names
    - Account numbers (except for length patterns)
    - Specific addresses (except registered office patterns)
    - Statement periods or dates
    
    Args:
        pdf_path: Path to the bank statement PDF file
        
    Returns:
        One of: "SBI", "AXIS", "ICICI", "HDFC", or None if unrecognized
        
    Example:
        >>> bank = detect_bank("/path/to/statement.pdf")
        >>> print(f"Detected: {bank}")
        Detected: AXIS
    """
    
    # Extract text from first 3 pages (sufficient for detection)
    text = extract_text_from_pdf(pdf_path, num_pages=3)
    
    # Return None if PDF is empty or unreadable
    if not text or len(text.strip()) < 100:
        return None
    
    # Run detection for each bank
    bank_checks = {
        "AXIS": detect_axis_bank(text),
        "HDFC": detect_hdfc_bank(text),
        "SBI": detect_sbi(text),
        "ICICI": detect_icici_bank(text),
    }
    
    # Find all matching banks
    matching_banks = [bank for bank, matches in bank_checks.items() if matches]
    
    # Single match - confident detection
    if len(matching_banks) == 1:
        return matching_banks[0]
    
    # Multiple matches - use tiebreaker based on most unique indicators
    elif len(matching_banks) > 1:
        text_upper = text.upper()
        
        # Priority order based on uniqueness of identifiers
        # (Most unique indicators first)
        if "DETAILED STATEMENT" in text_upper and "ICICI" in text_upper:
            return "ICICI"  # "DETAILED STATEMENT" is very unique to ICICI
        elif "STATEMENT OF AXIS ACCOUNT" in text_upper:
            return "AXIS"  # This exact phrase only appears in Axis statements
        elif "WDL TFR" in text_upper and "DEP TFR" in text_upper and "STATE BANK" in text_upper:
            return "SBI"  # WDL TFR/DEP TFR codes are unique to SBI
        elif "NARRATION" in text_upper and "CHQ./REF.NO" in text_upper and "HDFC" in text_upper:
            return "HDFC"  # This column combination is unique to HDFC
        
        # If tiebreaker fails, return first match
        return matching_banks[0]
    
    # No matches found
    return None


# Utility function for debugging
def get_detection_details(pdf_path: str) -> dict:
    """
    Get detailed detection information for debugging
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        Dictionary with detection results for each bank
    """
    text = extract_text_from_pdf(pdf_path, num_pages=3)
    
    if not text:
        return {"error": "Could not extract text from PDF"}
    
    return {
        "AXIS": detect_axis_bank(text),
        "HDFC": detect_hdfc_bank(text),
        "SBI": detect_sbi(text),
        "ICICI": detect_icici_bank(text),
        "text_length": len(text),
        "detected_bank": detect_bank(pdf_path)
    }