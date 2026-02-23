import React, { createContext, useContext, useState, ReactNode } from 'react';
import type { BackendResponse } from '@/lib/api';

interface StatementContextType {
  statementData: BackendResponse | null;
  setStatementData: (data: BackendResponse | null) => void;
  isLoading: boolean;
  setIsLoading: (loading: boolean) => void;
  error: string | null;
  setError: (error: string | null) => void;
  clearStatement: () => void;
}

const StatementContext = createContext<StatementContextType | undefined>(
  undefined
);

export function StatementProvider({ children }: { children: ReactNode }) {
  const [statementData, setStatementData] = useState<BackendResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const clearStatement = () => {
    setStatementData(null);
    setError(null);
  };

  const value: StatementContextType = {
    statementData,
    setStatementData,
    isLoading,
    setIsLoading,
    error,
    setError,
    clearStatement,
  };

  return (
    <StatementContext.Provider value={value}>
      {children}
    </StatementContext.Provider>
  );
}

export function useStatement() {
  const context = useContext(StatementContext);
  if (context === undefined) {
    throw new Error('useStatement must be used within a StatementProvider');
  }
  return context;
}
