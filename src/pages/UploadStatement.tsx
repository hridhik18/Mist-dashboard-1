import { useState, useRef } from 'react';
import { Upload, AlertCircle, CheckCircle, Loader, ShieldCheck } from 'lucide-react';
import { useStatement } from '@/context/StatementContext';
import { uploadStatement } from '@/lib/api';
import { Button } from '@/components/ui/button';
import { useNavigate } from 'react-router-dom';
import UploadProgress from '@/components/UploadProgress';
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from '@/components/ui/tooltip';

const UploadStatement = () => {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploadSuccess, setUploadSuccess] = useState(false);
  const [uploadStep, setUploadStep] = useState(0); // 0: idle, 1: parsing, 2: categorising, 3: generating, 4: complete
  const fileInputRef = useRef<HTMLInputElement>(null);
  const navigate = useNavigate();
  const { setStatementData, isLoading, setIsLoading, error, setError } =
    useStatement();

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const processFile = async (file: File) => {
    // Validate file
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setError('Please upload a PDF file');
      return;
    }

    if (file.size > 10 * 1024 * 1024) {
      // 10MB limit
      setError('File size must be less than 10MB');
      return;
    }

    setSelectedFile(file);
    setError(null);

    // Upload immediately
    await handleUpload(file);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);

    const files = e.dataTransfer.files;
    if (files && files[0]) {
      processFile(files[0]);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const files = e.target.files;
    if (files && files[0]) {
      processFile(files[0]);
    }
  };

  const handleUpload = async (file: File) => {
    setIsLoading(true);
    setError(null);
    setUploadSuccess(false);
    setUploadStep(1); // Start at parsing step

    try {
      // Simulate step progression (backend will process, frontend shows steps)
      const stepInterval = setInterval(() => {
        setUploadStep(prev => {
          if (prev < 3) return prev + 1;
          clearInterval(stepInterval);
          return prev;
        });
      }, 2000);

      const data = await uploadStatement(file);
      clearInterval(stepInterval);
      
      setStatementData(data);
      setUploadSuccess(true);
      setUploadStep(4); // Mark as complete

      // Redirect to dashboard after 2 seconds
      setTimeout(() => {
        navigate('/dashboard');
      }, 2000);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to upload statement');
      setUploadSuccess(false);
      setUploadStep(0); // Reset step on error
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="relative min-h-screen bg-background flex items-center justify-center p-4">
      {/* Top Header Bar */}
      <header className="absolute top-0 left-0 w-full px-6 py-4 flex items-center justify-between border-b border-border/40 bg-background/80 backdrop-blur-sm z-10">
        {/* MiSt.AI Logo (text-based) */}
        <div className="text-2xl font-bold tracking-tight select-none">
          <span className="bg-gradient-to-r from-[#cc44cc] via-[#7744bb] to-[#6644aa] text-transparent bg-clip-text">MiSt</span>
          <span className="text-[#44ddcc]">.AI</span>
        </div>
        {/* Security Badge with Instant Tooltip */}
        <TooltipProvider delayDuration={0}>
          <Tooltip>
            <TooltipTrigger asChild>
              <div className="flex items-center gap-2 text-xs text-muted-foreground bg-muted/60 border border-border/50 rounded-full px-3 py-1.5 cursor-pointer transition-colors hover:bg-muted/80">
                <ShieldCheck className="w-3.5 h-3.5 text-green-400 flex-shrink-0" />
                <span>Bank-level encryption &amp; privacy</span>
              </div>
            </TooltipTrigger>
            <TooltipContent side="bottom" align="end" className="max-w-[280px] text-center p-3">
              <p>Bank-grade security. Your data is encrypted, used exclusively for your personal analysis and never shared with third parties.</p>
            </TooltipContent>
          </Tooltip>
        </TooltipProvider>
      </header>
      <div className="w-full max-w-md">
        <div className="space-y-6">
          {/* Header */}
          <div className="text-center space-y-2">
            <h1 className="text-3xl font-bold text-foreground">
              Upload Bank Statement
            </h1>
            <p className="text-sm text-muted-foreground">
              Supported banks: HDFC, ICICI, Axis, SBI
            </p>
          </div>

          {/* Upload Area */}
          <div
            className={`border-2 border-dashed rounded-lg p-8 transition-all cursor-pointer ${
              dragActive
                ? 'border-primary bg-primary/5'
                : 'border-muted-foreground/30 hover:border-muted-foreground/50'
            } ${uploadSuccess ? 'border-green-500/50 bg-green-500/5' : ''}`}
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current?.click()}
          >
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf"
              onChange={handleChange}
              className="hidden"
              disabled={isLoading}
            />

            <div className="flex flex-col items-center gap-3">
              {uploadSuccess ? (
                <>
                  <CheckCircle className="w-12 h-12 text-green-500" />
                  <div className="text-center">
                    <p className="font-semibold text-green-600">
                      Uploaded successfully!
                    </p>
                    <p className="text-sm text-muted-foreground">
                      Redirecting to dashboard...
                    </p>
                  </div>
                </>
              ) : isLoading ? (
                <div className="w-full">
                  <UploadProgress step={uploadStep} />
                </div>
              ) : (
                <>
                  <Upload className="w-12 h-12 text-muted-foreground" />
                  <div className="text-center">
                    <p className="font-semibold text-foreground">
                      Drag and drop your PDF
                    </p>
                    <p className="text-sm text-muted-foreground">
                      or click to browse
                    </p>
                    <p className="text-xs text-muted-foreground/70 mt-1">
                      (PDF only, up to 10MB)
                    </p>
                  </div>
                </>
              )}
            </div>
          </div>

          {/* Selected File Info */}
          {selectedFile && !uploadSuccess && !isLoading && (
            <div className="bg-muted/50 rounded-lg p-3 text-sm">
              <p className="text-foreground font-medium">Selected file:</p>
              <p className="text-muted-foreground">{selectedFile.name}</p>
              <p className="text-xs text-muted-foreground">
                {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
              </p>
            </div>
          )}

          {/* Error Message */}
          {error && (
            <div className="flex gap-3 bg-red-500/10 border border-red-500/50 rounded-lg p-4">
              <AlertCircle className="w-5 h-5 text-red-500 flex-shrink-0 mt-0.5" />
              <div>
                <p className="font-semibold text-red-600">Error</p>
                <p className="text-sm text-red-600/80">{error}</p>
              </div>
            </div>
          )}

          {/* Info Message */}
          <div className="bg-muted/50 border border-border rounded-lg p-4 text-sm">
            <p className="text-slate-300/90">
              💡 Your statement will be analyzed for spending patterns, merchant
              splits, and financial health insights.
            </p>
          </div>

          {/* Upload Button */}
          {!uploadSuccess && selectedFile && !isLoading && (
            <Button
              onClick={() => handleUpload(selectedFile)}
              className="w-full"
              size="lg"
            >
              Upload Statement
            </Button>
          )}
        </div>
      </div>
    </div>
  );
};

export default UploadStatement;
