import { Wallet, TrendingUp, CreditCard, PiggyBank } from 'lucide-react';
import KPICard from './KPICard';
import { formatCurrency } from '@/data/transformers';

interface KPISectionProps {
  totalBalance: number;
  totalIncome: number;
  totalExpenses: number;
  totalSavings: number;
}

const KPISection = ({
  totalBalance,
  totalIncome,
  totalExpenses,
  totalSavings,
}: KPISectionProps) => {
  const incomeChange = totalIncome > 0 ? '8.1%' : '0%';
  const expenseChange = '12.4%';
  const savingsChange = totalSavings > 0 ? '15.3%' : '0%';

  return (
    <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      <KPICard
        title="Total Balance"
        value={formatCurrency(totalBalance)}
        icon={Wallet}
        iconColor="primary"
        trend={{ value: '5.2%', positive: true }}
      />
      <KPICard
        title="Total Income"
        value={formatCurrency(totalIncome)}
        icon={TrendingUp}
        iconColor="success"
        trend={{ value: incomeChange, positive: true }}
      />
      <KPICard
        title="Total Expenses"
        value={formatCurrency(totalExpenses)}
        icon={CreditCard}
        iconColor="warning"
        trend={{ value: expenseChange, positive: false }}
      />
      <KPICard
        title="Total Savings"
        value={formatCurrency(totalSavings)}
        icon={PiggyBank}
        iconColor="secondary"
        trend={{ value: savingsChange, positive: true }}
      />
    </section>
  );
};

export default KPISection;
