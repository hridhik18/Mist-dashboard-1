import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip } from 'recharts';
import { formatCompactCurrency } from '@/data/transformers';

interface ExpenseCompositionData {
  name: string;
  value: number;
  color: string;
}

interface ExpenseCompositionChartProps {
  data: ExpenseCompositionData[];
  totalIncome: number;
}

// Update colors for neon theme
const NEON_COLORS = ['#ff00fa', '#57c1fd'];

const ExpenseCompositionChart = ({ data: expenseCompositionData, totalIncome }: ExpenseCompositionChartProps) => {
  const fixedPercentage = Math.round((expenseCompositionData[0].value / totalIncome) * 100);
  
  return (
    <div className="dashboard-card h-full">
      <h3 className="section-title mb-1">Fixed vs Variable Expenses</h3>
      <p className="text-xs text-muted-foreground mb-3">How your spending is structured</p>
      
      <div className="h-40 relative">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={expenseCompositionData}
              cx="50%"
              cy="50%"
              innerRadius={40}
              outerRadius={60}
              paddingAngle={4}
              dataKey="value"
            >
              {expenseCompositionData.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={NEON_COLORS[index % NEON_COLORS.length]} />
              ))}
            </Pie>
            <Tooltip
              formatter={(value: number) => formatCompactCurrency(value)}
              contentStyle={{
                backgroundColor: 'hsl(220, 20%, 10%)',
                border: '1px solid hsl(220, 15%, 20%)',
                borderRadius: '8px',
                boxShadow: '0 4px 20px rgba(0,0,0,0.4)',
                color: '#fff',
              }}
              labelStyle={{ color: 'hsl(220, 10%, 70%)' }}
            />
          </PieChart>
        </ResponsiveContainer>
        
        {/* Center label */}
        <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
          <div className="text-center">
            <p className="text-xl font-bold text-foreground">{fixedPercentage}%</p>
            <p className="text-[10px] text-muted-foreground">locked</p>
          </div>
        </div>
      </div>
      
      {/* Legend */}
      <div className="flex justify-center gap-4 mt-1">
        {expenseCompositionData.map((item, index) => (
          <div key={item.name} className="flex items-center gap-1.5">
            <div 
              className="w-2 h-2 rounded-full" 
              style={{ backgroundColor: NEON_COLORS[index % NEON_COLORS.length] }}
            />
            <span className="text-[10px] text-muted-foreground">{item.name}</span>
          </div>
        ))}
      </div>
      
      <p className="chart-caption text-center text-xs mt-2">
        {fixedPercentage}% of income goes to fixed commitments
      </p>
    </div>
  );
};

export default ExpenseCompositionChart;
