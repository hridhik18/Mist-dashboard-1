import { AlertCircle, CheckCircle2, Info } from 'lucide-react';
import { cn } from '@/lib/utils';

interface InsightCardProps {
  headline: string;
  description: string;
  severity: 'Info' | 'Caution' | 'Positive';
}

const severityConfig = {
  Info: {
    icon: Info,
    bgColor: 'bg-info/20',
    iconColor: 'text-info',
    badgeBg: 'bg-info/20',
    badgeText: 'text-info',
  },
  Caution: {
    icon: AlertCircle,
    bgColor: 'bg-warning/20',
    iconColor: 'text-warning',
    badgeBg: 'bg-warning/20',
    badgeText: 'text-warning',
  },
  Positive: {
    icon: CheckCircle2,
    bgColor: 'bg-success/20',
    iconColor: 'text-success',
    badgeBg: 'bg-success/20',
    badgeText: 'text-success',
  },
};

const InsightCard = ({ headline, description, severity }: InsightCardProps) => {
  const config = severityConfig[severity];
  const Icon = config.icon;
  
  return (
    <div className="insight-card hover:shadow-glow transition-all duration-200">
      <div className="flex items-start gap-3">
        <div className={cn('flex-shrink-0 p-2 rounded-lg', config.bgColor)}>
          <Icon className={cn('w-4 h-4', config.iconColor)} />
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
            <h4 className="text-sm font-medium text-foreground truncate">{headline}</h4>
            <span className={cn(
              'flex-shrink-0 px-2 py-0.5 rounded-full text-xs font-medium',
              config.badgeBg,
              config.badgeText
            )}>
              {severity}
            </span>
          </div>
          <p className="text-sm text-muted-foreground leading-relaxed">
            {description}
          </p>
        </div>
      </div>
    </div>
  );
};

export default InsightCard;
