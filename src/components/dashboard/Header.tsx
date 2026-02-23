import { Sparkles } from 'lucide-react';

interface HeaderProps {
  dateRange?: { startDate: string; endDate: string };
  accountHolder?: string;
  bank?: string;
}

const Header = ({ dateRange, accountHolder, bank }: HeaderProps) => {
  // Calculate period description
  const getPeriodDescription = () => {
    if (!dateRange || !dateRange.startDate || !dateRange.endDate) {
      return '3-Month Financial Overview';
    }

    const startDate = new Date(dateRange.startDate);
    const endDate = new Date(dateRange.endDate);
    const daysDiff = Math.floor((endDate.getTime() - startDate.getTime()) / (1000 * 60 * 60 * 24));

    if (daysDiff < 31) return `${daysDiff}-Day Financial Overview`;
    if (daysDiff < 90) return `${Math.round(daysDiff / 7)}-Week Financial Overview`;
    return `${Math.round(daysDiff / 30)}-Month Financial Overview`;
  };

  const dateRangeDisplay = dateRange?.startDate && dateRange?.endDate ? `${dateRange.startDate} — ${dateRange.endDate}` : 'Nov 2024 — Jan 2025';

  return (
    <header className="sticky top-0 z-50 bg-background/80 backdrop-blur-xl border-b border-border/50">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center gap-3">
            <div className="flex items-center justify-center w-9 h-9 rounded-lg gradient-primary">
              <Sparkles className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-xl font-bold">
                <span className="text-foreground">Mi</span>
                <span className="gradient-text">St</span>
                <span className="text-foreground">.AI</span>
              </h1>
            </div>
          </div>
          <div className="text-right">
            <p className="text-sm font-medium text-foreground">{getPeriodDescription()}</p>
            <p className="text-xs text-muted-foreground">{dateRangeDisplay}</p>
            {accountHolder && bank && (
              <p className="text-xs text-muted-foreground/80 mt-1">
                {accountHolder} • {bank}
              </p>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};

export default Header;
