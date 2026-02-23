# Backend-Frontend Integration Guide

## Overview
This document explains how the backend PDF parsing system is now integrated with the frontend dashboard. When a user uploads a bank statement PDF, the system automatically parses it, generates insights, and displays everything on the dashboard.

## Architecture

### Flow
1. **Upload Page** (`/upload`) - User drops or selects a PDF file
2. **Backend API** (Port 8000) - FastAPI processes the PDF and returns parsed data + insights
3. **React Context** - Statement data is stored in `StatementContext` for global access
4. **Dashboard** (`/` or `/dashboard`) - Components receive transformed data as props and render visualizations

### Key Components

#### 1. **API Service** (`src/lib/api.ts`)
- `uploadStatement(file)` - Sends PDF to backend
- Backend response types for TypeScript type safety
- CORS-enabled communication with backend on localhost:8000

#### 2. **React Context** (`src/context/StatementContext.tsx`)
- Manages statement data, loading state, and errors globally
- Available via `useStatement()` hook
- Persists data across navigation

#### 3. **Upload Page** (`src/pages/UploadStatement.tsx`)
- Drag-and-drop file input
- File validation (PDF, size limits)
- Loading indicator and success feedback
- Auto-redirects to dashboard on successful upload

#### 4. **Data Transformers** (`src/data/transformers.ts`)
- `transformToKPIData()` - Total balance, income, expenses, savings
- `transformToDecadalExpenseData()` - 10-day period spending
- `transformToDayWiseSpendData()` - Day-of-week spending patterns
- `transformToMerchantData()` - Top merchant spending
- `transformToExpenseCompositionData()` - Fixed vs variable expenses
- `transformToHealthScoreData()` - Financial health score (0-100)
- `transformToInsightsData()` - AI-powered spending insights
- `formatCurrency()` and `formatCompactCurrency()` - Money formatting helpers

#### 5. **Dashboard Components** (Updated to accept props)
- `KPISection` - Receives totalBalance, totalIncome, totalExpenses, totalSavings
- `WeeklyTrendChart` - Receives decadalExpenseData array
- `DayWiseSpendChart` - Receives dayWiseSpendData array
- `MerchantSplitChart` - Receives merchantData array
- `ExpenseCompositionChart` - Receives expenseCompositionData + totalIncome
- `HealthScore` - Receives healthScore object
- `InsightsSection` - Receives insightsData array

#### 6. **Dashboard Page** (`src/pages/Index.tsx`)
- Retrieves statement from context
- Transforms backend data using transformer functions
- Passes transformed data to each component
- Redirects to /upload if no data exists

## Data Flow Example

```
User uploads PDF → Backend parses → API returns:
{
  bank: "AXIS BANK",
  account_holder_name: "JOHN DOE",
  transactions: [...],
  summary: {
    category_wise_spend: {...},
    total_income: 425000
  }
}

↓

Frontend transforms via transformers.ts

↓

Index.tsx passes to components:
<KPISection totalBalance={1000} totalIncome={425000} ... />
<WeeklyTrendChart data={[...]} />
```

## Running the System

### Start Backend
```bash
cd backend
python3 -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Start Frontend
```bash
npm run dev
```

Both servers will start:
- **Backend**: http://localhost:8000
- **Frontend**: http://localhost:8080

### Testing
1. Open http://localhost:8080 in browser
2. You'll be redirected to `/upload` (no statement data yet)
3. Upload a PDF from your bank statement (HDFC, ICICI, Axis, SBI supported)
4. Wait for processing (shows loading spinner)
5. Dashboard appears with your financial data

## Backend Data Structure

The backend returns detailed insights including:

```typescript
{
  opening_balance: number;
  closing_balance: number;
  minimum_balance: number;
  maximum_balance: number;
  average_balance: number;
  total_spent: number;
  total_credited: number;
  ten_day_spend: { [period]: number };
  monthly_spend: { [month]: number };
  daily_average_expenditure: { [day]: number };
  merchant_wise_expenditure: { [merchant]: {total, count, average} };
  savings_analysis: { income, spent, savings, percentage };
  // ... and more
}
```

## Frontend Data Mapping

| Backend Data | Frontend Component | Transformation |
|---|---|---|
| `total_credited - total_spent` | KPI Savings | Direct calculation |
| `ten_day_spend` | WeeklyTrendChart | Maps to nov/dec/jan periods |
| `daily_average_expenditure` | DayWiseSpendChart | Converts to weekday array |
| `merchant_wise_expenditure` | MerchantSplitChart | Filters recognized merchants |
| `savings_analysis` | HealthScore | Combined with spending diversity |
| `transactions` | InsightsSection | Generates AI-style insights |

## Error Handling

### Upload Errors
- Invalid file type → "Please upload a PDF file"
- File too large → "File size must be less than 10MB"
- Backend errors → Shows error message with details

### Missing Data
- If no statement data exists → Redirects to `/upload`
- If insights generation fails → Still shows transaction data

## Environment Variables

The backend looks for `.env` file with:
```
GEMINI_API_KEY=your_api_key_here
```

If not found, insights generation is skipped but parsing continues.

## Adding a New Dashboard Component

1. Create your component to accept data as props
2. Create transformer function in `src/data/transformers.ts`
3. Import transformer in `src/pages/Index.tsx`
4. Call transformer and pass data to component:
   ```tsx
   const myData = transformToMyData(statementData);
   <MyComponent data={myData} />
   ```

## Routing

- `/` - Main dashboard (redirects to /upload if no data)
- `/dashboard` - Same as `/` (alias)
- `/upload` - Upload statement page

## Browser DevTools Tips

- Check `useStatement()` context in React DevTools
- Monitor `/upload-statement` API call in Network tab
- Check Console for any Pylance type errors (they're safe to ignore)

## Future Enhancements

1. **Persist Data**: Save uploaded statements to localStorage or database
2. **Multiple Statements**: Compare multiple month statements
3. **Export**: Export dashboard as PDF/Excel
4. **Alerts**: Set spending category alerts
5. **Budget Planning**: Interactive budget creation
