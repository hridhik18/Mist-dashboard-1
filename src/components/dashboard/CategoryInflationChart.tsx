import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { categoryInflationData, formatCompactCurrency } from '@/data/mockFinanceData';

const CategoryInflationChart = () => {
  return (
    <div className="dashboard-card h-full">
      <h3 className="section-title mb-1">Category Inflation</h3>
      <p className="text-xs text-muted-foreground mb-4">Month-over-month spending changes</p>
      
      <div className="h-52">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={categoryInflationData}
            margin={{ top: 10, right: 10, left: -10, bottom: 10 }}
          >
            <XAxis 
              dataKey="category" 
              axisLine={false}
              tickLine={false}
              tick={{ fill: 'hsl(220, 10%, 55%)', fontSize: 10 }}
              angle={-15}
              textAnchor="end"
              height={40}
            />
            <YAxis 
              tickFormatter={(value) => formatCompactCurrency(value)}
              axisLine={false}
              tickLine={false}
              tick={{ fill: 'hsl(220, 10%, 55%)', fontSize: 10 }}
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
              iconSize={8}
            />
            <Bar dataKey="month1" name="Nov" fill="#ff00fa" fillOpacity={0.6} radius={[2, 2, 0, 0]} />
            <Bar dataKey="month2" name="Dec" fill="#57c1fd" radius={[2, 2, 0, 0]} />
            <Bar dataKey="month3" name="Jan" fill="#0365f7" radius={[2, 2, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
      
      <p className="chart-caption text-center">
        Groceries showing consistent upward trend
      </p>
    </div>
  );
};

export default CategoryInflationChart;
