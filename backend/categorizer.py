# categorizer.py
"""
Optimized Transaction Categorizer Module
Uses multiple strategies to categorize bank transactions
"""

import re
from typing import Dict, List, Tuple, Optional


class TransactionCategorizer:
    def __init__(self):
        # Primary keyword database - exact matches for known vendors
        self.category_database = {
            "Food & Dining": {
                "primary": [
                    "swiggy", "zomato", "ubereats", "dominos", "pizza hut",
                    "mcdonald", "kfc", "subway", "burger king", "starbucks",
                    "dunkin", "baskin", "bikanervala", "haldiram", "cafe coffee day",
                    "barista", "chaayos", "wow momo", "faasos", "behrouz",
                    "oven story", "fresh menu", "box8", "licious", "country delight",
                    "kitchen", "kitch", "kitche", "kitc", "tapri", "restaurant", "restaur",
                    "pizz", "pizza", "burg", "burger", "biryani", "biryan", "chai", "chay",
                    "dhaba", "cafe", "coffee", "coffe", "tea", "sandwich", "sandwic", "devyani","rest"
                ],
                "patterns": [
                    r"kitchen", r"kitch", r"kitche", r"kitc", r"tapri", 
                    r"restaurant", r"restaur", r"cafe", r"bakery", r"food", 
                    r"pizz", r"pizza", r"burg", r"burger", r"biryani", r"biryan",
                    r"dhaba", r"eatery", r"dine", r"dining"
                ]
            },
            "Entertainment": {
                "primary": [
                    "spotify", "netflix", "amazon prime", "prime video", "hotstar",
                    "disney", "youtube premium", "jio cinema", "zee5", "sony liv",
                    "voot", "bookmyshow", "bms", "paytm movies", "pvr", "inox",
                    "cinepolis", "apple music", "gaana", "wynk", "jiosaavn", "play", "cinema"
                ],
                "patterns": [r"cinema", r"movie", r"theatre", r"gaming", r"music"]
            },
            "Transportation": {
                "primary": [
                    "uber", "ola", "rapido", "bounce", "vogo", "yulu", "lime",
                    "metro", "irctc", "redbus", "goibibo", "makemytrip", "mmt",
                    "indigo", "spicejet", "air india", "vistara", "go first",
                    "rail yatri", "bus", "cab", "taxi"
                ],
                "patterns": [r"transport", r"travel", r"parking", r"toll", r"fastag"]
            },
            "Shopping": {
                "primary": [
                    "amazon", "flipkart", "myntra", "ajio", "nykaa", "meesho",
                    "snapdeal", "shoppers stop", "reliance", "big bazaar", "dmart",
                    "westside", "lifestyle", "pantaloons", "max fashion", "zara",
                    "h&m", "decathlon", "croma", "vijay sales", "reliance digital", "zara"
                ],
                "patterns": [r"shopping", r"retail", r"store", r"mall", r"mart"]
            },
            "Groceries & Essentials": {
                "primary": [
                    "blinkit", "zepto", "swiggy instamart", "instamart", "dunzo",
                    "big basket", "bigbasket", "grofers", "blinkit", "jiomart",
                    "dmart ready", "nature's basket", "milk basket"
                ],
                "patterns": [r"grocery", r"groceries", r"essentials", r"supermarket"]
            },
            "Utilities": {
                "primary": [
                    "electricity", "water", "gas", "lpg", "broadband", "wifi",
                    "jio fiber", "airtel", "vodafone", "vi", "bsnl", "tata sky",
                    "dish tv", "sun direct", "recharge", "postpaid", "prepaid",
                    "bill payment", "paytm electricity", "cesc", "adani", "tata power"
                ],
                "patterns": [r"bill", r"utility", r"payment", r"electric", r"telecom"]
            },
            "Healthcare": {
                "primary": [
                    "pharmacy", "hospital", "clinic", "apollo", "fortis", "max healthcare",
                    "medplus", "netmeds", "pharmeasy", "1mg", "practo", "doctor",
                    "diagnostic", "pathology", "dental", "physiotherapy", "lab", "chem"
                ],
                "patterns": [r"medical", r"health", r"hospital", r"clinic", r"pharma"]
            },
            "Rent": {
                "primary": ["rent", "lease", "housing", "apartment", "flat", "nobroker", "magicbricks"],
                "patterns": [r"rent", r"lease", r"housing"]
            },
            "Fuel": {
                "primary": [
                    "petrol", "diesel", "fuel", "indian oil", "ioc", "bharat petroleum",
                    "bpcl", "hpcl", "hindustan petroleum", "hp petrol", "shell", "essar",
                    "reliance petroleum", "nayara"
                ],
                "patterns": [r"petrol", r"diesel", r"fuel", r"cng"]
            },
            "Education": {
                "primary": [
                    "school", "college", "university", "coursera", "udemy", "byju",
                    "unacademy", "vedantu", "toppr", "upgrad", "simplilearn",
                    "great learning", "fees", "tuition", "coaching"
                ],
                "patterns": [r"education", r"learning", r"course", r"training", r"fees"]
            },
            "Logistics": {
                "primary": [
                    "mak logistics", "delhivery", "bluedart", "dtdc", "ecom express",
                    "fedex", "dhl", "courier", "shipping", "india post"
                ],
                "patterns": [r"logistics", r"courier", r"delivery", r"shipping"]
            },
            "Insurance": {
                "primary": [
                    "lic", "hdfc life", "icici prudential", "max life", "sbi life",
                    "bajaj allianz", "tata aia", "insurance", "policy premium"
                ],
                "patterns": [r"insurance", r"premium", r"policy"]
            },
            "Investments": {
                "primary": [
                    "zerodha", "groww", "upstox", "angel one", "paytm money",
                    "mutual fund", "sip", "stocks", "equity", "crypto", "wazirx",
                    "coinswitch", "coindcx"
                ],
                "patterns": [r"investment", r"trading", r"demat", r"mutual fund"]
            },
            "Personal Care": {
                "primary": [
                    "salon", "spa", "grooming", "lakme", "jawed habib", "naturals",
                    "urban company", "urbanclap", "gym", "fitness", "cult fit",
                    "cut", "haircut", "hair cut", "barber", "shave"
                ],
                "patterns": [
                    r"salon", r"spa", r"beauty", r"grooming", r"fitness", r"gym",
                    r"\bcut\b", r"haircut", r"hair cut", r"barber"
                ]
            },
            "Government": {
                "primary": [
                    "income tax", "gst", "challan", "e-filing", "passport",
                    "aadhaar", "pan", "government", "municipal", "property tax"
                ],
                "patterns": [r"tax", r"government", r"govt", r"municipal", r"challan"]
            }
        }
        
        # Amount-based heuristics (amount ranges that suggest categories)
        self.amount_heuristics = {
            # "Rent": (5000, 50000),  # Typical rent range
            "Utilities": (100, 1000),  # Typical utility bills
            # "Fuel": (500, 5000),  # Typical fuel refills
        }
        
        # Transaction type patterns
        self.transaction_type_patterns = {
            "ATM": "Cash Withdrawal",
            "NEFT": "Bank Transfer",
            "IMPS": "Bank Transfer",
            "RTGS": "Bank Transfer"
        }
        
        # Common UPI handles that indicate category
        self.upi_handle_mapping = {
            "paytm": "Digital Wallet",
            "phonepe": "Digital Wallet",
            "googlepay": "Digital Wallet",
            "amazonpay": "Digital Wallet",
            "mobikwik": "Digital Wallet"
        }
        
        # Compile regex patterns for efficiency
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Pre-compile regex patterns for better performance"""
        self.compiled_patterns = {}
        for category, data in self.category_database.items():
            if "patterns" in data:
                self.compiled_patterns[category] = [
                    re.compile(pattern, re.IGNORECASE) for pattern in data["patterns"]
                ]
    
    def normalize_text(self, text: str) -> str:
        """Normalize text for comparison"""
        if not text:
            return ""
        # Remove special characters but keep spaces
        text = re.sub(r'[^\w\s]', ' ', text)
        return text.lower().strip()
    
    def extract_keywords(self, text: str) -> List[str]:
        """Extract meaningful keywords from text"""
        normalized = self.normalize_text(text)
        # Remove common words that don't help categorization
        stop_words = {'ltd', 'limited', 'private', 'pvt', 'india', 'pay', 'payment', 'sent', 'bank'}
        words = [w for w in normalized.split() if w not in stop_words and len(w) > 2]
        return words
    
    def categorize_by_keywords(self, payee: str) -> Optional[str]:
        """Primary categorization: Match against known keywords"""
        normalized_payee = self.normalize_text(payee)
        
        # Check primary keywords first (exact substring match)
        for category, data in self.category_database.items():
            for keyword in data.get("primary", []):
                if keyword in normalized_payee:
                    return category
        
        return None
    
    def categorize_swiggy_by_amount(self, payee: str, amount: float) -> Optional[str]:
        """
        Special rule for Swiggy: categorize based on order size
        Small orders (< ₹200) → Groceries (likely Instamart)
        Large orders (≥ ₹200) → Food & Dining (likely food delivery)
        """
        normalized_payee = self.normalize_text(payee)
        
        if "swiggy" in normalized_payee:
            abs_amount = abs(amount)
            # Check for explicit "instamart" first
            if "instamart" in normalized_payee:
                return "Groceries & Essentials"
            # Amount-based categorization
            elif abs_amount < 200:
                return "Groceries & Essentials"
            else:
                return "Food & Dining"
        
        return None
    
    def categorize_by_patterns(self, payee: str, description: str) -> Optional[str]:
        """Secondary categorization: Use regex patterns"""
        combined_text = self.normalize_text(f"{payee} {description}")
        
        for category, patterns in self.compiled_patterns.items():
            for pattern in patterns:
                if pattern.search(combined_text):
                    return category
        
        return None
    
    def categorize_by_amount(self, amount: float, direction: str) -> Optional[str]:
        """Tertiary categorization: Use amount heuristics for debits"""
        if direction != "debit":
            return None
        
        abs_amount = abs(amount)
        
        for category, (min_amt, max_amt) in self.amount_heuristics.items():
            if abs_amount<=100:
                return "Micro-Transactons (Amount-based)"
            if min_amt <= abs_amount <= max_amt:
                # Return with lower confidence - mark for review
                return f"{category} (Amount-based)"
        
        return None
    
    def categorize_by_transaction_type(self, transaction_type: str) -> Optional[str]:
        """Categorize based on transaction type"""
        transaction_type_upper = transaction_type.upper()
        return self.transaction_type_patterns.get(transaction_type_upper)
    
    def categorize_by_upi_handle(self, description: str) -> Optional[str]:
        """Check UPI handle in raw description"""
        normalized = self.normalize_text(description)
        for handle, category in self.upi_handle_mapping.items():
            if handle in normalized:
                return category
        return None
    
    def detect_person_to_person(self, payee: str) -> bool:
        """
        Detect if transaction is person-to-person (P2P)
        Returns True if payee looks like a person's name
        """
        normalized = self.normalize_text(payee)
        words = normalized.split()
        
        # Heuristics for P2P:
        # 1. Payee has 2-3 words (typical name format)
        # 2. No common merchant indicators
        # 3. First word is capitalized in original (proper noun)
        merchant_indicators = ['pvt', 'ltd', 'limited', 'private', 'services', 'india', 'technologies']
        
        if 2 <= len(words) <= 3:
            has_merchant_indicator = any(indicator in normalized for indicator in merchant_indicators)
            if not has_merchant_indicator:
                return True
        
        return False
    
    def categorize_transaction(self, transaction: Dict) -> Tuple[str, int]:
        """
        Categorize a single transaction using multiple strategies
        Returns: (category, confidence_score)
        Confidence: 100 = exact match, 80 = pattern match, 60 = heuristic, 40 = guessed
        """
        payee = transaction.get("payee", "")
        description = transaction.get("raw_description", "")
        amount = transaction.get("amount", 0)
        direction = transaction.get("direction", "")
        transaction_type = transaction.get("transaction_type", "")
        
        # FIRST: Check if transaction is credit (money received)
        # Use amount to determine if credited or debited
        if amount > 0:
            return "Income/Credit", 100
        
        # From here on, we only process DEBITS (negative amounts)
        
        # Special rule: Swiggy amount-based categorization
        swiggy_category = self.categorize_swiggy_by_amount(payee, amount)
        if swiggy_category:
            return swiggy_category, 100
        
        # Strategy 1: Keyword matching (highest confidence)
        category = self.categorize_by_keywords(payee)
        if category:
            return category, 100
        
        # Strategy 2: Pattern matching
        category = self.categorize_by_patterns(payee, description)
        if category:
            return category, 80
        
        # Strategy 3: Check if it's P2P transfer

        # if self.detect_person_to_person(payee):
        #     return "Personal Transfer (P2P)", 90
        
        # Strategy 4: Transaction type categorization
        category = self.categorize_by_transaction_type(transaction_type)
        if category:
            return category, 70
        
        # Strategy 5: UPI handle detection
        # category = self.categorize_by_upi_handle(description)
        # if category:
        #     return category, 60
        
        # Strategy 6: Amount-based heuristics (lowest confidence)
        category = self.categorize_by_amount(amount, direction)
        if category:
            return category, 40
        
        # No match found
        return "Untracked", 0
    
    def process_transactions(self, data: Dict) -> Dict:
        """
        Process all transactions and add category field with confidence
        """
        categorized_data = data.copy()
        
        for transaction in categorized_data.get("transactions", []):
            category, confidence = self.categorize_transaction(transaction)
            transaction["category"] = category
            transaction["confidence"] = confidence
        
        return categorized_data
    
    def get_category_summary(self, data: Dict) -> Dict[str, float]:
        """Get summary of spending by category (debits only)"""
        category_totals = {}
        
        for transaction in data.get("transactions", []):
            category = transaction.get("category", "Untracked")
            amount = transaction.get("amount", 0)
            
            # Only count debits (negative amounts) - skip credits
            if amount < 0:
                if category not in category_totals:
                    category_totals[category] = 0
                category_totals[category] += abs(amount)
        
        return category_totals
    
    def get_income_summary(self, data: Dict) -> float:
        """Get total income (credits only)"""
        total_income = 0
        
        for transaction in data.get("transactions", []):
            amount = transaction.get("amount", 0)
            
            # Only count credits (positive amounts)
            if amount > 0:
                total_income += amount
        
        return total_income
    
    def get_untracked_analysis(self, data: Dict) -> List[Dict]:
        """
        Analyze untracked transactions to help improve categorization
        Returns list of untracked transactions with extracted keywords
        """
        untracked = []
        
        for transaction in data.get("transactions", []):
            if transaction.get("category") == "Untracked" or transaction.get("confidence", 0) == 0:
                payee = transaction.get("payee", "")
                keywords = self.extract_keywords(payee)
                untracked.append({
                    "payee": payee,
                    "amount": transaction.get("amount"),
                    "keywords": keywords,
                    "raw_description": transaction.get("raw_description", "")
                })
        
        return untracked
    
    def get_low_confidence_transactions(self, data: Dict, threshold: int = 60) -> List[Dict]:
        """
        Get transactions with confidence below threshold for review
        """
        low_confidence = []
        
        for transaction in data.get("transactions", []):
            confidence = transaction.get("confidence", 0)
            if 0 < confidence < threshold:
                low_confidence.append({
                    "payee": transaction.get("payee"),
                    "category": transaction.get("category"),
                    "confidence": confidence,
                    "amount": transaction.get("amount")
                })
        
        return low_confidence