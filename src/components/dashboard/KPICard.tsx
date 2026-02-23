import { LucideIcon } from 'lucide-react';
import { cn } from '@/lib/utils';

interface KPICardProps {
  title: string;
  value: string;
  icon: LucideIcon;
  iconColor: 'primary' | 'secondary' | 'success' | 'warning';
  trend?: {
    value: string;
    positive: boolean;
  };
}

const iconColorClasses = {
  primary: 'bg-primary/20 text-primary',
  secondary: 'bg-secondary/20 text-secondary',
  success: 'bg-success/20 text-success',
  warning: 'bg-warning/20 text-warning',
};

const KPICard = ({ title, value, icon: Icon, iconColor, trend }: KPICardProps) => {
  return (
    <div className="dashboard-card group hover:shadow-glow transition-all duration-300">
      <div className="flex items-start justify-between">
        <div className="space-y-1">
          <p className="metric-label">{title}</p>
          <p className="metric-value">{value}</p>
          <p className="text-xs text-muted-foreground">Last 90 days</p>
        </div>
        <div className={cn('p-2.5 rounded-lg', iconColorClasses[iconColor])}>
          <Icon className="w-5 h-5" />
        </div>
      </div>
      {/* {trend && (
        <div className="mt-3 pt-3 border-t border-border/50">
          <span className={cn(
            'text-xs font-medium',
            trend.positive ? 'text-success' : 'text-destructive'
          )}>
            {trend.positive ? '↑' : '↓'} {trend.value}
          </span>
          <span className="text-xs text-muted-foreground ml-1">vs prev. period</span>
        </div>
      )} */}
    </div>
  );
};

export default KPICard;
