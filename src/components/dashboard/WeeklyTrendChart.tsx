import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, Legend } from 'recharts';
import { formatCompactCurrency } from '@/data/transformers';

interface DecadalExpenseData {
  period: string;
  nov: number;
  dec: number;
  jan: number;
}

interface WeeklyTrendChartProps {
  data: DecadalExpenseData[];
}

const WeeklyTrendChart = ({ data }: WeeklyTrendChartProps) => {
  const totalNov = data.reduce((sum, d) => sum + d.nov, 0);
  const totalDec = data.reduce((sum, d) => sum + d.dec, 0);
  const totalJan = data.reduce((sum, d) => sum + d.jan, 0);
  
  return (
    <div className="dashboard-card">
      <div className="flex items-center justify-between mb-4">
        <div>
          <h3 className="section-title">Expense Trend (10-Day Split)</h3>
          <p className="text-xs text-muted-foreground">Spending pattern across 3 periods per month</p>
        </div>
        <div className="flex gap-4 text-xs text-muted-foreground">
          <span>Nov: {formatCompactCurrency(totalNov)}</span>
          <span>Dec: {formatCompactCurrency(totalDec)}</span>
          <span>Jan: {formatCompactCurrency(totalJan)}</span>
        </div>
      </div>
      
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart
            data={data}
            margin={{ top: 20, right: 20, left: 10, bottom: 20 }}
          >
            <XAxis 
              dataKey="period" 
              axisLine={false}
              tickLine={false}
              tick={{ fill: 'hsl(220, 10%, 55%)', fontSize: 11 }}
            />
            <YAxis 
              tickFormatter={(value) => formatCompactCurrency(value)}
              axisLine={false}
              tickLine={false}
              tick={{ fill: 'hsl(220, 10%, 55%)', fontSize: 11 }}
            />
            <Tooltip
              formatter={(value: number, name: string) => [formatCompactCurrency(value), name]}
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
              wrapperStyle={{ paddingTop: '10px' }}
              iconType="line"
              iconSize={12}
            />
            <Line
              type="monotone"
              dataKey="nov"
              name="November"
              stroke="#ff00fa"
              strokeWidth={2.5}
              dot={{ fill: '#ff00fa', strokeWidth: 0, r: 4 }}
              activeDot={{ fill: '#ff00fa', strokeWidth: 2, stroke: 'white', r: 6 }}
            />
            <Line
              type="monotone"
              dataKey="dec"
              name="December"
              stroke="#57c1fd"
              strokeWidth={2.5}
              dot={{ fill: '#57c1fd', strokeWidth: 0, r: 4 }}
              activeDot={{ fill: '#57c1fd', strokeWidth: 2, stroke: 'white', r: 6 }}
            />
            <Line
              type="monotone"
              dataKey="jan"
              name="January"
              stroke="#0365f7"
              strokeWidth={2.5}
              dot={{ fill: '#0365f7', strokeWidth: 0, r: 4 }}
              activeDot={{ fill: '#0365f7', strokeWidth: 2, stroke: 'white', r: 6 }}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
      
      {/* <p className="chart-caption text-center">
        December saw peak spending due to holiday season
      </p> */}
    </div>
  );
};

export default WeeklyTrendChart;
