/**
 * API service for backend communication
 * Handles PDF upload and data transformation
 */

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface Transaction {
  date: string;
  amount: number;
  direction: 'debit' | 'credit';
  balance: number;
  transaction_type: string;
  payee: string;
  raw_description: string;
  category: string;
  confidence: number;
}

export interface CategorySummary {
  [category: string]: number;
}

export interface Insights {
  opening_balance: number;
  closing_balance: number;
  minimum_balance: number;
  maximum_balance: number;
  average_balance: number;
  total_spent: number;
  total_credited: number;
  ten_day_spend: Record<string, number>;
  monthly_spend: Record<string, number>;
  max_debit_amounts: Array<{
    date: string;
    amount: number;
    payee: string;
    category: string;
  }>;
  daily_average_expenditure: Record<string, number>;
  merchant_wise_expenditure: Record<
    string,
    {
      total: number;
      count: number;
      average: number;
    }
  >;
  most_frequent_payees: Array<{
    payee: string;
    frequency: number;
    total: number;
    average: number;
  }>;
  micro_transactions: {
    total: number;
    count: number;
    threshold: number;
  };
  savings_analysis: {
    total_income: number;
    total_spent: number;
    savings: number;
    savings_percentage: number;
  };
  account_holder: string;
  bank: string;
  transaction_count: number;
}

export interface BackendResponse {
  bank: string;
  account_holder_name: string;
  transaction_count: number;
  transactions: Transaction[];
  summary: {
    category_wise_spend: CategorySummary;
    total_income: number;
  };
  // Mathematical insights fields
  daily_average_expenditure?: Record<string, number>;
  merchant_wise_expenditure?: Record<string, { total: number; count: number; average: number }>;
  ten_day_spend?: Record<string, number>;
  monthly_spend?: Record<string, number>;
  max_debit_amounts?: Array<{ date: string; amount: number; payee: string; category: string }>;
  most_frequent_payees?: Array<{ payee: string; frequency: number; total: number; average: number }>;
  micro_transactions?: { total: number; count: number; threshold: number };
  savings_analysis?: { total_income: number; total_spent: number; savings: number; savings_percentage: number };
  opening_balance?: number;
  closing_balance?: number;
  minimum_balance?: number;
  maximum_balance?: number;
  average_balance?: number;
  total_credited?: number;
  total_spent?: number;
  // LLM insights
  insights?: {
    status: 'generated' | 'failed' | 'skipped';
    files?: Record<string, string>;
    error?: string;
    message?: string;
    health_score?: {
      score: number;
      label: string;
      factors: string[];
    };
    insights?: Array<{
      headline: string;
      description: string;
      severity: 'Positive' | 'Caution' | 'Info';
    }>;
  };
}

/**
 * Upload a PDF statement to the backend
 */
export async function uploadStatement(file: File): Promise<BackendResponse> {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE}/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(
      errorData.detail ||
        errorData.error ||
        `Failed to upload statement: ${response.statusText}`
    );
  }

  return response.json();
}


export function transformBackendData(data: BackendResponse) {
  return {
    bank: data.bank,
    accountHolder: data.account_holder_name,
    transactionCount: data.transaction_count,
    transactions: data.transactions,
    categoryWiseSpend: data.summary.category_wise_spend,
    totalIncome: data.summary.total_income,
    insightsStatus: data.insights?.status || 'skipped',
    insightsError: data.insights?.error,
  };
}
