export function readUrlParams(search: string): Record<string, string> {
  const params = new URLSearchParams(search);
  const out: Record<string, string> = {};
  params.forEach((v, k) => {
    out[k] = v;
  });
  return out;
}

export function writeUrlParams(updates: Record<string, string | null | undefined>): string {
  const params = new URLSearchParams(typeof window !== 'undefined' ? window.location.search : '');
  for (const [k, v] of Object.entries(updates)) {
    if (v === null || v === undefined || v === '') params.delete(k);
    else params.set(k, v);
  }
  const qs = params.toString();
  return qs ? `?${qs}` : '';
}
