'use client'

/* ─── Shared colour palette (reused by SymbolChips & DFADiagram) ─── */
export const SYMBOL_COLORS: Record<string, { bg: string; text: string; border: string }> = {
  T: { bg: '#dbeafe', text: '#1e40af', border: '#3b82f6' }, // blue - Terminaison
  B: { bg: '#fef3c7', text: '#92400e', border: '#f59e0b' }, // amber - Bifurcation
  L: { bg: '#d1fae5', text: '#065f46', border: '#10b981' }, // green
  A: { bg: '#ede9fe', text: '#5b21b6', border: '#8b5cf6' }, // purple
}

const SYMBOL_LABELS: Record<string, string> = {
  T: 'terminaison',
  B: 'bifurcation',
  L: 'boucle',
  A: 'voûte',
}

/* ─── AST types ──────────────────────────────────────────────────── */
type SymbolToken = { kind: 'symbol'; char: string; q: string }
type GroupToken  = { kind: 'group';  alts: Token[][]; q: string }
type Token       = SymbolToken | GroupToken

/* ─── Tokeniser: "T+ B+ T" → Token[] ────────────────────────────── */
function tokenise(src: string): Token[] {
  const tokens: Token[] = []
  let i = 0
  while (i < src.length) {
    if (src[i] === ' ') { i++; continue }

    if (src[i] === '(') {
      // find matching ')'
      let depth = 1, j = i + 1
      while (j < src.length && depth > 0) {
        if (src[j] === '(') depth++
        if (src[j] === ')') depth--
        j++
      }
      const inner = src.slice(i + 1, j - 1)
      const alts  = inner.split('|').map(a => tokenise(a.trim()))
      const q     = j < src.length && '+*?'.includes(src[j]) ? src[j++] : ''
      tokens.push({ kind: 'group', alts, q })
      i = j
    } else if (/[A-Z]/.test(src[i])) {
      const char = src[i++]
      const q    = i < src.length && '+*?'.includes(src[i]) ? src[i++] : ''
      tokens.push({ kind: 'symbol', char, q })
    } else {
      i++ // skip unknown
    }
  }
  return tokens
}

/* ─── Sub-components ─────────────────────────────────────────────── */
function SymbolPill({ char, q }: { char: string; q: string }) {
  const c = SYMBOL_COLORS[char] ?? { bg: '#f3f4f6', text: '#1f2937', border: '#9ca3af' }
  return (
    <span
      className="inline-flex items-baseline rounded-lg px-3 py-1.5 text-lg font-bold shadow-sm"
      style={{ background: c.bg, color: c.text, border: `2px solid ${c.border}` }}
    >
      {char}
      {q && <sup className="text-sm ml-0.5 opacity-80">{q}</sup>}
    </span>
  )
}

function GroupPill({ alts, q }: { alts: Token[][]; q: string }) {
  return (
    <span className="inline-flex items-center rounded-lg border-2 border-gray-300 bg-gray-50 px-1.5 py-1 shadow-sm">
      <span className="text-gray-400 font-bold text-lg mr-1">(</span>
      {alts.map((alt, i) => (
        <span key={i} className="flex items-center">
          {i > 0 && <span className="text-gray-400 font-bold mx-1.5 text-lg">|</span>}
          <InlineTokens tokens={alt} />
        </span>
      ))}
      <span className="text-gray-400 font-bold text-lg ml-1">)</span>
      {q && <sup className="text-sm text-gray-500 ml-0.5">{q}</sup>}
    </span>
  )
}

function InlineTokens({ tokens }: { tokens: Token[] }) {
  return (
    <>
      {tokens.map((t, i) =>
        t.kind === 'symbol'
          ? <SymbolPill key={i} char={t.char} q={t.q} />
          : <GroupPill  key={i} alts={t.alts} q={t.q} />
      )}
    </>
  )
}

/* ─── Public component ───────────────────────────────────────────── */
export function RegexVisualizer({ regex }: { regex: string }) {
  const tokens = tokenise(regex)

  /* collect unique symbol chars that appear (for the legend row) */
  const usedChars = new Set<string>()
  const walk = (ts: Token[]) => ts.forEach(t =>
    t.kind === 'symbol' ? usedChars.add(t.char) : t.alts.forEach(walk)
  )
  walk(tokens)

  return (
    <div className="space-y-3">
      {/* label */}
      <p className="text-sm font-semibold text-gray-600 uppercase tracking-wide">
        Expression régulière reconnue
      </p>

      {/* pill row — tokens separated by a subtle concatenation dot */}
      <div className="flex items-center flex-wrap gap-2">
        {tokens.map((t, i) => (
          <span key={i} className="flex items-center gap-2">
            {i > 0 && (
              <span className="text-gray-300 text-lg">·</span>
            )}
            {t.kind === 'symbol'
              ? <SymbolPill char={t.char} q={t.q} />
              : <GroupPill  alts={t.alts} q={t.q} />
            }
          </span>
        ))}
      </div>

      {/* per-symbol legend strip */}
      <div className="flex items-start flex-wrap gap-3 pt-1">
        {Array.from(usedChars).map(ch => {
          const c = SYMBOL_COLORS[ch]
          if (!c) return null
          return (
            <span key={ch} className="flex items-center gap-1.5">
              <span
                className="inline-block w-4 h-4 rounded-md"
                style={{ background: c.bg, border: `1.5px solid ${c.border}` }}
              />
              <span className="text-sm text-gray-500">
                <strong style={{ color: c.text }}>{ch}</strong> = {SYMBOL_LABELS[ch] ?? ch}
              </span>
            </span>
          )
        })}
      </div>
    </div>
  )
}
