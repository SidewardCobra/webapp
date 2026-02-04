'use client'

import { useState, useEffect, useRef, useMemo } from 'react'
import { SkipBack, ChevronLeft, Play, Pause, ChevronRight, SkipForward } from 'lucide-react'

/* ─── Public API ─────────────────────────────────────────────── */
interface Edge {
  from: string
  symbol: string
  to: string
}

export interface DFADiagramProps {
  visitedStates: string[]
  visitedEdges: Edge[]
  accepted: boolean
  /** Fires whenever the stepper moves.  undefined = "show everything" (final view) */
  onStepChange?: (range: { startIdx: number; endIdx: number } | undefined) => void
}

/* ─── Static layout ──────────────────────────────────────────── */
const R = 33 // node radius

interface NodeDef {
  id: string
  x: number
  y: number
  isAccept: boolean
  isStart: boolean
  isReject: boolean
}

const NODES: NodeDef[] = [
  { id: 'S0',     x: 95,  y: 120, isAccept: false, isStart: true,  isReject: false },
  { id: 'S1',     x: 255, y: 120, isAccept: false, isStart: false, isReject: false },
  { id: 'S2',     x: 415, y: 120, isAccept: false, isStart: false, isReject: false },
  { id: 'ACCEPT',x: 580, y: 120, isAccept: true,  isStart: false, isReject: false },
  { id: 'REJECT',x: 95,  y: 255, isAccept: false, isStart: false, isReject: true  },
]

interface EdgeDef {
  from: string
  symbols: string[]
  to: string
  path: string         // SVG <path d="…">
  labelX: number
  labelY: number
}

/*
 * Pre-computed paths.  All circle-edge points use R=33 exactly.
 *   Straight edges:  from circle-edge → to circle-edge
 *   Self-loops:      cubic bezier, exit ≈ -50° enter ≈ -130° (top), or +130°/+50° (bottom)
 */
const EDGES: EdgeDef[] = [
  /* ── straight horizontal ──────────────────────────────── */
  { from:'S0',     symbols:['T'],     to:'S1',
    path:'M 128 120 L 222 120',           labelX:175, labelY:107 },
  { from:'S1',     symbols:['B'],     to:'S2',
    path:'M 288 120 L 382 120',           labelX:335, labelY:107 },
  { from:'S2',     symbols:['T'],     to:'ACCEPT',
    path:'M 448 120 L 547 120',           labelX:498, labelY:107 },

  /* ── vertical (S0 → REJECT) ───────────────────────── */
  { from:'S0',     symbols:['B'],     to:'REJECT',
    path:'M 95 153 L 95 222',             labelX:73,  labelY:188 },

  /* ── self-loops — top arcs ────────────────────────── */
  { from:'S1',     symbols:['T'],     to:'S1',
    path:'M 276 95 C 292 48 218 48 234 95',   labelX:255, labelY:38 },
  { from:'S2',     symbols:['B'],     to:'S2',
    path:'M 436 95 C 452 48 378 48 394 95',   labelX:415, labelY:38 },
  { from:'ACCEPT', symbols:['T','B'], to:'ACCEPT',
    path:'M 601 95 C 617 48 543 48 559 95',   labelX:580, labelY:38 },

  /* ── REJECT self-loop — bottom arc ─────────────── */
  { from:'REJECT', symbols:['T','B'], to:'REJECT',
    path:'M 74 280 C 60 322 130 322 116 280', labelX:95,  labelY:330 },
]

/* ─── Helpers ────────────────────────────────────────────────── */
const eKey = (f: string, s: string, t: string) => `${f}|${s}|${t}`

interface Step {
  edge     : Edge | null
  state    : string
  count    : number   // how many original edges collapsed into this step
  startIdx : number   // first index in visitedEdges[]
  endIdx   : number   // exclusive end
}

/** Deduplicate consecutive identical edges into condensed steps. */
function condense(edges: Edge[]): Step[] {
  const out: Step[] = [{ edge: null, state: 'S0', count: 0, startIdx: 0, endIdx: 0 }]
  let lastKey = ''

  for (let i = 0; i < edges.length; i++) {
    const e = edges[i]
    const k = eKey(e.from, e.symbol, e.to)

    if (k === lastKey) {
      out[out.length - 1].count++
      out[out.length - 1].endIdx = i + 1
    } else {
      out.push({ edge: e, state: e.to, count: 1, startIdx: i, endIdx: i + 1 })
      lastKey = k
    }
  }
  return out
}

type Status = 'active' | 'visited' | 'normal'

/* ─── Component ──────────────────────────────────────────────── */
export function DFADiagram({ visitedStates, visitedEdges, accepted, onStepChange }: DFADiagramProps) {
  const steps   = useMemo(() => condense(visitedEdges), [visitedEdges])
  const maxStep = steps.length - 1

  const [step,    setStep]    = useState(maxStep)   // default → full-result view
  const [playing, setPlaying] = useState(false)
  const timerRef              = useRef<ReturnType<typeof setInterval> | null>(null)

  /* reset step when upstream data changes */
  useEffect(() => { setStep(maxStep); setPlaying(false) }, [maxStep])

  /* notify parent about index range (or undefined when at the end) */
  useEffect(() => {
    if (!onStepChange) return
    if (step >= maxStep) {
      onStepChange(undefined)   // "all consumed" → chips show uniform style
    } else {
      const s = steps[step]
      if (s) onStepChange({ startIdx: s.startIdx, endIdx: s.endIdx })
    }
  }, [step, maxStep, steps, onStepChange])

  /* ── play timer ──────────────────────────────────────────── */
  useEffect(() => {
    if (timerRef.current) clearInterval(timerRef.current)
    if (playing && step < maxStep) {
      timerRef.current = setInterval(() => {
        setStep(prev => {
          const next = prev + 1
          if (next >= maxStep) setPlaying(false)
          return next
        })
      }, 1400)
    }
    return () => { if (timerRef.current) clearInterval(timerRef.current) }
  }, [playing, step, maxStep])

  /* ── derive visual state for this step ───────────────────── */
  const currentState = steps[step]?.state ?? 'S0'
  const activeEdge   = step > 0 ? steps[step]?.edge : null

  const pastKeys = useMemo(() => {
    const s = new Set<string>()
    for (let i = 1; i < step; i++) {
      const e = steps[i]?.edge
      if (e) s.add(eKey(e.from, e.symbol, e.to))
    }
    return s
  }, [step, steps])

  const visitedNodeIds = useMemo(() => {
    const s = new Set<string>()
    for (let i = 0; i <= step; i++) s.add(steps[i]?.state ?? '')
    return s
  }, [step, steps])

  /* status helpers */
  const nodeStatus = (id: string): Status => {
    if (id === currentState)    return 'active'
    if (visitedNodeIds.has(id)) return 'visited'
    return 'normal'
  }

  const edgeStatus = (eDef: EdgeDef): Status => {
    if (activeEdge)
      for (const sym of eDef.symbols)
        if (eKey(eDef.from, sym, eDef.to) === eKey(activeEdge.from, activeEdge.symbol, activeEdge.to))
          return 'active'
    for (const sym of eDef.symbols)
      if (pastKeys.has(eKey(eDef.from, sym, eDef.to)))
        return 'visited'
    return 'normal'
  }

  /* colour maps */
  const nodeC = (st: Status, n: NodeDef) => {
    if (st === 'active')  return { fill: '#3b82f6', stroke: '#1d4ed8', sw: 3 }
    if (st === 'visited') return { fill: '#bfdbfe', stroke: '#3b82f6', sw: 2 }
    if (n.isAccept)       return { fill: '#dcfce7', stroke: '#16a34a', sw: 2.5 }
    if (n.isReject)       return { fill: '#fee2e2', stroke: '#dc2626', sw: 2 }
    return                       { fill: '#ffffff', stroke: '#d1d5db', sw: 1.5 }
  }

  const edgeC = (st: Status) => {
    if (st === 'active')  return { stroke: '#2563eb', sw: 3,   marker: 'url(#a-act)', lbl: '#1e40af' }
    if (st === 'visited') return { stroke: '#22c55e', sw: 2.5, marker: 'url(#a-vis)', lbl: '#16a34a' }
    return                       { stroke: '#9ca3af', sw: 1.5, marker: 'url(#a-nor)', lbl: '#6b7280' }
  }

  /* ── text below diagram ──────────────────────────────────── */
  const stepInfo = (() => {
    if (step === 0) return 'État initial : S0'
    const s = steps[step]
    if (!s?.edge) return ''
    const cnt = s.count > 1 ? ` (×${s.count})` : ''
    return `${s.edge.from} ──${s.edge.symbol}──▶ ${s.edge.to}${cnt}`
  })()

  const breadcrumb = steps.slice(0, step + 1).map(s => s.state).join(' → ')

  /* ── render ──────────────────────────────────────────────── */
  return (
    <div className="w-full">
      {/* ─── SVG ──────────────────────────────────────────── */}
      <svg viewBox="0 0 680 345" className="w-full" style={{ maxHeight: 240 }}>
        <defs>
          {/* arrowhead markers — one per colour */}
          {([
            ['a-nor', '#9ca3af'],
            ['a-vis', '#22c55e'],
            ['a-act', '#2563eb'],
          ] as [string, string][]).map(([id, fill]) => (
            <marker
              key={id} id={id}
              markerWidth="10" markerHeight="7"
              refX="10" refY="3.5"
              orient="auto"
              markerUnits="userSpaceOnUse"
            >
              <path d="M 0 0 L 10 3.5 L 0 7 Z" fill={fill} />
            </marker>
          ))}
        </defs>

        {/* ─── initial-state arrow  ── ▶ S0 ──────────── */}
        <line
          x1="38" y1="120" x2="60" y2="120"
          stroke="#6b7280" strokeWidth="1.5"
          markerEnd="url(#a-nor)"
        />

        {/* ─── edges ──────────────────────────────────── */}
        {EDGES.map((eDef, i) => {
          const st = edgeStatus(eDef)
          const c  = edgeC(st)
          return (
            <g key={`e${i}`}>
              <path
                d={eDef.path}
                fill="none"
                stroke={c.stroke}
                strokeWidth={c.sw}
                markerEnd={c.marker}
                style={{
                  filter: st === 'active'
                    ? 'drop-shadow(0 0 5px rgba(37 99 235 / .6))'
                    : 'none',
                  transition: 'stroke .35s, stroke-width .35s, filter .35s',
                }}
              />
              <text
                x={eDef.labelX} y={eDef.labelY}
                textAnchor="middle"
                dominantBaseline="middle"
                fill={c.lbl}
                fontSize="12"
                fontWeight={st !== 'normal' ? 700 : 500}
                style={{ transition: 'fill .3s', pointerEvents: 'none' }}
              >
                {eDef.symbols.join(', ')}
              </text>
            </g>
          )
        })}

        {/* ─── nodes ──────────────────────────────────── */}
        {NODES.map((n) => {
          const st      = nodeStatus(n.id)
          const c       = nodeC(st, n)
          const txtFill = st === 'active' ? '#fff' : '#1f2937'
          return (
            <g key={n.id}>
              {/* accept-state outer ring */}
              {n.isAccept && (
                <circle
                  cx={n.x} cy={n.y} r={R + 5}
                  fill="none"
                  stroke={c.stroke} strokeWidth={1.5}
                  style={{ transition: 'stroke .35s' }}
                />
              )}
              <circle
                cx={n.x} cy={n.y} r={R}
                fill={c.fill}
                stroke={c.stroke}
                strokeWidth={c.sw}
                style={{
                  filter: st === 'active'
                    ? 'drop-shadow(0 0 7px rgba(37 99 235 / .5))'
                    : 'none',
                  transition: 'fill .35s, stroke .35s, filter .35s',
                }}
              />
              <text
                x={n.x} y={n.y}
                textAnchor="middle"
                dominantBaseline="middle"
                fill={txtFill}
                fontSize="13" fontWeight="700"
                style={{ transition: 'fill .3s', pointerEvents: 'none' }}
              >
                {n.id}
              </text>
            </g>
          )
        })}
      </svg>

      {/* ─── step info ──────────────────────────────────── */}
      <div className="mt-1 text-center">
        <p className="text-sm font-mono text-gray-600" style={{ minHeight: '1.25rem' }}>
          {stepInfo}
        </p>
        <p className="text-sm text-gray-500 mt-1 truncate max-w-lg mx-auto">
          {breadcrumb}
        </p>
      </div>

      {/* ─── playback controls ──────────────────────────── */}
      <div className="flex items-center justify-center gap-2 mt-3 flex-wrap">
        <button
          onClick={() => { setStep(0); setPlaying(false) }}
          className="rounded-lg border border-gray-200 bg-white p-1.5 text-gray-600
                     hover:bg-gray-50 active:bg-gray-100 transition-colors select-none"
          aria-label="Retour au début"
        >
          <SkipBack className="h-4 w-4" />
        </button>
        <button
          onClick={() => { setStep(p => Math.max(0, p - 1)); setPlaying(false) }}
          disabled={step <= 0}
          className="rounded-lg border border-gray-200 bg-white p-1.5 text-gray-600
                     hover:bg-gray-50 active:bg-gray-100 transition-colors select-none
                     disabled:opacity-30 disabled:cursor-not-allowed"
          aria-label="Étape précédente"
        >
          <ChevronLeft className="h-4 w-4" />
        </button>
        <button
          onClick={() => {
            if (step >= maxStep) {
              setStep(0)
              setTimeout(() => setPlaying(true), 40)
            } else {
              setPlaying(p => !p)
            }
          }}
          className="rounded-lg border border-blue-300 bg-blue-50 p-1.5 text-blue-700
                     font-bold hover:bg-blue-100 active:bg-blue-200 transition-colors select-none"
          aria-label={playing ? 'Pause' : 'Lecture'}
        >
          {playing ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
        </button>
        <button
          onClick={() => { setStep(p => Math.min(maxStep, p + 1)); setPlaying(false) }}
          disabled={step >= maxStep}
          className="rounded-lg border border-gray-200 bg-white p-1.5 text-gray-600
                     hover:bg-gray-50 active:bg-gray-100 transition-colors select-none
                     disabled:opacity-30 disabled:cursor-not-allowed"
          aria-label="Étape suivante"
        >
          <ChevronRight className="h-4 w-4" />
        </button>
        <button
          onClick={() => { setStep(maxStep); setPlaying(false) }}
          className="rounded-lg border border-gray-200 bg-white p-1.5 text-gray-600
                     hover:bg-gray-50 active:bg-gray-100 transition-colors select-none"
          aria-label="Aller à la fin"
        >
          <SkipForward className="h-4 w-4" />
        </button>
        <span className="ml-2 text-sm text-gray-500 select-none">
          étape {step} / {maxStep}
        </span>
      </div>
    </div>
  )
}
