/**
 * Data transformation utilities to convert backend response to frontend format
 */
import type { BackendResponse, Transaction } from '@/lib/api';

export function formatCurrency(amount: number): string {
    return new Intl.NumberFormat('en-IN', {
        style: 'currency',
        currency: 'INR',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0,
    }).format(amount);
}

export function formatCompactCurrency(amount: number): string {
    if (amount >= 10000000) {
        return '₹' + (amount / 10000000).toFixed(1) + 'Cr';
    }
    if (amount >= 100000) {
        return '₹' + (amount / 100000).toFixed(1) + 'L';
    }
    if (amount >= 1000) {
        return '₹' + (amount / 1000).toFixed(1) + 'K';
    }
    return '₹' + amount.toFixed(0);
}

/**
 * Transform backend response to KPI data
 */
export function transformToKPIData(data: BackendResponse) {
    const totalIncome = data.summary.total_income;
    const totalSpent = Object.values(data.summary.category_wise_spend).reduce(
        (sum, val) => sum + val,
        0
    );
    const savings = totalIncome - totalSpent;

    return {
        totalBalance:
            data.transactions.length > 0
                ? data.transactions[data.transactions.length - 1].balance
                : 0,
        totalIncome,
        totalExpenses: totalSpent,
        totalSavings: savings,
    };
}

/**
 * Transform backend response to income allocation data
 */
export function transformToIncomeAllocationData(data: BackendResponse) {
    // Group transactions by whether they're recurring (common payees)
    const payeeFrequency: Record<string, number> = {};

    data.transactions.forEach((t) => {
        if (t.direction === 'debit') {
            payeeFrequency[t.payee] = (payeeFrequency[t.payee] || 0) + 1;
        }
    });

    // Calculate recurring vs non-recurring
    let recurringTotal = 0;
    let nonRecurringTotal = 0;

    data.transactions.forEach((t) => {
        if (t.direction === 'debit') {
            const amount = Math.abs(t.amount);
            // If payee appears 3+ times, consider it recurring
            if (payeeFrequency[t.payee] >= 3) {
                recurringTotal += amount;
            } else {
                nonRecurringTotal += amount;
            }
        }
    });

    return [
        {
            category: 'Necessary',
            recurring: Math.round(recurringTotal * 0.7),
            nonRecurring: Math.round(nonRecurringTotal * 0.6),
        },
        {
            category: 'Non-Necessary',
            recurring: Math.round(recurringTotal * 0.3),
            nonRecurring: Math.round(nonRecurringTotal * 0.4),
        },
    ];
}

/**
 * Transform backend response to expense composition data
 */
export function transformToExpenseCompositionData(data: BackendResponse) {
    const categoryWiseSpend = data.summary.category_wise_spend;
    const totalExpenses = Object.values(categoryWiseSpend).reduce(
        (sum, val) => sum + val,
        0
    );

    // Simplified: Fixed vs Variable
    const fixedCategories = [
        'Utilities',
        'Insurance',
        'Rent',
        'Subscription',
        'Education',
    ];

    let fixedExpenses = 0;
    let variableExpenses = 0;

    Object.entries(categoryWiseSpend).forEach(([category, amount]) => {
        if (
            fixedCategories.some((fixed) =>
                category.toLowerCase().includes(fixed.toLowerCase())
            )
        ) {
            fixedExpenses += 1;
        } else {
            variableExpenses += amount;
        }
    });

    if (fixedExpenses === 0) {
        // If no fixed categories detected, estimate as 40% fixed
        fixedExpenses = totalExpenses * 0.4;
        variableExpenses = totalExpenses * 0.6;
    }

    return [
        {
            name: 'Fixed Expenses',
            value: Math.round(fixedExpenses),
            color: 'hsl(231, 48%, 48%)',
        },
        {
            name: 'Variable Expenses',
            value: Math.round(variableExpenses),
            color: 'hsl(173, 58%, 39%)',
        },
    ];
}

/**
 * Transform backend response to decadal expense data (10-day periods)
 */
export function transformToDecadalExpenseData(data: BackendResponse) {
    // Group transactions by 10-day periods
    const periods: Record<
        string,
        { novSpend: number; decSpend: number; janSpend: number }
    > = {
        '1–10': { novSpend: 0, decSpend: 0, janSpend: 0 },
        '11–20': { novSpend: 0, decSpend: 0, janSpend: 0 },
        '21–31': { novSpend: 0, decSpend: 0, janSpend: 0 },
    };

    data.transactions.forEach((t) => {
        if (t.direction === 'debit') {
            const date = new Date(t.date);
            const day = date.getDate();
            const month = date.getMonth(); // 0 = Jan, 10 = Nov, 11 = Dec

            let period: string;
            if (day <= 10) {
                period = '1–10';
            } else if (day <= 20) {
                period = '11–20';
            } else {
                period = '21–31';
            }

            const amount = Math.abs(t.amount);

            if (month === 10) {
                periods[period].novSpend += amount;
            } else if (month === 11) {
                periods[period].decSpend += amount;
            } else if (month === 0) {
                periods[period].janSpend += amount;
            }
        }
    });

    return [
        {
            period: '1–10',
            nov: Math.round(periods['1–10'].novSpend),
            dec: Math.round(periods['1–10'].decSpend),
            jan: Math.round(periods['1–10'].janSpend),
        },
        {
            period: '11–20',
            nov: Math.round(periods['11–20'].novSpend),
            dec: Math.round(periods['11–20'].decSpend),
            jan: Math.round(periods['11–20'].janSpend),
        },
        {
            period: '21–31',
            nov: Math.round(periods['21–31'].novSpend),
            dec: Math.round(periods['21–31'].decSpend),
            jan: Math.round(periods['21–31'].janSpend),
        },
    ];
}

/**
 * Transform backend response to day-wise spend data
 */
export function transformToDayWiseSpendData(data: BackendResponse) {
    // Access daily_average_expenditure from the root level of the response
    const dailyAverage = data.daily_average_expenditure || {};

    const dayOrder = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
    const shortDayNames = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    const weekendDays = ['Saturday', 'Sunday'];

    // Map backend data to chart format
    const result = dayOrder.map((fullDayName, index) => ({
        day: shortDayNames[index],
        amount: Math.round(dailyAverage[fullDayName] || 0),
        isWeekend: weekendDays.includes(fullDayName),
    }));

    return result;
}

/**
 * Transform backend response to merchant split data
 * Shows top 5 merchants only, removes "Others"
 */
export function transformToMerchantData(data: BackendResponse) {
    // Check if we have merchant data from backend insights
    const merchantInsights = (data.insights as any)?.merchant_wise_expenditure || {};
    const totalDebits = Object.values(data.summary.category_wise_spend).reduce(
        (sum, val) => sum + val,
        0
    );

    // If we have merchant data from backend, use it directly
    if (Object.keys(merchantInsights).length > 0) {
        const result = Object.entries(merchantInsights)
            .map(([name, data]: [string, any]) => ({
                name,
                amount: data.total || 0,
                percentage: parseFloat(
                    ((data.total / totalDebits) * 100).toFixed(1)
                ),
            }))
            .sort((a, b) => b.amount - a.amount)
            .slice(0, 3); // Only top 3

        return result;
    }

    // Fallback to pattern matching if no backend merchant data
    const merchantMap: Record<
        string,
        { amount: number; percentage: number }
    > = {};
    const recognizedMerchants = [
        'Amazon',
        'Swiggy',
        'Zomato',
        'Flipkart',
        'BigBasket',
        'Uber',
        'Spotify',
        'Netflix',
        'Paytm',
        'PhonePe',
        'Cred',
        'Ola',
        'Nykaa',
        'Decathlon',
    ];

    // Try to identify merchants from payees
    data.transactions.forEach((t) => {
        if (t.direction === 'debit') {
            for (const merchant of recognizedMerchants) {
                if (t.payee.toLowerCase().includes(merchant.toLowerCase())) {
                    if (!merchantMap[merchant]) {
                        merchantMap[merchant] = { amount: 0, percentage: 0 };
                    }
                    merchantMap[merchant].amount += Math.abs(t.amount);
                    break;
                }
            }
        }
    });

    // Calculate percentages and create result
    const result = Object.entries(merchantMap)
        .map(([name, data]) => ({
            name,
            amount: Math.round(data.amount),
            percentage: parseFloat(
                ((data.amount / totalDebits) * 100).toFixed(1)
            ),
        }))
        .sort((a, b) => b.amount - a.amount)
        .slice(0, 3); // Only top 3, no "Others"

    return result;
}

/**
 * Transform backend response to category inflation data
 */
export function transformToCategoryInflationData(data: BackendResponse) {
    const categoryData: Record<
        string,
        { month1: number; month2: number; month3: number }
    > = {};

    data.transactions.forEach((t) => {
        if (t.direction === 'debit') {
            const date = new Date(t.date);
            const month = date.getMonth();
            const category = t.category;

            if (!categoryData[category]) {
                categoryData[category] = { month1: 0, month2: 0, month3: 0 };
            }

            const amount = Math.abs(t.amount);

            if (month === 10) {
                categoryData[category].month1 += amount;
            } else if (month === 11) {
                categoryData[category].month2 += amount;
            } else if (month === 0) {
                categoryData[category].month3 += amount;
            }
        }
    });

    return Object.entries(categoryData)
        .map(([category, data]) => ({
            category,
            month1: Math.round(data.month1),
            month2: Math.round(data.month2),
            month3: Math.round(data.month3),
        }))
        .sort(
            (a, b) =>
                b.month1 + b.month2 + b.month3 - (a.month1 + a.month2 + a.month3)
        )
        .slice(0, 5);
}

/**
 * Transform backend response to health score data
 */
/**
 * Transform backend response to health score data
 * Uses LLM-generated structured data if available
 */
export function transformToHealthScoreData(data: BackendResponse) {
    // Try to use LLM-generated health score first
    if (data.insights?.health_score) {
        return data.insights.health_score;
    }

    const totalIncome = data.summary.total_income;
    const totalSpent = Object.values(data.summary.category_wise_spend).reduce(
        (sum, val) => sum + val,
        0
    );
    const savingsPercentage = ((totalIncome - totalSpent) / totalIncome) * 100;

    // Calculate score based on savings rate and other factors
    let score = 50;

    if (savingsPercentage >= 30) score += 20;
    else if (savingsPercentage >= 20) score += 15;
    else if (savingsPercentage >= 10) score += 10;

    // Add points for transaction diversity
    const uniqueCategories = new Set(
        data.transactions.map((t) => t.category)
    ).size;
    if (uniqueCategories >= 8) score += 15;
    else if (uniqueCategories >= 5) score += 10;

    // Check for overdrafts or very low balance
    const minBalance = Math.min(...data.transactions.map((t) => t.balance));
    if (minBalance > 10000) score += 10;

    score = Math.min(100, score);

    const label = score >= 70 ? 'Good' : score >= 50 ? 'Fair' : 'Needs Improvement';

    const factors = [
        `Savings rate: ${savingsPercentage.toFixed(1)}%`,
        `Spending across ${uniqueCategories} categories`,
        `${data.transaction_count} transactions analyzed`,
    ];

    return {
        score: Math.round(score),
        label,
        factors,
    };
}

/**
 * Transform backend response to insights
 * Uses LLM-generated insights if available
 */
export function transformToInsightsData(data: BackendResponse) {
    // Try to use LLM-generated insights first
    if (data.insights?.insights && Array.isArray(data.insights.insights) && data.insights.insights.length > 0) {
        return data.insights.insights.map((insight: any, index: number) => ({
            id: index + 1,
            headline: insight.headline || 'Financial Insight',
            description: insight.description || 'Insight analysis',
            severity: insight.severity || 'Info',
        }));
    }

    // Fallback to generated insights
    const insights: Array<{
        id: number;
        headline: string;
        description: string;
        severity: 'Positive' | 'Caution' | 'Info';
    }> = [];

    const totalIncome = data.summary.total_income;
    const totalSpent = Object.values(data.summary.category_wise_spend).reduce(
        (sum, val) => sum + val,
        0
    );
    const savingsPercentage = (
        ((totalIncome - totalSpent) / totalIncome) *
        100
    ).toFixed(1);

    // Insight 1: Strong savings
    if (parseFloat(savingsPercentage) > 25) {
        insights.push({
            id: insights.length + 1,
            headline: 'Strong Savings Momentum',
            description: `You saved ₹${formatCurrency(totalIncome - totalSpent).slice(1)} over the period — ${savingsPercentage}% of your income. Keep it up!`,
            severity: 'Positive',
        });
    }

    // Insight 2: Weekend spending
    const weekendSpend = data.transactions
        .filter(
            (t) =>
                t.direction === 'debit' &&
                [0, 6].includes(new Date(t.date).getDay())
        )
        .reduce((sum, t) => sum + Math.abs(t.amount), 0);

    const weekdaySpend = data.transactions
        .filter(
            (t) =>
                t.direction === 'debit' &&
                ![0, 6].includes(new Date(t.date).getDay())
        )
        .reduce((sum, t) => sum + Math.abs(t.amount), 0);

    if (weekendSpend > weekdaySpend * 1.3) {
        const ratio = (
            ((weekendSpend - weekdaySpend) / weekdaySpend) *
            100
        ).toFixed(0);
        insights.push({
            id: insights.length + 1,
            headline: 'Weekend Spending Surge Detected',
            description: `Your weekend spending is ${ratio}% higher than weekdays. Consider setting weekend budgets.`,
            severity: 'Caution',
        });
    }

    // Insight 3: Micro transactions
    const microTxns = data.transactions.filter(
        (t) => t.direction === 'debit' && Math.abs(t.amount) < 200
    );
    if (microTxns.length > 50) {
        const microTotal = microTxns.reduce((sum, t) => sum + Math.abs(t.amount), 0);
        insights.push({
            id: insights.length + 1,
            headline: 'UPI Micro-transactions Adding Up',
            description: `${microTxns.length} transactions under ₹200 totaled ₹${Math.round(microTotal)}. Small spends can erode savings.`,
            severity: 'Caution',
        });
    }

    // Insight 4: Spending category
    const topCategory = Object.entries(data.summary.category_wise_spend).sort(
        ([, a], [, b]) => b - a
    )[0];
    if (topCategory) {
        const percentage = (
            (topCategory[1] / totalSpent) *
            100
        ).toFixed(1);
        insights.push({
            id: insights.length + 1,
            headline: `High ${topCategory[0]} Spending`,
            description: `${topCategory[0]} accounts for ${percentage}% of your spending. Consider reviewing this category.`,
            severity: 'Info',
        });
    }

    // Insight 5: Transaction count
    if (data.transaction_count > 100) {
        insights.push({
            id: insights.length + 1,
            headline: 'High Transaction Frequency',
            description: `You made ${data.transaction_count} transactions. Consider consolidating payments where possible.`,
            severity: 'Info',
        });
    }

    // Ensure at least 6 insights
    while (insights.length < 6) {
        insights.push({
            id: insights.length + 1,
            headline: 'Balance Check Performed',
            description: `Your account balance ranges from ₹${data.transactions.map((t) => t.balance).reduce((min, curr) => Math.min(min, curr))} to ₹${Math.max(...data.transactions.map((t) => t.balance))}`,
            severity: 'Info',
        });
    }

    return insights;
}
