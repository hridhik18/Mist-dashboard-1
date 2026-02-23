import { CheckCircle2, Loader } from 'lucide-react';

interface UploadProgressProps {
  step: number; // 0: idle, 1: parsing, 2: categorising, 3: generating insights, 4: complete
}

const UploadProgress = ({ step }: UploadProgressProps) => {
  const steps = [
    { number: 1, title: 'Parsing statement', icon: '📄' },
    { number: 2, title: 'Categorising transactions', icon: '🏷️' },
    { number: 3, title: 'Generating insights', icon: '✨' },
  ];

  return (
    <div className="space-y-4">
      {steps.map((s, index) => {
        const isActive = step === s.number;
        const isComplete = step > s.number;

        return (
          <div key={s.number} className="flex items-start gap-3">
            <div
              className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center transition-all ${
                isComplete
                  ? 'bg-success/20 text-success'
                  : isActive
                  ? 'bg-primary/20 text-primary'
                  : 'bg-muted text-muted-foreground'
              }`}
            >
              {isComplete ? (
                <CheckCircle2 className="w-5 h-5" />
              ) : isActive ? (
                <Loader className="w-5 h-5 animate-spin" />
              ) : (
                <span className="text-sm font-medium">{s.number}</span>
              )}
            </div>
            <div>
              <p
                className={`font-medium transition-colors ${
                  isActive || isComplete ? 'text-foreground' : 'text-muted-foreground'
                }`}
              >
                {s.title}
              </p>
              {isActive && (
                <p className="text-xs text-muted-foreground mt-1">Processing...</p>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
};

export default UploadProgress;
