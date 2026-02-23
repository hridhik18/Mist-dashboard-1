import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell } from 'recharts';
import { formatCompactCurrency } from '@/data/transformers';
import { Badge } from '@/components/ui/badge';

interface MerchantData {
  name: string;
  amount: number;
  percentage: number;
}

interface MerchantSplitChartProps {
  data: MerchantData[];
}

const NEON_COLORS = [
  '#ff00fa',
  '#57c1fd',
  '#0365f7',
  '#a855f7',
  '#10b981',
  '#64748b',
];

const MerchantSplitChart = ({ data: merchantData }: MerchantSplitChartProps) => {
  // Ensure we only display top 3 merchants
  const topThreeMerchants = merchantData.slice(0, 3);
  
  const topMerchantsConcentration = topThreeMerchants
    .reduce((sum, m) => sum + m.percentage, 0)
    .toFixed(1);

  return (
    <div className="dashboard-card h-full">
      <div className="flex items-start justify-between mb-4">
        <div>
          <h3 className="section-title mb-1">Merchant Split</h3>
          <p className="text-xs text-muted-foreground">Top spending destinations</p>
        </div>
        <Badge variant="secondary" className="text-xs font-medium bg-primary/20 text-primary border-0">
          Top 3: {topMerchantsConcentration}%
        </Badge>
      </div>
      
      <div className="h-52">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={topThreeMerchants}
            layout="vertical"
            margin={{ top: 5, right: 20, left: 80, bottom: 5 }}
          >
            <XAxis 
              type="number"
              tickFormatter={(value) => formatCompactCurrency(value)}
              axisLine={false}
              tickLine={false}
              tick={{ fill: 'hsl(220, 10%, 55%)', fontSize: 10 }}
            />
            <YAxis 
              dataKey="name" 
              type="category"
              axisLine={false}
              tickLine={false}
              tick={{ fill: 'hsl(220, 10%, 55%)', fontSize: 12 }}
              width={75}
            />
            <Tooltip
              formatter={(value: number, name: string, props: any) => [
                `${formatCompactCurrency(value)} (${props.payload.percentage}%)`,
                'Amount'
              ]}
              contentStyle={{
                backgroundColor: 'hsl(220, 20%, 10%)',
                border: '1px solid hsl(220, 15%, 20%)',
                borderRadius: '8px',
                boxShadow: '0 4px 20px rgba(0,0,0,0.4)',
                color: '#fff',
              }}
              labelStyle={{ color: 'hsl(220, 10%, 70%)' }}
              itemStyle={{ color: '#ffffff' }}
            />
            <Bar dataKey="amount" radius={[0, 4, 4, 0]}>
              {topThreeMerchants.map((entry, index) => (
                <Cell key={`cell-${index}`} fill={NEON_COLORS[index % NEON_COLORS.length]} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
      
      {/* <p className="chart-caption text-center">
        Consider diversifying for better deals
      </p> */}
    </div>
  );
};

export default MerchantSplitChart;
