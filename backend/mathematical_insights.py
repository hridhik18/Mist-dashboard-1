"""
Mathematical insights calculator for bank statement JSON data.
Provides various financial metrics and analytics.
"""

from typing import Dict, List, Any, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import json
from calendar import day_name

def calculate_total_spent(transactions: List[Dict[str, Any]]) -> float:
    """
    Calculate total money spent (all debit transactions).
    
    Args:
        transactions: List of transaction dictionaries
        
    Returns:
        Total amount spent (absolute value)
    """
    total = sum(abs(t['amount']) for t in transactions if t['direction'] == 'debit')
    return round(total, 2)


def calculate_total_credited(transactions: List[Dict[str, Any]]) -> float:
    """
    Calculate total money credited (all credit transactions).
    
    Args:
        transactions: List of transaction dictionaries
        
    Returns:
        Total amount credited
    """
    total = sum(t['amount'] for t in transactions if t['direction'] == 'credit')
    return round(total, 2)


def get_opening_balance(transactions: List[Dict[str, Any]]) -> float:
    """
    Get the opening account balance (balance before first transaction).
    Opening Balance = First Transaction Balance - First Transaction Amount
    
    Args:
        transactions: List of transaction dictionaries
        
    Returns:
        Opening balance
    """
    if not transactions:
        return 0.0
    
    # Sort by date to get the earliest transaction
    sorted_transactions = sorted(transactions, key=lambda x: x['date'])
    first_transaction = sorted_transactions[0]
    
    # For credit, opening = balance - amount
    # For debit, opening = balance - amount (amount is already negative)
    opening_balance = first_transaction['balance'] - first_transaction['amount']
    
    return round(opening_balance, 2)


def get_closing_balance(transactions: List[Dict[str, Any]]) -> float:
    """
    Get the closing account balance (balance from most recent transaction).
    
    Args:
        transactions: List of transaction dictionaries
        
    Returns:
        Closing balance
    """
    if not transactions:
        return 0.0
    
    # Sort by date to get the most recent transaction
    sorted_transactions = sorted(transactions, key=lambda x: x['date'], reverse=True)
    return round(sorted_transactions[0]['balance'], 2)


def calculate_minimum_balance(transactions: List[Dict[str, Any]]) -> float:
    """
    Calculate minimum account balance across all days.
    
    Args:
        transactions: List of transaction dictionaries
        
    Returns:
        Minimum balance
    """
    if not transactions:
        return 0.0
    
    min_balance = min(t['balance'] for t in transactions)
    return round(min_balance, 2)


def calculate_maximum_balance(transactions: List[Dict[str, Any]]) -> float:
    """
    Calculate maximum account balance across all days.
    
    Args:
        transactions: List of transaction dictionaries
        
    Returns:
        Maximum balance
    """
    if not transactions:
        return 0.0
    
    max_balance = max(t['balance'] for t in transactions)
    return round(max_balance, 2)


def calculate_average_balance(transactions: List[Dict[str, Any]]) -> float:
    """
    Calculate average account balance across all transactions.
    
    Args:
        transactions: List of transaction dictionaries
        
    Returns:
        Average balance
    """
    if not transactions:
        return 0.0
    
    total_balance = sum(t['balance'] for t in transactions)
    avg_balance = total_balance / len(transactions)
    return round(avg_balance, 2)


def calculate_ten_day_spend(transactions: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Calculate spending in 10-day periods (1-10, 11-20, 21-end).
    For days before 10th, they go in the previous period (e.g., 17th-20th goes in 11-20 period).
    
    Args:
        transactions: List of transaction dictionaries
        
    Returns:
        Dictionary with period keys and spend amounts as values
    """
    period_spend = defaultdict(float)
    
    for transaction in transactions:
        if transaction['direction'] == 'debit':
            date_obj = datetime.strptime(transaction['date'], '%Y-%m-%d')
            day = date_obj.day
            year = date_obj.year
            month = date_obj.month
            
            # Determine which period (1-10, 11-20, 21-end)
            if day <= 10:
                period = 1
                period_label = f"{year}-{month:02d} (Days 1-10)"
            elif day <= 20:
                period = 2
                period_label = f"{year}-{month:02d} (Days 11-20)"
            else:
                period = 3
                period_label = f"{year}-{month:02d} (Days 21-end)"
            
            period_spend[period_label] += abs(transaction['amount'])
    
    # Round values
    return {k: round(v, 2) for k, v in sorted(period_spend.items())}


def calculate_monthly_spend(transactions: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Calculate monthly spending breakdown.
    
    Args:
        transactions: List of transaction dictionaries
        
    Returns:
        Dictionary with month keys (YYYY-MM) and spend amounts as values
    """
    monthly_spend = defaultdict(float)
    
    for transaction in transactions:
        if transaction['direction'] == 'debit':
            date_obj = datetime.strptime(transaction['date'], '%Y-%m-%d')
            month_key = f"{date_obj.year}-{date_obj.month:02d}"
            monthly_spend[month_key] += abs(transaction['amount'])
    
    # Round values
    return {k: round(v, 2) for k, v in sorted(monthly_spend.items())}


def get_max_debit_amounts(transactions: List[Dict[str, Any]], top_n: int = 10) -> List[Dict[str, Any]]:
    """
    Get the largest debit transactions.
    
    Args:
        transactions: List of transaction dictionaries
        top_n: Number of top transactions to return
        
    Returns:
        List of top N debit transactions with details
    """
    debits = [t for t in transactions if t['direction'] == 'debit']
    sorted_debits = sorted(debits, key=lambda x: abs(x['amount']), reverse=True)
    
    return [
        {
            'date': t['date'],
            'amount': abs(t['amount']),
            'payee': t['payee'],
            'category': t.get('category', 'Unknown')
        }
        for t in sorted_debits[:top_n]
    ]


def calculate_daily_average_expenditure(transactions: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Calculate average expenditure per day of week.
    
    Definition:
    (Total amount spent on a weekday e.g., Mondays) / (Total number of that weekday in statement period)
    
    Returns:
        Dictionary ordered Monday → Sunday with average spend per day of week
    """
    
    if not transactions:
        return {day: 0.0 for day in ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']}
    
    # Step 1: Find date range
    dates = [datetime.strptime(t['date'], '%Y-%m-%d') for t in transactions]
    min_date = min(dates)
    max_date = max(dates)
    
    # Step 2: Count all occurrences of each weekday in the period
    weekday_counts = defaultdict(int)
    weekday_totals = defaultdict(float)
    
    current_date = min_date
    while current_date <= max_date:
        weekday = day_name[current_date.weekday()]
        weekday_counts[weekday] += 1
        current_date += timedelta(days=1)  # Add 1 day properly using timedelta
    
    # Step 3: Sum spending by weekday from transactions
    for transaction in transactions:
        if transaction['direction'] == 'debit':
            date_obj = datetime.strptime(transaction['date'], '%Y-%m-%d')
            weekday = day_name[date_obj.weekday()]
            weekday_totals[weekday] += abs(transaction['amount'])
    
    # Step 4: Calculate average for each weekday
    ordered_days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    result = {}
    
    for day in ordered_days:
        if weekday_counts[day] > 0:
            result[day] = round(
                weekday_totals[day] / weekday_counts[day], 2
            )
        else:
            result[day] = 0.0
    
    return result


def calculate_merchant_wise_expenditure(transactions: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """
    Calculate expenditure for well-known merchants/brands only.
    Returns spending on popular merchants like Swiggy, Zomato, Amazon, etc.
    
    Args:
        transactions: List of transaction dictionaries
        
    Returns:
        Dictionary with merchant names and their total spend + transaction count (sorted by spend ascending)
    """
    # Define well-known merchants to track
    # Format: keyword to search for -> display name
    known_merchants = {
        'swiggy': 'Swiggy',
        'zomato': 'Zomato',
        'zepto': 'Zepto',
        'blinkit': 'Blinkit',
        'instamart': 'Instamart',
        'dunzo': 'Dunzo',
        'bigbasket': 'BigBasket',
        'grofers': 'Grofers',
        'amazon': 'Amazon',
        'flipkart': 'Flipkart',
        'myntra': 'Myntra',
        'ajio': 'Ajio',
        'meesho': 'Meesho',
        'uber': 'Uber',
        'ola': 'Ola',
        'rapido': 'Rapido',
        'spotify': 'Spotify',
        'netflix': 'Netflix',
        'prime': 'Amazon Prime',
        'hotstar': 'Hotstar',
        'jio cinema': 'JioCinema',
        'youtube': 'YouTube Premium',
        'apple music': 'Apple Music',
        'paytm': 'Paytm',
        'phonepe': 'PhonePe',
        'gpay': 'GPay',
        'googlepay': 'Google Pay',
        'cred': 'CRED',
        'inox': 'INOX',
        'pvr': 'PVR',
        'bookmyshow': 'BookMyShow',
        'devyani': 'KFC',  # Devyani = KFC
        'domino': 'Dominos',
        'pizza hut': 'Pizza Hut',
        'mcdonald': 'McDonalds',
        'kfc': 'KFC',
        'burger king': 'Burger King',
        'subway': 'Subway',
        'starbucks': 'Starbucks',
        'cafe coffee day': 'Cafe Coffee Day',
        'bluestone': 'BlueStone',
        'tanishq': 'Tanishq',
        'nykaa': 'Nykaa',
        'mamaearth': 'Mamaearth',
        'decathlon': 'Decathlon',
        'nike': 'Nike',
        'adidas': 'Adidas',
        'puma': 'Puma',
        'lenskart': 'Lenskart',
        'pharmeasy': 'PharmEasy',
        'apollo': 'Apollo Pharmacy',
        '1mg': '1mg',
        'medlife': 'Medlife',
        'makemytrip': 'MakeMyTrip',
        'goibibo': 'Goibibo',
        'cleartrip': 'Cleartrip',
        'oyo': 'OYO',
        'airbnb': 'Airbnb',
        'irctc': 'IRCTC',
        'redbus': 'RedBus',
    }
    
    merchant_spend = defaultdict(lambda: {'total': 0.0, 'count': 0})
    
    for transaction in transactions:
        if transaction['direction'] == 'debit':
            payee = transaction['payee']
            payee_lower = payee.lower()
            
            # Check if payee matches any known merchant
            for keyword, merchant_name in known_merchants.items():
                if keyword in payee_lower:
                    amount = abs(transaction['amount'])
                    merchant_spend[merchant_name]['total'] += amount
                    merchant_spend[merchant_name]['count'] += 1
                    break  # Only count once per transaction
    
    # Format output and round values
    result = {}
    for merchant, data in merchant_spend.items():
        if data['count'] > 0:  # Only include merchants with transactions
            result[merchant] = {
                'total': round(data['total'], 2),
                'count': data['count'],
                'average': round(data['total'] / data['count'], 2)
            }
    
    # Sort by total spend in ASCENDING order (as requested)
    return dict(sorted(result.items(), key=lambda x: x[1]['total'], reverse=True))


def get_most_frequent_payees(transactions: List[Dict[str, Any]], top_n: int = 3) -> List[Dict[str, Any]]:
    """
    Find the top N most frequent payees and their average transaction amounts.
    
    Args:
        transactions: List of transaction dictionaries
        top_n: Number of top payees to return (default: 3)
        
    Returns:
        List of dictionaries with payee name, frequency, total, and average amount
    """
    payee_stats = defaultdict(lambda: {'count': 0, 'total': 0.0})
    
    for transaction in transactions:
        if transaction['direction'] == 'debit':
            payee = transaction['payee']
            amount = abs(transaction['amount'])
            payee_stats[payee]['count'] += 1
            payee_stats[payee]['total'] += amount
    
    if not payee_stats:
        return []
    
    # Sort by frequency (count) in descending order
    sorted_payees = sorted(payee_stats.items(), key=lambda x: x[1]['count'], reverse=True)
    
    # Get top N
    result = []
    for payee_name, stats in sorted_payees[:top_n]:
        result.append({
            'payee': payee_name,
            'frequency': stats['count'],
            'total': round(stats['total'], 2),
            'average': round(stats['total'] / stats['count'], 2) if stats['count'] > 0 else 0.0
        })
    
    return result


def calculate_micro_transactions_total(transactions: List[Dict[str, Any]], threshold: float = 100.0) -> Dict[str, Any]:
    """
    Calculate total of micro transactions (below threshold amount).
    
    Args:
        transactions: List of transaction dictionaries
        threshold: Amount threshold for micro transactions (default: 100.0)
        
    Returns:
        Dictionary with total amount and count of micro transactions
    """
    micro_transactions = [
        t for t in transactions 
        if t['direction'] == 'debit' and abs(t['amount']) < threshold
    ]
    
    total = sum(abs(t['amount']) for t in micro_transactions)
    
    return {
        'total': round(total, 2),
        'count': len(micro_transactions),
        'threshold': threshold
    }


def calculate_savings_percentage(transactions: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Calculate savings as a percentage of income.
    Savings = Total Credits - Total Debits
    Savings % = (Savings / Total Credits) * 100
    
    Args:
        transactions: List of transaction dictionaries
        
    Returns:
        Dictionary with income, spending, savings amount and percentage
    """
    total_income = calculate_total_credited(transactions)
    total_spent = calculate_total_spent(transactions)
    
    savings = total_income - total_spent
    savings_percentage = (savings / total_income * 100) if total_income > 0 else 0.0
    
    return {
        'total_income': round(total_income, 2),
        'total_spent': round(total_spent, 2),
        'savings': round(savings, 2),
        'savings_percentage': round(savings_percentage, 2)
    }


def generate_all_insights(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate all financial insights from bank statement data.
    
    Args:
        data: Bank statement data dictionary containing 'transactions' key
        
    Returns:
        Dictionary containing all calculated insights
    """
    transactions = data.get('transactions', [])
    
    insights = {
        'opening_balance': get_opening_balance(transactions),
        'closing_balance': get_closing_balance(transactions),
        'minimum_balance': calculate_minimum_balance(transactions),
        'maximum_balance': calculate_maximum_balance(transactions),
        'average_balance': calculate_average_balance(transactions),
        'total_spent': calculate_total_spent(transactions),
        'total_credited': calculate_total_credited(transactions),
        'ten_day_spend': calculate_ten_day_spend(transactions),
        'monthly_spend': calculate_monthly_spend(transactions),
        'max_debit_amounts': get_max_debit_amounts(transactions),
        'daily_average_expenditure': calculate_daily_average_expenditure(transactions),
        'merchant_wise_expenditure': calculate_merchant_wise_expenditure(transactions),
        'most_frequent_payees': get_most_frequent_payees(transactions),
        'micro_transactions': calculate_micro_transactions_total(transactions),
        'savings_analysis': calculate_savings_percentage(transactions),
        'account_holder': data.get('account_holder_name', 'Unknown'),
        'bank': data.get('bank', 'Unknown'),
        'transaction_count': data.get('transaction_count', len(transactions))
    }
    
    return insights


def print_insights_summary(insights: Dict[str, Any]) -> None:
    """
    Print a formatted summary of all insights.
    
    Args:
        insights: Dictionary of insights from generate_all_insights()
    """
    print("=" * 80)
    print(f"FINANCIAL INSIGHTS SUMMARY")
    print(f"Account Holder: {insights['account_holder']}")
    print(f"Bank: {insights['bank']}")
    print(f"Total Transactions: {insights['transaction_count']}")
    print("=" * 80)
    
    print(f"\n💰 BALANCE & INCOME")
    print(f"  Opening Balance: ₹{insights['opening_balance']:,.2f}")
    print(f"  Closing Balance: ₹{insights['closing_balance']:,.2f}")
    print(f"  Minimum Balance: ₹{insights['minimum_balance']:,.2f}")
    print(f"  Maximum Balance: ₹{insights['maximum_balance']:,.2f}")
    print(f"  Average Balance: ₹{insights['average_balance']:,.2f}")
    print(f"  Total Credited: ₹{insights['total_credited']:,.2f}")
    print(f"  Total Spent: ₹{insights['total_spent']:,.2f}")
    
    print(f"\n📊 SAVINGS ANALYSIS")
    savings = insights['savings_analysis']
    print(f"  Savings: ₹{savings['savings']:,.2f}")
    print(f"  Savings Rate: {savings['savings_percentage']:.2f}%")
    
    print(f"\n📈 SPENDING PATTERNS BY DAY OF WEEK")
    day_avg = insights['daily_average_expenditure']
    for day, avg in day_avg.items():
        if avg > 0:
            print(f"  {day}: ₹{avg:,.2f}")
    
    print(f"\n💵 MICRO TRANSACTIONS")
    print(f"  Total (<₹100): ₹{insights['micro_transactions']['total']:,.2f} ({insights['micro_transactions']['count']} transactions)")
    
    print(f"\n🏪 TOP 3 MOST FREQUENT PAYEES")
    for i, payee in enumerate(insights['most_frequent_payees'], 1):
        print(f"  {i}. {payee['payee']}: {payee['frequency']} transactions, Avg: ₹{payee['average']:,.2f}")
    
    print(f"\n💳 TOP 5 LARGEST TRANSACTIONS")
    for i, txn in enumerate(insights['max_debit_amounts'][:5], 1):
        print(f"  {i}. ₹{txn['amount']:,.2f} - {txn['payee']} ({txn['date']})")
    
    print(f"\n🛒 MERCHANT-WISE SPENDING (Popular Brands)")
    merchant_data = insights['merchant_wise_expenditure']
    if merchant_data:
        for merchant, data in merchant_data.items():
            print(f"  {merchant}: ₹{data['total']:,.2f} ({data['count']} transactions, Avg: ₹{data['average']:,.2f})")
    else:
        print(f"  No recognized merchant transactions found")
    
    print(f"\n📅 MONTHLY SPENDING")
    for month, amount in insights['monthly_spend'].items():
        print(f"  {month}: ₹{amount:,.2f}")
    
    print(f"\n📊 10-DAY PERIOD SPENDING")
    for period, amount in list(insights['ten_day_spend'].items())[:6]:
        print(f"  {period}: ₹{amount:,.2f}")
    
    print("=" * 80)


if __name__ == "__main__":
    # Test with the provided sample data
    sample_data = {
        "bank": "AXIS BANK",
        "account_holder_name": "ISHAAN SINGHAL",
        "transaction_count": 44,
        "transactions": [
            {
                "date": "2025-12-21",
                "amount": -50,
                "direction": "debit",
                "balance": 109031.32,
                "transaction_type": "UPI",
                "payee": "NEERAJ DHANKAR",
                "raw_description": "UPI/P2M/535542308930/NEERAJ DHANKAR /Sent u/YES BANK LIMITED YBS",
                "category": "Micro-Transactons (Amount-based)",
                "confidence": 40
            },
            {
                "date": "2025-12-21",
                "amount": -1000,
                "direction": "debit",
                "balance": 108031.32,
                "transaction_type": "UPI",
                "payee": "NEEKUNJ GUPTA",
                "raw_description": "UPI/P2A/535502454591/NEEKUNJ GUPTA /Sent u/AXIS BANK",
                "category": "Utilities (Amount-based)",
                "confidence": 40
            },
            {
                "date": "2025-12-22",
                "amount": -3000,
                "direction": "debit",
                "balance": 105031.32,
                "transaction_type": "UPI",
                "payee": "NEEKUNJ GUPTA",
                "raw_description": "UPI/P2A/394208543918/NEEKUNJ GUPTA /Sent u/AXIS BANK",
                "category": "Untracked",
                "confidence": 0
            },
            {
                "date": "2025-12-24",
                "amount": -451.44,
                "direction": "debit",
                "balance": 104579.88,
                "transaction_type": "UPI",
                "payee": "Devyani",
                "raw_description": "UPI/P2M/535806939542/Devyani /Sent u/YES BANK LIMITED YBS",
                "category": "Food & Dining",
                "confidence": 100
            },
            {
                "date": "2025-12-24",
                "amount": -69,
                "direction": "debit",
                "balance": 104510.88,
                "transaction_type": "UPI",
                "payee": "SPOTIFY I",
                "raw_description": "UPI/P2M/102291093770/SPOTIFY I/HDFC BANK/NA//P2V/",
                "category": "Entertainment",
                "confidence": 100
            },
            {
                "date": "2025-12-25",
                "amount": 3000,
                "direction": "credit",
                "balance": 107510.88,
                "transaction_type": "UPI",
                "payee": "NEEKUNJ G",
                "raw_description": "UPI/P2A/535928370984/NEEKUNJ G/UTIB/UPI/",
                "category": "Income/Credit",
                "confidence": 100
            },
            {
                "date": "2025-12-25",
                "amount": -6000,
                "direction": "debit",
                "balance": 101510.88,
                "transaction_type": "UPI",
                "payee": "MAK LOGISTICS Private",
                "raw_description": "UPI/P2M/535948252194/MAK LOGISTICS Private/MAKLOG/AIRTEL PAYMENTS BANK",
                "category": "Logistics",
                "confidence": 100
            }
        ]
    }
    
    print("Testing mathematical_insights.py with sample data...\n")
    
    # Test individual functions
    print("1. Opening Balance:", get_opening_balance(sample_data['transactions']))
    print("2. Closing Balance:", get_closing_balance(sample_data['transactions']))
    print("3. Minimum Balance:", calculate_minimum_balance(sample_data['transactions']))
    print("4. Maximum Balance:", calculate_maximum_balance(sample_data['transactions']))
    print("5. Average Balance:", calculate_average_balance(sample_data['transactions']))
    print("6. Total Spent:", calculate_total_spent(sample_data['transactions']))
    print("7. Total Credited:", calculate_total_credited(sample_data['transactions']))
    print("8. 10-Day Spend:", calculate_ten_day_spend(sample_data['transactions']))
    print("9. Monthly Spend:", calculate_monthly_spend(sample_data['transactions']))
    print("10. Max Debit Amounts:", get_max_debit_amounts(sample_data['transactions'], 3))
    print("11. Daily Average (by weekday):", calculate_daily_average_expenditure(sample_data['transactions']))
    print("12. Merchant-wise (known brands only):", calculate_merchant_wise_expenditure(sample_data['transactions']))
    print("13. Most Frequent Payees:", get_most_frequent_payees(sample_data['transactions']))
    print("14. Micro Transactions:", calculate_micro_transactions_total(sample_data['transactions']))
    print("15. Savings %:", calculate_savings_percentage(sample_data['transactions']))
    
    print("\n" + "="*80)
    print("COMPREHENSIVE INSIGHTS:")
    print("="*80)
    
    # Generate all insights
    all_insights = generate_all_insights(sample_data)
    print_insights_summary(all_insights)