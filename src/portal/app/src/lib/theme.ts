import { signal } from '@preact/signals';

export type ThemeMode = 'console' | 'paper';

const STORAGE_KEY = 'agentic-scorecard-theme';

function loadInitialTheme(): ThemeMode {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved === 'paper' || saved === 'console') return saved;
  } catch {
    /* ignore storage restrictions */
  }
  return 'console';
}

export const themeSignal = signal<ThemeMode>(loadInitialTheme());

export function applyTheme(mode: ThemeMode): void {
  themeSignal.value = mode;
  if (typeof document !== 'undefined') {
    document.documentElement.setAttribute('data-theme', mode);
  }
  try {
    localStorage.setItem(STORAGE_KEY, mode);
  } catch {
    /* ignore storage restrictions */
  }
}

export function toggleTheme(): void {
  applyTheme(themeSignal.value === 'console' ? 'paper' : 'console');
}
