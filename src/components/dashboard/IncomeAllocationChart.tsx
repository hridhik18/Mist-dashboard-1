import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { incomeAllocationData, formatCompactCurrency } from '@/data/mockFinanceData';

const IncomeAllocationChart = () => {
  return (
    <div className="dashboard-card h-full">
      <h3 className="section-title mb-1">Income Allocation</h3>
      <p className="text-xs text-muted-foreground mb-3">By necessity & recurrence</p>
      
      <div className="h-40">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={incomeAllocationData}
            layout="vertical"
            margin={{ top: 5, right: 10, left: 5, bottom: 5 }}
          >
            <XAxis 
              type="number" 
              tickFormatter={(value) => formatCompactCurrency(value)}
              axisLine={false}
              tickLine={false}
              tick={{ fill: 'hsl(220, 10%, 55%)', fontSize: 10 }}
            />
            <YAxis 
              dataKey="category" 
              type="category" 
              axisLine={false}
              tickLine={false}
              tick={{ fill: 'hsl(220, 10%, 55%)', fontSize: 11 }}
              width={80}
            />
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
            <Legend 
              wrapperStyle={{ paddingTop: '5px' }}
              iconType="circle"
              iconSize={6}
            />
            <Bar 
              dataKey="recurring" 
              name="Recurring" 
              stackId="a" 
              fill="#ff00fa" 
              radius={[0, 0, 0, 0]}
            />
            <Bar 
              dataKey="nonRecurring" 
              name="Non-Recurring" 
              stackId="a" 
              fill="#57c1fd" 
              radius={[0, 4, 4, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
      
      <p className="chart-caption text-center text-xs mt-2">
        Recurring income forms the stable foundation
      </p>
    </div>
  );
};

export default IncomeAllocationChart;
