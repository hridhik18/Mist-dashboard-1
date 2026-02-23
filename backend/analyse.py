#!/usr/bin/env python3
"""
Transaction Analysis Module
Uses LLM (Google Gemini) for recategorization and financial health scoring

WORKING VERSION: Uses models/gemini-2.0-flash (confirmed working)
"""

import os
import json
import sys
from datetime import datetime
from typing import Dict, List, Any
from pathlib import Path

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    # Look for .env in current directory, parent, and grandparent
    current_dir = Path(__file__).resolve().parent
    env_locations = [
        current_dir / '.env',           # Same directory
        current_dir.parent / '.env',    # Parent directory (backend/)
        current_dir.parent.parent / '.env',  # Grandparent (root/)
    ]
    
    env_loaded = False
    for env_path in env_locations:
        if env_path.exists():
            load_dotenv(env_path)
            print(f"✅ Loaded .env from: {env_path}")
            env_loaded = True
            break
    
    if not env_loaded:
        print("⚠️  No .env file found, will use environment variables")
except ImportError:
    print("⚠️  python-dotenv not installed. Install with: pip install python-dotenv")
    print("    Will try to use environment variables directly")

# Use the google-genai package
try:
    from google import genai
    print("✅ Using google-genai package")
except ImportError:
    print("❌ Please install: pip install google-genai")
    sys.exit(1)

# Import local modules
from categorizer import TransactionCategorizer
from mathematical_insights import generate_all_insights


class TransactionAnalyzer:
    """Main analyzer class that orchestrates LLM-based analysis"""
    
    def __init__(self, api_key: str = None):
        """Initialize with Gemini API key"""
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found. Set it as environment variable or pass it to constructor.")
        
        # Configure Gemini with new SDK
        self.client = genai.Client(api_key=self.api_key)
        
        # Initialize categorizer
        self.categorizer = TransactionCategorizer()
        
        # CORRECT MODEL NAMES (based on your API's available models)
        # Using models/ prefix as required by the API
        self.models_to_try = [
            'models/gemini-2.0-flash',        # Fast, free tier
            'models/gemini-2.0-flash-lite',   # Lighter version
            'models/gemini-2.5-flash',        # Latest stable
        ]
        self.active_model_name = None
    
    def _get_model(self) -> str:
        """Get an active Gemini model name"""
        if self.active_model_name:
            return self.active_model_name
        
        for model_name in self.models_to_try:
            try:
                print(f"🔄 Trying model: {model_name}...")
                # Test it with a simple prompt
                response = self.client.models.generate_content(
                    model=model_name,
                    contents="Say 'OK'"
                )
                if response.text:
                    print(f"✅ Using model: {model_name}")
                    self.active_model_name = model_name
                    return model_name
            except Exception as e:
                error_msg = str(e)
                # Show concise error
                if '404' in error_msg:
                    print(f"⚠️  Model {model_name} not available")
                elif 'PERMISSION_DENIED' in error_msg or '403' in error_msg:
                    print(f"⚠️  Model {model_name} requires upgrade")
                else:
                    print(f"⚠️  Model {model_name} failed: {error_msg[:60]}")
                continue
        
        raise Exception(
            "❌ All models failed. Please check:\n"
            "1. API key is valid\n"
            "2. Free tier quota not exhausted\n"
            "3. Network connectivity"
        )
    
    def get_valid_categories(self) -> List[str]:
        """Get list of valid categories from categorizer"""
        return list(self.categorizer.category_database.keys()) + [
            "Rent", "Fuel", "Cash Withdrawal", "Bank Transfer", 
            "Digital Wallet", "Investments", "Government", "Untracked"
        ]
    
    def recategorize_low_confidence_transactions(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Recategorize transactions with confidence < 65 using LLM
        """
        print("\n" + "="*80)
        print("🏷️  STEP 1: RECATEGORIZING LOW-CONFIDENCE TRANSACTIONS")
        print("="*80)
        
        transactions = data.get('transactions', [])
        
        # Filter low confidence transactions
        low_confidence_txns = [
            txn for txn in transactions 
            if txn.get('confidence', 0) < 65 and txn.get('direction') == 'debit'
        ]
        
        if not low_confidence_txns:
            print("✅ No low-confidence transactions to recategorize!")
            return data
        
        print(f"📊 Found {len(low_confidence_txns)} low-confidence transactions")
        
        # Prepare data for LLM
        valid_categories = self.get_valid_categories()
        
        # Create prompt
        prompt = self._create_recategorization_prompt(low_confidence_txns, valid_categories)
        
        # Call LLM
        try:
            model_name = self._get_model()
            print("🤖 Sending to LLM for recategorization...")
            
            response = self.client.models.generate_content(
                model=model_name,
                contents=prompt
            )
            result_text = response.text.strip()
            
            # Parse LLM response
            recategorized = self._parse_recategorization_response(result_text, low_confidence_txns)
            
            # Update original data
            updated_data = data.copy()
            for i, txn in enumerate(updated_data['transactions']):
                txn_id = f"{txn['date']}_{txn['payee']}_{txn['amount']}"
                if txn_id in recategorized:
                    updated_data['transactions'][i]['category'] = recategorized[txn_id]['category']
                    updated_data['transactions'][i]['confidence'] = 100  # LLM categorized
            
            print(f"✅ Recategorized {len(recategorized)} transactions")
            return updated_data
            
        except Exception as e:
            print(f"❌ Error during recategorization: {str(e)}")
            print("⚠️  Continuing with original categories...")
            return data
    
    def _create_recategorization_prompt(self, transactions: List[Dict], valid_categories: List[str]) -> str:
        """Create prompt for LLM recategorization"""
        
        # Format transactions for LLM
        txn_list = []
        for i, txn in enumerate(transactions, 1):
            txn_list.append(
                f"{i}. Payee: {txn['payee']}, Amount: ₹{abs(txn['amount'])}, "
                f"Current Category: {txn.get('category', 'Unknown')}, "
                f"Description: {txn.get('raw_description', 'N/A')}"
            )
        
        prompt = f"""You are a financial transaction categorization expert. Categorize these transactions into the most appropriate category.

VALID CATEGORIES (choose ONLY from these):
{', '.join(valid_categories)}

TRANSACTIONS TO CATEGORIZE:
{chr(10).join(txn_list)}

RULES:
1. Use ONLY the categories listed above
2. Choose the most specific category that fits
3. For unclear transactions, use "Untracked"
4. Consider payee name, amount, and description
5. Common patterns:
   - Restaurant/cafe names → Food & Dining
   - Small amounts at unknown vendors → Micro-Transactons (Amount-based)
   - Person names (2-3 words) → Utilities (Amount-based)
   - Cinema/theater → Entertainment
   - Salon/barber → Personal Care

OUTPUT FORMAT (one line per transaction, STRICTLY follow this format):
1|Category Name
2|Category Name
3|Category Name
...

Example:
1|Food & Dining
2|Entertainment
3|Utilities

Do NOT add any explanations or extra text. Just the number|category format."""

        return prompt
    
    def _parse_recategorization_response(self, response: str, transactions: List[Dict]) -> Dict[str, Dict]:
        """Parse LLM response and map to transactions"""
        
        recategorized = {}
        
        # Split by lines
        lines = response.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or '|' not in line:
                continue
            
            try:
                # Parse format: "1|Category Name"
                parts = line.split('|', 1)
                if len(parts) != 2:
                    continue
                
                idx = int(parts[0].strip()) - 1  # Convert to 0-indexed
                category = parts[1].strip()
                
                if 0 <= idx < len(transactions):
                    txn = transactions[idx]
                    txn_id = f"{txn['date']}_{txn['payee']}_{txn['amount']}"
                    recategorized[txn_id] = {
                        'category': category,
                        'payee': txn['payee']
                    }
            except (ValueError, IndexError) as e:
                continue
        
        return recategorized
    
    def calculate_financial_health_score(self, insights: Dict[str, Any]) -> str:
        """
        Calculate financial health score using mathematical insights
        """
        print("\n" + "="*80)
        print("💯 STEP 3: CALCULATING FINANCIAL HEALTH SCORE")
        print("="*80)
        
        prompt = self._create_health_score_prompt(insights)
        
        try:
            model_name = self._get_model()
            print("🤖 Analyzing financial health...")
            
            response = self.client.models.generate_content(
                model=model_name,
                contents=prompt
            )
            health_report = response.text.strip()
            
            print("✅ Health score calculated!")
            return health_report
            
        except Exception as e:
            print(f"❌ Error calculating health score: {str(e)}")
            return f"Error: {str(e)}"
    
    def _create_health_score_prompt(self, insights: Dict[str, Any]) -> str:
        """Create prompt for financial health score calculation"""
        
        # Extract key metrics
        savings_analysis = insights.get('savings_analysis', {})
        balance_info = {
            'opening': insights.get('opening_balance', 0),
            'closing': insights.get('closing_balance', 0),
            'minimum': insights.get('minimum_balance', 0),
            'maximum': insights.get('maximum_balance', 0),
            'average': insights.get('average_balance', 0)
        }
        
        prompt = f"""You are a financial health expert. Calculate a comprehensive financial health score and provide actionable insights.

FINANCIAL DATA:
=================

BALANCE METRICS:
- Opening Balance: ₹{balance_info['opening']:,.2f}
- Closing Balance: ₹{balance_info['closing']:,.2f}
- Minimum Balance: ₹{balance_info['minimum']:,.2f}
- Maximum Balance: ₹{balance_info['maximum']:,.2f}
- Average Balance: ₹{balance_info['average']:,.2f}

INCOME & SPENDING:
- Total Income: ₹{savings_analysis.get('total_income', 0):,.2f}
- Total Spent: ₹{savings_analysis.get('total_spent', 0):,.2f}
- Savings: ₹{savings_analysis.get('savings', 0):,.2f}
- Savings Rate: {savings_analysis.get('savings_percentage', 0):.2f}%

SPENDING PATTERNS BY WEEKDAY:
{json.dumps(insights.get('daily_average_expenditure', {}), indent=2)}

MONTHLY SPENDING:
{json.dumps(insights.get('monthly_spend', {}), indent=2)}

10-DAY PERIOD SPENDING:
{json.dumps(insights.get('ten_day_spend', {}), indent=2)}

MERCHANT-WISE SPENDING (Top Brands):
{json.dumps(insights.get('merchant_wise_expenditure', {}), indent=2)}

MICRO TRANSACTIONS:
{json.dumps(insights.get('micro_transactions', {}), indent=2)}

TOP 3 MOST FREQUENT PAYEES:
{json.dumps(insights.get('most_frequent_payees', []), indent=2)}


CALCULATE A FINANCIAL HEALTH SCORE (0-100) based on:

1. Savings Rate (35% weight):
   - Excellent: >40% = 35 points
   - Good: 25-40% = 25-35 points
   - Average: 15-25% = 15-25 points
   - Poor: <15% = 0-15 points

2. Balance Stability (20% weight):
   - Check minimum vs average balance
   - Lower fluctuation = better score
   - Formula: 20 * (min_balance / average_balance)

3. Spending Consistency (15% weight):
   - Analyze 10-day period variance
   - More consistent = better score

4. Idle Money Optimization (15% weight):
   - Excess idle cash: average_balance - (2 * monthly_spend)
   - Lower excess = better optimization

5. Essential vs Discretionary Spending (15% weight):
   - Essential: Groceries, Healthcare, Utilities, Rent
   - Discretionary: Entertainment, Shopping, Food & Dining
   - Better ratio = higher score


OUTPUT FORMAT:

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💯 FINANCIAL HEALTH SCORE: XX/100
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📊 SCORE BREAKDOWN:
  • Savings Rate: XX/35 points ({savings_analysis.get('savings_percentage', 0):.1f}% savings rate)
  • Balance Stability: XX/20 points
  • Spending Consistency: XX/15 points
  • Idle Money Optimization: XX/15 points
  • Essential vs Discretionary: XX/15 points

💡 ONE-LINE SUMMARY:
[Single sentence explaining the overall financial health]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
💰 IDLE MONEY ANALYSIS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Current Status:
  • Average Daily Balance: ₹{balance_info['average']:,.2f}
  • Recommended Buffer: ₹[2x monthly spend]
  • Excess Idle Cash: ₹[calculate]

💡 RECOMMENDATION:
[2-3 lines on what to do with idle money - FDs, liquid funds, etc.]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📈 SPENDING INSIGHTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Weekday vs Weekend:
[Compare average spending patterns]

Peak Spending Day:
[Which day and why - based on data]

Monthly Distribution:
[Comment on 10-day spending pattern - front-loaded/back-loaded/balanced]

Merchant Concentration:
[Top 3 merchants and if there's over-reliance on any]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔮 FUTURE PROJECTION (if current pattern continues)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

6-Month Savings: ₹[calculate based on current savings rate]
1-Year Savings: ₹[calculate]
Financial Position: [2-line realistic assessment]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🎯 TOP 3 ACTIONABLE RECOMMENDATIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. [Most critical action with specific numbers]
2. [Second priority]
3. [Third priority]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Be specific with numbers. Use the actual data provided. Make recommendations realistic and actionable."""

        return prompt
    
    def get_structured_health_score(self, insights: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get financial health score in structured format for frontend
        Returns: {"score": int, "label": str, "factors": [str, str, str]}
        """
        print("\n🤖 Generating structured health score...")
        
        savings_analysis = insights.get('savings_analysis', {})
        balance_info = {
            'opening': insights.get('opening_balance', 0),
            'closing': insights.get('closing_balance', 0),
            'minimum': insights.get('minimum_balance', 0),
            'maximum': insights.get('maximum_balance', 0),
            'average': insights.get('average_balance', 0)
        }
        
        # Create specific prompt for structured output
        prompt = f"""Analyze this financial data and respond ONLY with valid JSON. No other text.

FINANCIAL DATA:
- Total Income: ₹{savings_analysis.get('total_income', 0):,.2f}
- Total Spent: ₹{savings_analysis.get('total_spent', 0):,.2f}
- Savings: ₹{savings_analysis.get('savings', 0):,.2f}
- Savings Rate: {savings_analysis.get('savings_percentage', 0):.2f}%
- Average Balance: ₹{balance_info['average']:,.2f}
- Minimum Balance: ₹{balance_info['minimum']:,.2f}
- Transactions: {insights.get('transaction_count', 0)}

Calculate a financial health score (0-100) and respond ONLY with this exact JSON format, no markdown, no extra text:
{{"score": <number 0-100>, "label": "<Good|Fair|Poor>", "factors": ["<factor1>", "<factor2>", "<factor3>"]}}

Examples of good factors:
- "Consistent savings rate above 25%"
- "Low debt-to-income ratio"
- "Diversified spending pattern"
- "Stable balance throughout month"
- "Minimal idle cash"
- "Strong income vs expenses"

Make sure to pick 3 realistic factors based on the data."""

        try:
            model_name = self._get_model()
            response = self.client.models.generate_content(
                model=model_name,
                contents=prompt
            )
            
            response_text = response.text.strip()
            
            # Try to parse JSON from response
            import json
            try:
                # Find JSON in response (might have extra text)
                start = response_text.find('{')
                end = response_text.rfind('}') + 1
                if start != -1 and end > start:
                    json_str = response_text[start:end]
                    result = json.loads(json_str)
                    
                    # Validate structure
                    if 'score' in result and 'label' in result and 'factors' in result:
                        print(f"✅ Health Score: {result['score']}/100 ({result['label']})")
                        return result
            except json.JSONDecodeError:
                pass
            
            # Fallback if JSON parsing fails
            print("⚠️  Using fallback health score calculation")
            savings_pct = savings_analysis.get('savings_percentage', 0)
            
            if savings_pct > 30:
                score, label = 80, "Good"
            elif savings_pct > 20:
                score, label = 65, "Fair"
            else:
                score, label = 45, "Poor"
            
            return {
                "score": score,
                "label": label,
                "factors": [
                    f"Savings rate at {savings_pct:.1f}%",
                    f"Spending across {len(insights.get('merchant_wise_expenditure', {}))} merchants",
                    f"Tracked {insights.get('transaction_count', 0)} transactions"
                ]
            }
            
        except Exception as e:
            print(f"❌ Error generating health score: {str(e)}")
            return {
                "score": 50,
                "label": "Fair",
                "factors": ["Unable to analyze due to error", "Please check backend logs", "Data may be incomplete"]
            }
    
    def get_structured_insights(self, insights: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Generate AI-powered insights in structured format for frontend
        Returns: [{"headline": str, "description": str, "severity": "Positive|Caution|Info"}, ...]
        """
        import json
        print("\n🤖 Generating structured insights...")
        
        savings_analysis = insights.get('savings_analysis', {})
        daily_avg = insights.get('daily_average_expenditure', {})
        merchant_data = insights.get('merchant_wise_expenditure', {})
        
        # Format data for prompt
        daily_avg_str = json.dumps(daily_avg, indent=2)
        top_merchants_str = json.dumps(dict(list(merchant_data.items())[:3]), indent=2)
        micro_txns_str = json.dumps(insights.get('micro_transactions', {}), indent=2)
        
        # Create specific prompt for insights
        prompt = f"""Analyze this financial data and generate insights. Respond ONLY with valid JSON array. No other text.

FINANCIAL DATA:
- Savings Rate: {savings_analysis.get('savings_percentage', 0):.1f}%
- Total Income: ₹{savings_analysis.get('total_income', 0):,.0f}
- Total Spent: ₹{savings_analysis.get('total_spent', 0):,.0f}
- Savings: ₹{savings_analysis.get('savings', 0):,.0f}
- Daily Average: {daily_avg_str}
- Top Merchants: {top_merchants_str}
- Micro Transactions: {micro_txns_str}
- Transactions: {insights.get('transaction_count', 0)}

Generate 5-6 insights. Respond ONLY with this exact JSON format, no markdown, no extra text:
[{{"headline": "<short title>", "description": "<explanation with numbers>", "severity": "<Positive|Caution|Info>"}}]

Severity rules:
- "Positive": Good financial behavior (savings, consistency, growth)
- "Caution": Warning about spending (too much, concerning patterns)
- "Info": Neutral observations (general spending patterns, facts)

Make insights specific to the data provided. Use actual numbers from the data."""

        try:
            model_name = self._get_model()
            response = self.client.models.generate_content(
                model=model_name,
                contents=prompt
            )
            
            response_text = response.text.strip()
            
            # Try to parse JSON from response
            import json
            try:
                # Find JSON array in response
                start = response_text.find('[')
                end = response_text.rfind(']') + 1
                if start != -1 and end > start:
                    json_str = response_text[start:end]
                    result = json.loads(json_str)
                    
                    if isinstance(result, list) and len(result) > 0:
                        # Validate first item has required fields
                        if 'headline' in result[0] and 'description' in result[0] and 'severity' in result[0]:
                            print(f"✅ Generated {len(result)} insights")
                            return result
            except json.JSONDecodeError:
                pass
            
            # Fallback insights
            print("⚠️  Using fallback insights")
            savings_pct = savings_analysis.get('savings_percentage', 0)
            
            fallback = []
            
            if savings_pct > 25:
                fallback.append({
                    "headline": "Strong Savings Momentum",
                    "description": f"You saved ₹{int(savings_analysis.get('savings', 0)):,} — {savings_pct:.1f}% of your income. Keep it up!",
                    "severity": "Positive"
                })
            
            if len(merchant_data) > 0:
                top_merchant = list(merchant_data.items())[0]
                fallback.append({
                    "headline": "Top Spending Category",
                    "description": f"{top_merchant[0]} is your biggest expense with ₹{int(top_merchant[1].get('total', 0)):,}.",
                    "severity": "Info"
                })
            
            fallback.append({
                "headline": "Transactions Analyzed",
                "description": f"Processed {insights.get('transaction_count', 0)} transactions across multiple categories.",
                "severity": "Info"
            })
            
            while len(fallback) < 5:
                fallback.append({
                    "headline": "Financial Overview",
                    "description": f"Total income: ₹{int(savings_analysis.get('total_income', 0)):,}, Total spent: ₹{int(savings_analysis.get('total_spent', 0)):,}",
                    "severity": "Info"
                })
            
            return fallback
            
        except Exception as e:
            print(f"❌ Error generating insights: {str(e)}")
            return [
                {
                    "headline": "Analysis Complete",
                    "description": "Your financial data has been analyzed. Check the insights above.",
                    "severity": "Info"
                }
            ]
    
    def run_complete_analysis(self, json_file: str, output_dir: str = "./output") -> Dict[str, str]:
        """
        Run complete analysis pipeline:
        1. Load JSON
        2. Recategorize low-confidence transactions
        3. Generate mathematical insights
        4. Calculate health score
        """
        print("\n" + "="*80)
        print("🚀 STARTING COMPLETE TRANSACTION ANALYSIS")
        print("="*80)
        
        # Step 1: Load JSON
        print(f"\n📂 Loading: {json_file}")
        try:
            with open(json_file, 'r') as f:
                data = json.load(f)
            print(f"✅ Loaded {data.get('transaction_count', 0)} transactions from {data.get('bank', 'Unknown')}")
        except Exception as e:
            print(f"❌ Error loading JSON: {str(e)}")
            return {}
        
        # Step 1: Recategorize low-confidence transactions
        recategorized_data = self.recategorize_low_confidence_transactions(data)
        
        # Step 2: Generate mathematical insights
        print("\n" + "="*80)
        print("📊 STEP 2: GENERATING MATHEMATICAL INSIGHTS")
        print("="*80)
        
        insights = generate_all_insights(recategorized_data)
        
        # Step 3: Calculate financial health score
        health_report = self.calculate_financial_health_score(insights)
        
        print("\n" + "="*80)
        print("✅ ANALYSIS COMPLETE!")
        print("="*80)
        
        # Display health report
        print("\n" + "="*80)
        print("📊 HEALTH REPORT PREVIEW")
        print("="*80)
        print(health_report)
        
        return {
            'recategorized': recategorized_data,
            'insights': insights,
            'health_report': health_report
        }


def main():
    """Main entry point"""
    
    if len(sys.argv) < 2:
        print("Usage: python analyse.py <transactions.json> [output_dir]")
        print("\nExample:")
        print("  python analyse.py bank_statement.json")
        print("  python analyse.py bank_statement.json ./reports")
        print("\nMake sure GEMINI_API_KEY environment variable is set:")
        print("  export GEMINI_API_KEY='your_api_key_here'")
        sys.exit(1)
    
    json_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "./output"
    
    # Check if file exists
    if not os.path.exists(json_file):
        print(f"❌ Error: File not found: {json_file}")
        sys.exit(1)
    
    # Check API key
    if not os.getenv('GEMINI_API_KEY'):
        print("❌ Error: GEMINI_API_KEY environment variable not set")
        print("\nSet it with:")
        print("  export GEMINI_API_KEY='your_api_key_here'")
        sys.exit(1)
    
    try:
        # Initialize analyzer
        analyzer = TransactionAnalyzer()
        
        # Run complete analysis
        files = analyzer.run_complete_analysis(json_file, output_dir)
        
        print("\n✨ All done! Check the output files above.")
        
    except Exception as e:
        print(f"\n❌ Fatal Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()