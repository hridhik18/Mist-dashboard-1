// Mock data for 3-month financial analytics

export const kpiData = {
  totalBalance: 247850,
  totalIncome: 425000,
  totalExpenses: 298650,
  totalSavings: 126350,
};

export const incomeAllocationData = [
  { category: 'Necessary', recurring: 85000, nonRecurring: 42000 },
  { category: 'Non-Necessary', recurring: 35000, nonRecurring: 28000 },
];

export const expenseCompositionData = [
  { name: 'Fixed Expenses', value: 156000, color: 'hsl(231, 48%, 48%)' },
  { name: 'Variable Expenses', value: 142650, color: 'hsl(173, 58%, 39%)' },
];

export const decadalExpenseData = [
  { period: '1–10', nov: 28500, dec: 38500, jan: 31500 },
  { period: '11–20', nov: 32300, dec: 41200, jan: 34800 },
  { period: '21–31', nov: 24100, dec: 36200, jan: 31750 },
];

export const dayWiseSpendData = [
  { day: 'Mon', amount: 3200, isWeekend: false },
  { day: 'Tue', amount: 2800, isWeekend: false },
  { day: 'Wed', amount: 3500, isWeekend: false },
  { day: 'Thu', amount: 2950, isWeekend: false },
  { day: 'Fri', amount: 4200, isWeekend: false },
  { day: 'Sat', amount: 5800, isWeekend: true },
  { day: 'Sun', amount: 4100, isWeekend: true },
];

export const merchantData = [
  { name: 'Amazon', amount: 42500, percentage: 14.2 },
  { name: 'Swiggy', amount: 28400, percentage: 9.5 },
  { name: 'Flipkart', amount: 24200, percentage: 8.1 },
  { name: 'BigBasket', amount: 18900, percentage: 6.3 },
  { name: 'Zomato', amount: 15600, percentage: 5.2 },
  { name: 'Others', amount: 169050, percentage: 56.7 },
];

export const categoryInflationData = [
  { category: 'Groceries', month1: 12500, month2: 13200, month3: 14800 },
  { category: 'Dining', month1: 8500, month2: 11200, month3: 9800 },
  { category: 'Transport', month1: 6200, month2: 6800, month3: 7500 },
  { category: 'Utilities', month1: 4500, month2: 4500, month3: 4800 },
  { category: 'Entertainment', month1: 5200, month2: 8500, month3: 6200 },
];

export const healthScore = {
  score: 72,
  label: 'Good',
  factors: [
    'Consistent savings rate above 25%',
    'Low debt-to-income ratio',
    'Diversified spending pattern',
  ],
};

export const insightsData = [
  {
    id: 1,
    headline: 'Weekend Spending Surge Detected',
    description: 'Your weekend spending is 45% higher than weekdays. Consider setting weekend budgets.',
    severity: 'Caution' as const,
  },
  {
    id: 2,
    headline: 'Strong Savings Momentum',
    description: 'You saved ₹1,26,350 over 90 days — 29.7% of your income. Keep it up!',
    severity: 'Positive' as const,
  },
  {
    id: 3,
    headline: 'Merchant Concentration Risk',
    description: 'Top 5 merchants account for 43.3% of spending. Diversify to unlock better deals.',
    severity: 'Info' as const,
  },
  {
    id: 4,
    headline: 'UPI Micro-transactions Adding Up',
    description: '127 transactions under ₹200 totaled ₹18,450. Small spends can erode savings.',
    severity: 'Caution' as const,
  },
  {
    id: 5,
    headline: 'December Spike Explained',
    description: 'Holiday season drove a 32% expense increase. Back to normal in January.',
    severity: 'Info' as const,
  },
  {
    id: 6,
    headline: 'Grocery Inflation Impact',
    description: 'Grocery spending increased 18.4% over 3 months — outpacing general inflation.',
    severity: 'Caution' as const,
  },
  {
    id: 7,
    headline: 'Dining Pattern Shift',
    description: 'Food delivery orders decreased 15% in Jan vs Dec. Healthier habits emerging.',
    severity: 'Positive' as const,
  },
];

export const formatCurrency = (value: number): string => {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(value);
};

export const formatCompactCurrency = (value: number): string => {
  if (value >= 100000) {
    return `₹${(value / 100000).toFixed(1)}L`;
  }
  if (value >= 1000) {
    return `₹${(value / 1000).toFixed(1)}K`;
  }
  return `₹${value}`;
};
