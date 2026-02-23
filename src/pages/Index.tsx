import { useNavigate } from 'react-router-dom';
import { useStatement } from '@/context/StatementContext';
import { useEffect } from 'react';
import Header from '@/components/dashboard/Header';
import KPISection from '@/components/dashboard/KPISection';
import WeeklyTrendChart from '@/components/dashboard/WeeklyTrendChart';
import DayWiseSpendChart from '@/components/dashboard/DayWiseSpendChart';
import MerchantSplitChart from '@/components/dashboard/MerchantSplitChart';
import HealthScore from '@/components/dashboard/HealthScore';
import InsightsSection from '@/components/dashboard/InsightsSection';
import Footer from '@/components/dashboard/Footer';
import {
  transformToKPIData,
  transformToDecadalExpenseData,
  transformToDayWiseSpendData,
  transformToMerchantData,
  transformToHealthScoreData,
  transformToInsightsData,
} from '@/data/transformers';

// Helper to get date range from transactions
function getDateRange(statementData: any): { startDate: string; endDate: string } {
  const transactions = statementData.transactions || [];
  if (transactions.length === 0) {
    return { startDate: '', endDate: '' };
  }

  const dates = transactions.map((t: any) => new Date(t.date));
  const startDate = new Date(Math.min(...dates.map((d) => d.getTime())));
  const endDate = new Date(Math.max(...dates.map((d) => d.getTime())));

  const formatDate = (d: Date) => d.toLocaleDateString('en-IN', { year: 'numeric', month: 'short', day: 'numeric' });

  return {
    startDate: formatDate(startDate),
    endDate: formatDate(endDate),
  };
}

// Helper to generate 10-day period labels with partial month markers
function generate10DayPeriodLabels(statementData: any): { monthLabel: string; periods: string[] } {
  const transactions = statementData.transactions || [];
  if (transactions.length === 0) {
    return { monthLabel: '', periods: ['Period 1', 'Period 2', 'Period 3'] };
  }

  const dates = transactions.map((t: any) => new Date(t.date));
  const startDate = new Date(Math.min(...dates.map((d) => d.getTime())));
  const endDate = new Date(Math.max(...dates.map((d) => d.getTime())));

  const startMonth = startDate.getMonth();
  const endMonth = endDate.getMonth();
  const startYear = startDate.getFullYear();
  const endYear = endDate.getFullYear();

  const monthNames = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  
  // Check if statement spans into next month and if months are partial
  const isStartPartial = startDate.getDate() > 1;
  const isEndPartial = endDate.getDate() < 28; // Not a full month
  
  let monthLabel = '';
  if (startMonth === endMonth && startYear === endYear) {
    // Single month
    monthLabel = `${monthNames[startMonth]} ${startYear}`;
  } else {
    // Multiple months
    const startMonthStr = isStartPartial ? `${monthNames[startMonth]} (Partial)` : monthNames[startMonth];
    const endMonthStr = isEndPartial ? `${monthNames[endMonth]} (Partial)` : monthNames[endMonth];
    monthLabel = `${startMonthStr} — ${endMonthStr}`;
  }

  // Generate 10-day period labels (Period 1: 1-10, Period 2: 11-20, Period 3: 21-31)
  const periods = ['1-10', '11-20', '21-31'].map(range => `${range} ${monthLabel.split('—')[0].trim()}`);
  
  return { monthLabel, periods };
}

const Index = () => {
  const navigate = useNavigate();
  const { statementData } = useStatement();

  // Redirect to upload if no data
  useEffect(() => {
    if (!statementData) {
      navigate('/upload');
    }
  }, [statementData, navigate]);

  if (!statementData) {
    return null;
  }

  // Transform data for all components
  const kpiData = transformToKPIData(statementData);
  const decadalExpenseData = transformToDecadalExpenseData(statementData);
  const dayWiseSpendData = transformToDayWiseSpendData(statementData);
  const merchantData = transformToMerchantData(statementData);
  const healthScoreData = transformToHealthScoreData(statementData);
  const insightsData = transformToInsightsData(statementData);
  const dateRange = getDateRange(statementData);

  return (
    <div className="min-h-screen bg-background">
      <Header dateRange={dateRange} accountHolder={statementData.account_holder_name} bank={statementData.bank} />

      <main className="container mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="space-y-6">
          {/* KPI Overview */}
          <section className="animate-fade-in" style={{ animationDelay: '0ms' }}>
            <KPISection
              totalBalance={kpiData.totalBalance}
              totalIncome={kpiData.totalIncome}
              totalExpenses={kpiData.totalExpenses}
              totalSavings={kpiData.totalSavings}
            />
          </section>

          {/* Expense Trend */}
          <section className="animate-fade-in" style={{ animationDelay: '100ms' }}>
            <WeeklyTrendChart data={decadalExpenseData} />
          </section>

          {/* Day-wise Spend & Merchant Split */}
          <section
            className="grid grid-cols-1 lg:grid-cols-2 gap-6 animate-fade-in"
            style={{ animationDelay: '200ms' }}
          >
            <DayWiseSpendChart data={dayWiseSpendData} />
            <MerchantSplitChart data={merchantData} />
          </section>

          {/* Financial Health Score */}
          <section className="animate-fade-in" style={{ animationDelay: '300ms' }}>
            <HealthScore healthScore={healthScoreData} />
          </section>

          {/* Insights Section */}
          <section className="animate-fade-in" style={{ animationDelay: '400ms' }}>
            <InsightsSection insightsData={insightsData} />
          </section>
        </div>
      </main>

      <Footer />
    </div>
  );
};

export default Index;
