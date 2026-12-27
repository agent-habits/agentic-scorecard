import type { JSX } from 'preact';
import { useEffect, useState } from 'preact/hooks';
import { signal } from '@preact/signals';

export interface ToastItem {
  id: number;
  message: string;
}

export const toastsSignal = signal<ToastItem[]>([]);
let nextToastId = 1;

export function pushToast(message: string): void {
  const id = nextToastId++;
  toastsSignal.value = [...toastsSignal.value, { id, message }];
  setTimeout(() => {
    toastsSignal.value = toastsSignal.value.filter((t) => t.id !== id);
  }, 3500);
}

export function ToastHost(): JSX.Element {
  const items = toastsSignal.value;
  return (
    <div class="toast-host" aria-live="polite" aria-atomic="true">
      {items.map((t) => (
        <div key={t.id} class="toast" role="status">{t.message}</div>
      ))}
    </div>
  );
}

export function Drawer({
  open,
  title,
  onClose,
  children,
}: {
  open: boolean;
  title: string;
  onClose: () => void;
  children: preact.ComponentChildren;
}): JSX.Element | null {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, onClose]);

  if (!open) return null;
  return (
    <>
      <div class="scrim" onClick={onClose} />
      <aside class="drawer" role="dialog" aria-modal="true" aria-label={title}>
        <div class="overlay-hdr">
          <strong>{title}</strong>
          <button type="button" class="btn sm ghost" onClick={onClose} aria-label="Close">Close</button>
        </div>
        <div class="overlay-body">{children}</div>
      </aside>
    </>
  );
}

export function Dialog({
  open,
  title,
  onClose,
  children,
}: {
  open: boolean;
  title: string;
  onClose: () => void;
  children: preact.ComponentChildren;
}): JSX.Element | null {
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [open, onClose]);

  if (!open) return null;
  return (
    <>
      <div class="scrim" onClick={onClose} />
      <div class="dialog" role="dialog" aria-modal="true" aria-label={title}>
        <div class="overlay-hdr">
          <strong>{title}</strong>
          <button type="button" class="btn sm ghost" onClick={onClose} aria-label="Close dialog">Esc</button>
        </div>
        <div class="overlay-body">{children}</div>
      </div>
    </>
  );
}

export function CopyCommand({ command }: { command: string }): JSX.Element {
  const [copied, setCopied] = useState(false);
  const onCopy = () => {
    navigator.clipboard?.writeText(command).then(() => {
      setCopied(true);
      pushToast('Copied command to clipboard.');
      setTimeout(() => setCopied(false), 1800);
    }).catch(() => pushToast('Copy failed — select command manually.'));
  };
  return (
    <div class="copy-cmd">
      <code style={{ flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{command}</code>
      <button type="button" class="btn sm ghost" onClick={onCopy}>{copied ? 'Copied' : 'Copy'}</button>
    </div>
  );
}
