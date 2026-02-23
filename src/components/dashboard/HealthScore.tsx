import { Check } from 'lucide-react';

interface HealthScoreData {
  score: number;
  label: string;
  factors: string[];
}

interface HealthScoreProps {
  healthScore: HealthScoreData;
}

const HealthScore = ({ healthScore }: HealthScoreProps) => {
  const { score, label, factors } = healthScore;
  
  // Calculate the stroke offset for the circular progress
  const circumference = 2 * Math.PI * 70;
  const strokeDashoffset = circumference - (score / 100) * circumference;
  
  // Determine color based on score - using neon colors
  const getScoreColor = (score: number) => {
    if (score >= 70) return '#57c1fd'; // Cyan
    if (score >= 50) return '#ff00fa'; // Magenta
    return '#ff4444'; // Red
  };
  
  const scoreColor = getScoreColor(score);
  
  return (
    <div className="dashboard-card">
      <h3 className="section-title mb-6 text-center">Bank Statement Score</h3>
      
      <div className="flex flex-col lg:flex-row items-center gap-8">
        {/* Circular Score */}
        <div className="relative flex-shrink-0">
          <svg width="180" height="180" className="transform -rotate-90">
            {/* Background circle */}
            <circle
              cx="90"
              cy="90"
              r="70"
              stroke="hsl(220, 20%, 15%)"
              strokeWidth="12"
              fill="none"
            />
            {/* Glow effect */}
            <circle
              cx="90"
              cy="90"
              r="70"
              stroke={scoreColor}
              strokeWidth="12"
              fill="none"
              strokeLinecap="round"
              strokeDasharray={circumference}
              strokeDashoffset={strokeDashoffset}
              className="transition-all duration-1000 ease-out"
              style={{ filter: 'blur(8px)', opacity: 0.5 }}
            />
            {/* Progress circle */}
            <circle
              cx="90"
              cy="90"
              r="70"
              stroke={scoreColor}
              strokeWidth="12"
              fill="none"
              strokeLinecap="round"
              strokeDasharray={circumference}
              strokeDashoffset={strokeDashoffset}
              className="transition-all duration-1000 ease-out"
            />
          </svg>
          {/* Center content */}
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="text-4xl font-bold text-foreground">{score}</span>
            <span 
              className="text-sm font-medium mt-1"
              style={{ color: scoreColor }}
            >
              {label}
            </span>
          </div>
        </div>
        
        {/* Factors */}
        <div className="flex-1 space-y-3">
          <p className="text-sm text-muted-foreground mb-4">
            Your financial health score is based on spending patterns, savings consistency, and debt management.
          </p>
          {factors.map((factor, index) => (
            <div key={index} className="flex items-start gap-3">
              <div className="flex-shrink-0 w-5 h-5 rounded-full bg-success/20 flex items-center justify-center mt-0.5">
                <Check className="w-3 h-3 text-success" />
              </div>
              <span className="text-sm text-foreground">{factor}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default HealthScore;
