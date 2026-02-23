"""
Supabase client initialization and configuration
Handles all database and storage interactions with Supabase
"""

import os
from supabase import create_client, Client

# Get environment variables
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

# Validate that required environment variables are set
if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError(
        "Missing Supabase configuration. Please set SUPABASE_URL and SUPABASE_KEY environment variables."
    )

# Create and initialize Supabase client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def get_supabase() -> Client:
    """Get Supabase client instance"""
    return supabase


def upload_pdf_to_storage(file_bytes: bytes, file_name: str, bucket_name: str = "statements") -> str:
    """
    Upload PDF file to Supabase Storage
    
    Args:
        file_bytes: File content as bytes
        file_name: Name for the file in storage
        bucket_name: Storage bucket name (default: "statements")
    
    Returns:
        Public URL of the uploaded file
    """
    try:
        response = supabase.storage.from_(bucket_name).upload(file_name, file_bytes)
        
        # Get public URL for the uploaded file
        public_url = supabase.storage.from_(bucket_name).get_public_url(file_name)
        
        return public_url
    except Exception as e:
        raise Exception(f"Failed to upload file to Supabase Storage: {str(e)}")


def insert_insights(
    parsed_json: dict,
    insights_json: dict,
    pdf_url: str,
    bank: str,
    account_holder_name: str,
) -> dict:
    """
    Insert parsed data and insights into Supabase database
    
    Args:
        parsed_json: Parsed transaction data
        insights_json: Generated insights data
        pdf_url: URL of uploaded PDF in storage
        bank: Bank name
        account_holder_name: Account holder name
    
    Returns:
        Database record with id and created_at
    """
    try:
        record = {
            "parsed_json": parsed_json,
            "insights_json": insights_json,
            "pdf_url": pdf_url,
            "bank": bank,
            "account_holder_name": account_holder_name,
        }
        
        response = supabase.table("insights").insert(record).execute()
        return response.data[0] if response.data else record
    except Exception as e:
        raise Exception(f"Failed to insert insights into database: {str(e)}")


def get_insights(insight_id: str) -> dict:
    """
    Retrieve insights record from database
    
    Args:
        insight_id: ID of the insights record
    
    Returns:
        Insights record data
    """
    try:
        response = supabase.table("insights").select("*").eq("id", insight_id).execute()
        return response.data[0] if response.data else None
    except Exception as e:
        raise Exception(f"Failed to retrieve insights from database: {str(e)}")
