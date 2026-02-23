from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import tempfile
import shutil
import os
import json
from typing import Optional
from datetime import datetime
import uuid

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

from parsers.bank_detector import detect_bank
from parsers.sbi_parser import parse_sbi_statement, extract_account_holder_sbi
from parsers.axis_parser import parse_axis_statement, extract_account_holder_axis
from parsers.icici_parser import parse_icici_statement, extract_account_holder_icici
from parsers.hdfc_parser import parse_hdfc_statement, extract_account_holder_hdfc
from categorizer import TransactionCategorizer

# Import from analyse.py
from analyse import TransactionAnalyzer
from mathematical_insights import generate_all_insights

# Import Supabase client
from supabase_client import upload_pdf_to_storage, insert_insights

# =====================================================
# FASTAPI SETUP
# =====================================================

app = FastAPI(title="Statement Analyzer API")

# Get CORS origin from environment variable, default to all origins
FRONTEND_URL = os.getenv("FRONTEND_URL", "*")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL] if FRONTEND_URL != "*" else ["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================
# CATEGORIZER & ANALYZER
# =====================================================

categorizer = TransactionCategorizer()

# Initialize analyzer (will be created per request to handle API key properly)
def get_analyzer():
    """Get TransactionAnalyzer instance"""
    try:
        return TransactionAnalyzer()
    except ValueError as e:
        print(f"⚠️  Warning: {e}")
        print("⚠️  Insights generation will be skipped")
        return None

# =====================================================
# API ENDPOINT
# =====================================================

@app.post("/upload")
async def upload_statement(file: UploadFile = File(...)):
    """Upload and parse bank statement from any supported bank"""
    
    # =====================================================
    # FILE VALIDATION
    # =====================================================
    
    # Check file type
    if file.content_type not in ["application/pdf"] or not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Read file into memory
    file_content = await file.read()
    
    # Check file size (max 5MB)
    if len(file_content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File size must not exceed 5MB")
    
    # Save to temporary file for parsing
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(file_content)
        tmp_path = tmp.name

    try:
        # =====================================================
        # BANK DETECTION & PARSING
        # =====================================================
        
        # Detect which bank the statement is from
        bank = detect_bank(tmp_path)
        
        if not bank:
            raise HTTPException(status_code=400, detail="Unable to detect bank or unsupported bank format")

        # Route to appropriate parser based on detected bank
        if bank == "SBI":
            transactions = parse_sbi_statement(tmp_path)
            account_holder = extract_account_holder_sbi(tmp_path)
            bank_name = "STATE BANK OF INDIA"
            
        elif bank == "AXIS":
            transactions = parse_axis_statement(tmp_path)
            account_holder = extract_account_holder_axis(tmp_path)
            bank_name = "AXIS BANK"
            
        elif bank == "ICICI":
            transactions = parse_icici_statement(tmp_path)
            account_holder = extract_account_holder_icici(tmp_path)
            bank_name = "ICICI BANK"
            
        elif bank == "HDFC":
            transactions = parse_hdfc_statement(tmp_path)
            account_holder = extract_account_holder_hdfc(tmp_path)
            bank_name = "HDFC BANK"
        else:
            raise HTTPException(status_code=400, detail=f"Parser not implemented for {bank}")

        # Check if parsing was successful
        if not transactions:
            raise HTTPException(status_code=400, detail=f"Failed to parse {bank_name} statement or no transactions found")

        # Build base data structure
        base_data = {
            "bank": bank_name,
            "account_holder_name": account_holder,
            "transaction_count": len(transactions),
            "transactions": transactions
        }

        # Apply categorization
        categorized = categorizer.process_transactions(base_data)

        # Generate category summary
        category_summary = categorizer.get_category_summary(categorized)
        income_summary = categorizer.get_income_summary(categorized)

        # =====================================================
        # AUTOMATIC INSIGHTS GENERATION
        # =====================================================
        
        insights = None
        insights_files = None
        insights_error = None
        health_score_data = None
        insights_data = None
        
        try:
            analyzer = get_analyzer()
            
            if analyzer:
                print("\n" + "="*80)
                print("🔄 AUTOMATICALLY GENERATING INSIGHTS...")
                print("="*80)
                
                # Step 1: Recategorize low-confidence transactions
                print("\n🏷️  Recategorizing low-confidence transactions...")
                recategorized_data = analyzer.recategorize_low_confidence_transactions(categorized)
                
                # Step 2: Generate mathematical insights (returns data, no file I/O)
                print("\n📊 Generating mathematical insights...")
                insights = generate_all_insights(recategorized_data)
                
                # Step 3: Get structured health score for frontend
                print("\n💯 Calculating financial health score...")
                health_score_data = analyzer.get_structured_health_score(insights)
                
                # Step 4: Get structured insights for frontend
                print("\n✨ Generating AI-powered insights...")
                insights_data = analyzer.get_structured_insights(insights)
                
                insights_files = {
                    'health_score': health_score_data,
                    'insights': insights_data,
                    'status': 'generated'
                }
                
                print("\n✅ Insights generated successfully!")
                
        except Exception as e:
            insights_error = str(e)
            print(f"\n⚠️  Warning: Failed to generate insights: {insights_error}")
            print("⚠️  Continuing with basic categorization...")
            insights_files = None

        # =====================================================
        # SUPABASE STORAGE & DATABASE
        # =====================================================
        
        try:
            # Generate unique filename for PDF storage
            pdf_filename = f"{uuid.uuid4()}_{file.filename}"
            
            # Upload PDF to Supabase Storage
            print(f"\n📤 Uploading PDF to Supabase Storage...")
            pdf_url = upload_pdf_to_storage(file_content, pdf_filename)
            print(f"✅ PDF uploaded: {pdf_url}")
            
            # Prepare data for database storage
            parsed_json = {
                "bank": bank_name,
                "account_holder_name": account_holder,
                "transaction_count": len(transactions),
                "transactions": transactions,
                "summary": {
                    "category_wise_spend": category_summary,
                    "total_income": income_summary
                }
            }
            
            insights_json = insights if insights else {}
            
            # Insert into Supabase database
            print(f"💾 Storing in Supabase database...")
            db_record = insert_insights(
                parsed_json=parsed_json,
                insights_json=insights_json,
                pdf_url=pdf_url,
                bank=bank_name,
                account_holder_name=account_holder
            )
            print(f"✅ Data stored in database with ID: {db_record.get('id')}")
            
        except Exception as e:
            print(f"⚠️  Warning: Failed to store in Supabase: {str(e)}")
            print("⚠️  Continuing without database storage...")

        # =====================================================
        # BUILD RESPONSE
        # =====================================================
        
        response = {
            **categorized,
            "summary": {
                "category_wise_spend": category_summary,
                "total_income": income_summary
            }
        }
        
        # Add mathematical insights to response
        if insights:
            response["daily_average_expenditure"] = insights.get('daily_average_expenditure', {})
            response["merchant_wise_expenditure"] = insights.get('merchant_wise_expenditure', {})
            response["ten_day_spend"] = insights.get('ten_day_spend', {})
            response["monthly_spend"] = insights.get('monthly_spend', {})
            response["max_debit_amounts"] = insights.get('max_debit_amounts', [])
            response["most_frequent_payees"] = insights.get('most_frequent_payees', [])
            response["micro_transactions"] = insights.get('micro_transactions', {})
            response["savings_analysis"] = insights.get('savings_analysis', {})
            response["opening_balance"] = insights.get('opening_balance', 0)
            response["closing_balance"] = insights.get('closing_balance', 0)
            response["minimum_balance"] = insights.get('minimum_balance', 0)
            response["maximum_balance"] = insights.get('maximum_balance', 0)
            response["average_balance"] = insights.get('average_balance', 0)
            response["total_credited"] = insights.get('total_credited', 0)
            response["total_spent"] = insights.get('total_spent', 0)
        
        # Add insights information to response
        if insights_files:
            response["insights"] = insights_files
        elif insights_error:
            response["insights"] = {
                "status": "failed",
                "error": insights_error,
                "message": "Insights generation failed but categorization completed successfully",
                "health_score": None,
                "insights": []
            }
        else:
            response["insights"] = {
                "status": "skipped",
                "message": "Insights generation skipped (GEMINI_API_KEY not configured)",
                "health_score": None,
                "insights": []
            }
        
        return response
    
    finally:
        # Clean up temp file
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)