import InsightCard from './InsightCard';
import { Lightbulb } from 'lucide-react';

interface InsightData {
  id: number;
  headline: string;
  description: string;
  severity: 'Positive' | 'Caution' | 'Info';
}

interface InsightsSectionProps {
  insightsData: InsightData[];
}

const InsightsSection = ({ insightsData }: InsightsSectionProps) => {
  return (
    <div className="dashboard-card">
      <div className="flex items-center gap-3 mb-6">
        <div className="p-2 rounded-lg bg-primary/20">
          <Lightbulb className="w-5 h-5 text-primary" />
        </div>
        <div>
          <h3 className="section-title">AI-Powered Insights</h3>
          <p className="text-xs text-muted-foreground">Personalized observations from your spending data</p>
        </div>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {insightsData.map((insight) => (
          <InsightCard
            key={insight.id}
            headline={insight.headline}
            description={insight.description}
            severity={insight.severity}
          />
        ))}
      </div>
    </div>
  );
};

export default InsightsSection;
