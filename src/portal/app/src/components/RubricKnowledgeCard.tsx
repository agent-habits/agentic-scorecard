import type { JSX } from 'preact';
import type { RubricPerspective, RubricReference } from '../api/policy-types';

export interface RubricKnowledgeProps {
  summary?: string;
  whatItMeans?: string;
  whyItMatters?: string;
  justification?: string;
  perspectives?: RubricPerspective[];
  references?: RubricReference[];
  heading?: string;
}

export function RubricKnowledgeCard({
  summary,
  whatItMeans,
  whyItMatters,
  justification,
  perspectives = [],
  references = [],
  heading = 'Plain-English Guide',
}: RubricKnowledgeProps): JSX.Element | null {
  const hasAny = Boolean(summary || whatItMeans || whyItMatters || justification || perspectives.length || references.length);
  if (!hasAny) {
    return (
      <div class="panel" style={{ marginBottom: 0 }}>
        <h2 class="panel-title" style={{ marginBottom: '6px' }}>{heading}</h2>
        <p class="muted" style={{ margin: 0, fontSize: '13px' }}>
          Extended narrative context has not been authored for this rubric entry yet. Wave 2 will enrich all remaining entries to canonical Markdown.
        </p>
      </div>
    );
  }

  return (
    <section class="panel" aria-label={heading} style={{ marginBottom: 0, display: 'flex', flexDirection: 'column', gap: '14px' }}>
      <div>
        <h2 class="panel-title" style={{ marginBottom: '6px' }}>{heading}</h2>
        {summary && <p style={{ margin: 0, fontSize: '14px', lineHeight: 1.55 }}>{summary}</p>}
      </div>

      {(whatItMeans || whyItMatters || justification) && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '12px' }}>
          {whatItMeans && (
            <div style={{ border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', padding: '10px 12px' }}>
              <h3 style={{ margin: '0 0 4px', fontSize: '12px', textTransform: 'uppercase', letterSpacing: '0.04em', color: 'var(--ink-2)' }}>What it means</h3>
              <p class="sec-ink" style={{ margin: 0, fontSize: '13px', lineHeight: 1.5 }}>{whatItMeans}</p>
            </div>
          )}
          {whyItMatters && (
            <div style={{ border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', padding: '10px 12px' }}>
              <h3 style={{ margin: '0 0 4px', fontSize: '12px', textTransform: 'uppercase', letterSpacing: '0.04em', color: 'var(--ink-2)' }}>Why it matters</h3>
              <p class="sec-ink" style={{ margin: 0, fontSize: '13px', lineHeight: 1.5 }}>{whyItMatters}</p>
            </div>
          )}
          {justification && (
            <div style={{ border: '1px solid var(--rule)', borderRadius: 'var(--r-sm)', padding: '10px 12px' }}>
              <h3 style={{ margin: '0 0 4px', fontSize: '12px', textTransform: 'uppercase', letterSpacing: '0.04em', color: 'var(--ink-2)' }}>Why it belongs</h3>
              <p class="sec-ink" style={{ margin: 0, fontSize: '13px', lineHeight: 1.5 }}>{justification}</p>
            </div>
          )}
        </div>
      )}

      {perspectives.length > 0 && (
        <div>
          <h3 style={{ margin: '0 0 8px', fontSize: '13px', fontWeight: 600 }}>Perspectives &amp; trade-offs</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
            {perspectives.map((p, i) => (
              <div key={i} style={{ display: 'flex', gap: '8px', alignItems: 'baseline', fontSize: '13px', flexWrap: 'wrap' }}>
                <span class="badge tone-neutral" style={{ flexShrink: 0 }}>{p.lens}</span>
                <span class="sec-ink" style={{ flex: 1, minWidth: '200px', lineHeight: 1.45 }}>{p.summary}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {references.length > 0 && (
        <div>
          <h3 style={{ margin: '0 0 8px', fontSize: '13px', fontWeight: 600 }}>References &amp; further reading</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {references.map((r, i) => (
              <div key={i} style={{ borderLeft: '2px solid var(--border)', paddingLeft: '10px', fontSize: '13px' }}>
                <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', alignItems: 'baseline' }}>
                  {r.url ? (
                    <a class="u-link" href={r.url} target="_blank" rel="noreferrer" style={{ fontWeight: 600 }}>{r.title}</a>
                  ) : (
                    <strong>{r.title}</strong>
                  )}
                  {r.author && <span class="muted">— {r.author}</span>}
                  {r.kind && <span class="badge tone-neutral mono" style={{ fontSize: '10.5px' }}>{r.kind}</span>}
                  {r.section && <span class="muted" style={{ fontSize: '12px' }}>({r.section})</span>}
                </div>
                {r.whyRead && <div class="sec-ink" style={{ fontSize: '12.5px', marginTop: '2px' }}>{r.whyRead}</div>}
                {r.agentResearchHint && (
                  <details style={{ marginTop: '4px' }}>
                    <summary class="muted" style={{ fontSize: '12px', cursor: 'pointer' }}>Agent deep-research hint</summary>
                    <div class="muted" style={{ fontSize: '12px', marginTop: '2px', paddingLeft: '6px' }}>{r.agentResearchHint}</div>
                  </details>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </section>
  );
}
