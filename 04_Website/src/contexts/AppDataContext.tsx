import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import type { AppData } from '../types';
import { loadAppData } from '../services/dataService';

interface AppDataContextValue {
  data: AppData | null;
  loading: boolean;
  error: string | null;
  retry: () => void;
}
const Context = createContext<AppDataContextValue | null>(null);

export function AppDataProvider({ children }: { children: ReactNode }) {
  const [data, setData] = useState<AppData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [generation, setGeneration] = useState(0);
  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    setError(null);
    loadAppData().then((next) => {
      if (!cancelled) setData(next);
    }).catch((reason: unknown) => {
      if (!cancelled) setError(reason instanceof Error ? reason.message : 'Question data could not be loaded.');
    }).finally(() => {
      if (!cancelled) setLoading(false);
    });
    return () => { cancelled = true; };
  }, [generation]);
  return <Context.Provider value={{ data, loading, error, retry: () => setGeneration((value) => value + 1) }}>{children}</Context.Provider>;
}

export function useAppData(): AppDataContextValue {
  const value = useContext(Context);
  if (!value) throw new Error('useAppData must be used inside AppDataProvider.');
  return value;
}
