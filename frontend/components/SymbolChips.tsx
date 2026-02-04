'use client'

import { SYMBOL_COLORS } from './RegexVisualizer'

/* ─── Props ──────────────────────────────────────────────────── */
export interface SymbolChipsProps {
  sequence: string[]
  /** Index range [startIdx, endIdx) to highlight as "currently reading" */
  highlightRange?: { startIdx: number; endIdx: number }
}

/* ─── Constants ──────────────────────────────────────────────── */
const MAX_CHIPS = 52 // chips rendered before "…+N"

/* ─── Chip status → opacity / ring ───────────────────────────── */
function chipStyle(
  sym: string,
  idx: number,
  range: { startIdx: number; endIdx: number } | undefined
) {
  const c = SYMBOL_COLORS[sym] ?? { bg: '#f3f4f6', text: '#374151', border: '#9ca3af' }

  /* no stepper active → all chips look the same */
  if (!range) {
    return {
      background: c.bg,
      color: c.text,
      border: `1.5px solid ${c.border}`,
      opacity: 1,
      boxShadow: 'none',
    } as React.CSSProperties
  }

  /* stepper active ────────────────────────────────────────────── */
  if (idx >= range.startIdx && idx < range.endIdx) {
    // ── ACTIVE (currently being consumed) ──
    return {
      background: c.border,        // saturated colour
      color: '#fff',
      border: `2px solid ${c.border}`,
      opacity: 1,
      boxShadow: `0 0 6px ${c.border}88`,
      transform: 'scale(1.15)',
    } as React.CSSProperties
  }
  if (idx < range.startIdx) {
    // ── PAST (already consumed) ──
    return {
      background: c.bg,
      color: c.text,
      border: `1.5px solid ${c.border}`,
      opacity: 0.45,
    } as React.CSSProperties
  }
  // ── FUTURE (not yet consumed) ──
  return {
    background: '#f9fafb',
    color: '#9ca3af',
    border: '1.5px solid #e5e7eb',
    opacity: 0.6,
  } as React.CSSProperties
}

/* ─── Component ──────────────────────────────────────────────── */
export function SymbolChips({ sequence, highlightRange }: SymbolChipsProps) {
  if (sequence.length === 0) {
    return (
      <span className="text-sm italic text-gray-400">ε (mot vide)</span>
    )
  }

  const visible = sequence.slice(0, MAX_CHIPS)
  const remaining = sequence.length - MAX_CHIPS

  return (
    <div className="space-y-2">
      {/* chip grid */}
      <div className="flex flex-wrap gap-1" style={{ lineHeight: '1.6' }}>
        {visible.map((sym, i) => (
          <span
            key={i}
            className="inline-flex items-center justify-center rounded-md text-xs font-bold transition-all duration-200"
            style={{
              width: 22,
              height: 22,
              ...chipStyle(sym, i, highlightRange),
            }}
          >
            {sym}
          </span>
        ))}

        {remaining > 0 && (
          <span className="inline-flex items-center justify-center rounded-md text-xs text-gray-400 bg-gray-100 border border-gray-200"
                style={{ width: 36, height: 22 }}>
            +{remaining}
          </span>
        )}
      </div>

      {/* footer: length + stepper hint */}
      <div className="flex items-center justify-between">
        <span className="text-xs text-gray-500">
          |w| = <strong>{sequence.length}</strong>
        </span>
        {highlightRange && (
          <span className="text-xs text-gray-400">
            lecture à l'indice {highlightRange.startIdx}
          </span>
        )}
      </div>
    </div>
  )
}
