import type { JSX } from 'preact';

export function Field({ id, label, children }: { id: string; label: string; children: preact.ComponentChildren }): JSX.Element {
  return (
    <div class="field">
      <label htmlFor={id}>{label}</label>
      {children}
    </div>
  );
}

export function Select({
  id,
  value,
  options,
  ariaLabel,
  onChange,
}: {
  id: string;
  value: string;
  options: Array<{ value: string; label: string }>;
  ariaLabel?: string;
  onChange: (value: string) => void;
}): JSX.Element {
  return (
    <select id={id} class="select" aria-label={ariaLabel} value={value} onChange={(e) => onChange((e.target as HTMLSelectElement).value)}>
      {options.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
    </select>
  );
}

export function Toggle({
  id,
  label,
  checked,
  onChange,
}: {
  id: string;
  label: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
}): JSX.Element {
  return (
    <label htmlFor={id} style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', cursor: 'pointer', fontSize: '13px' }}>
      <input id={id} type="checkbox" checked={checked} onChange={(e) => onChange((e.target as HTMLInputElement).checked)} />
      <span>{label}</span>
    </label>
  );
}
