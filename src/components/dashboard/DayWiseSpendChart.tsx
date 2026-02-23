import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { formatCompactCurrency } from '@/data/transformers';

interface DayWiseSpendData {
  day: string;
  amount: number;
  isWeekend: boolean;
}

interface DayWiseSpendChartProps {
  data: DayWiseSpendData[];
}

const DayWiseSpendChart = ({ data }: DayWiseSpendChartProps) => {
  
  return (
    <div className="dashboard-card h-full">
      <h3 className="section-title mb-1">Day-wise Average Spend</h3>
      <p className="text-xs text-muted-foreground mb-4">Spending patterns by day of week</p>
      
      <div className="h-52">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={data}
            margin={{ top: 10, right: 10, left: -10, bottom: 10 }}
          >
            <XAxis 
              dataKey="day" 
              axisLine={false}
              tickLine={false}
              tick={{ fill: 'hsl(220, 10%, 55%)', fontSize: 11 }}
            />
            <YAxis 
              tickFormatter={(value) => formatCompactCurrency(value)}
              axisLine={false}
              tickLine={false}
              tick={{ fill: 'hsl(220, 10%, 55%)', fontSize: 10 }}
            />
            <Tooltip
              cursor={{ fill: 'rgba(255, 255, 255, 0.03)' }}
              formatter={(value: number) => [formatCompactCurrency(value), 'Avg Spend']}
              contentStyle={{
                backgroundColor: 'hsl(220, 20%, 10%)',
                border: '1px solid hsl(220, 15%, 20%)',
                borderRadius: '8px',
                boxShadow: '0 4px 20px rgba(0,0,0,0.4)',
                color: '#fff',
              }}
              labelStyle={{ color: '#fff' }}
              itemStyle={{ color: '#fff' }}
            />
            <Bar dataKey="amount" radius={[4, 4, 0, 0]}>
              {data.map((entry, index) => (
                <Cell 
                  key={`cell-${index}`} 
                  fill={entry.isWeekend ? '#c4b5fd' : '#7c3aed'}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
      
      <div className="flex justify-center gap-4 mt-2">
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded" style={{ backgroundColor: '#7c3aed' }} />
          <span className="text-xs text-muted-foreground">Weekdays</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded" style={{ backgroundColor: '#c4b5fd' }} />
          <span className="text-xs text-muted-foreground">Weekends</span>
        </div>
      </div>
      
      {/* <p className="chart-caption text-center">
        Weekend spending 45% higher than weekdays
      </p> */}
    </div>
  );
};

export default DayWiseSpendChart;
