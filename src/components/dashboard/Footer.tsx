import { Shield, Lock } from 'lucide-react';

const Footer = () => {
  return (
    <footer className="border-t border-border/50 bg-background/50 backdrop-blur-lg">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-6">
            <div className="flex items-center gap-2 text-muted-foreground">
              <Shield className="w-4 h-4" />
              <span className="text-xs">Bank-grade encryption</span>
            </div>
            <div className="flex items-center gap-2 text-muted-foreground">
              <Lock className="w-4 h-4" />
              <span className="text-xs">Your data never leaves your device</span>
            </div>
          </div>
          
          <p className="text-xs text-muted-foreground">
            © 2025 <span className="gradient-text font-medium">Mist.AI</span> — Intelligent financial insights
          </p>
        </div>
      </div>
    </footer>
  );
};

export default Footer;
