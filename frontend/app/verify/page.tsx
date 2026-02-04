'use client'

import { useEffect, useState } from 'react'
import { UploadCard } from '@/components/UploadCard'
import { ReferencePicker, type Reference } from '@/components/ReferencePicker'
import { ThresholdSlider } from '@/components/ThresholdSlider'
import { ResultsPanel } from '@/components/ResultsPanel'
import { RegexVisualizer } from '@/components/RegexVisualizer'
import { SymbolChips }     from '@/components/SymbolChips'
import { DFADiagram }      from '@/components/DFADiagram'
import { CheckCircle2, XCircle, Fingerprint } from 'lucide-react'
import { getReferences, verify } from '@/lib/api'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'

export default function VerifyPage() {
  const [references, setReferences] = useState<Reference[]>([])
  const [loadingRefs, setLoadingRefs] = useState(true)
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [probeFile, setProbeFile] = useState<File | null>(null)
  const [threshold, setThreshold] = useState(0.2)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<{
    score: number
    threshold: number
    decision: string
    matched_pairs_count: number
    probe_minutiae_count: number
    reference_minutiae_count: number
    formal_language?: {
      alphabet: string
      legend: Record<string, string>
      word: string
      sequence: string[]
      word_length: number
      ref_word?: string
    }
    edit_distance?: { score: number; probe_word: string; ref_word: string }
    dfa?: {
      regex?: string
      visited_states: string[]
      visited_edges: Array<{ from: string; symbol: string; to: string }>
      final_state: string
      decision: string
      accepted: boolean
      weighted_score?: number
      diagram_base64: string | null
    }
    final_decision?: string
  } | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [chipRange, setChipRange] = useState<{ startIdx: number; endIdx: number } | undefined>(undefined)
  const [refImageUrl, setRefImageUrl] = useState<string | null>(null)
  const [probePreviewUrl, setProbePreviewUrl] = useState<string | null>(null)

  useEffect(() => {
    if (!probeFile) {
      setProbePreviewUrl((prev) => { if (prev) URL.revokeObjectURL(prev); return null })
      return
    }
    const url = URL.createObjectURL(probeFile)
    setProbePreviewUrl((prev) => { if (prev) URL.revokeObjectURL(prev); return url })
    return () => URL.revokeObjectURL(url)
  }, [probeFile])

  useEffect(() => {
    getReferences()
      .then((r) => setReferences(r.references || []))
      .catch(() => setReferences([]))
      .finally(() => setLoadingRefs(false))
  }, [])

  useEffect(() => {
    if (selectedId) {
      const ref = references.find((r) => r.id === selectedId)
      setRefImageUrl(ref ? `${API_BASE}${ref.image_url}` : null)
    } else {
      setRefImageUrl(null)
    }
  }, [selectedId, references])

  const handleVerify = async () => {
    if (!selectedId || !probeFile) return
    setLoading(true)
    setError(null)
    setResult(null)
    setChipRange(undefined)
    try {
      const res = await verify(selectedId, probeFile, threshold)
      const th = res.threshold ?? threshold ?? 0.2
      const isMatch = res.score >= th
      setResult({
        score: res.score,
        threshold: th,
        decision: isMatch ? 'CORRESPONDANCE' : 'NON_CORRESPONDANCE',
        matched_pairs_count: res.matched_pairs_count,
        probe_minutiae_count: res.probe_minutiae_count,
        reference_minutiae_count: res.reference_minutiae_count,
        formal_language: res.formal_language,
        edit_distance: res.edit_distance,
        dfa: res.dfa,
        final_decision: res.final_decision ?? (isMatch ? 'ACCÈS AUTORISÉ' : 'ACCÈS REFUSÉ'),
      })
    } catch (e) {
      const msg = e instanceof Error
        ? (e.name === 'AbortError' ? 'Délai dépassé (60 s)' : e.message)
        : 'Échec de la vérification'
      setError(msg)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="mx-auto max-w-4xl px-4 py-8">
      <h1 className="text-2xl font-semibold">Vérification</h1>
      <p className="mt-1 text-gray-600">
        Comparez une empreinte sonde avec une référence. Après vérification, la vue langages formels & automates s&apos;affiche en bas.
      </p>

      <div className="mt-8 grid gap-6 lg:grid-cols-2">
        <div className="space-y-6">
          <ReferencePicker
            references={references}
            selectedId={selectedId}
            onSelect={setSelectedId}
            loading={loadingRefs}
          />

          <div>
            <p className="mb-2 text-sm font-medium text-gray-700">Empreinte sonde</p>
            <UploadCard
              onFileSelect={(f) => { setProbeFile(f); setResult(null); setError(null) }}
              disabled={!selectedId}
            />
          </div>

          <ThresholdSlider value={threshold} onChange={setThreshold} />

          <button
            onClick={handleVerify}
            disabled={!selectedId || !probeFile || loading}
            className="w-full rounded-xl bg-blue-600 py-3 font-medium text-white shadow-sm hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? 'Vérification…' : 'Vérifier'}
          </button>

          {error && (
            <div className="rounded-xl bg-red-50 p-4 text-red-700">{error}</div>
          )}
        </div>

        <div className="space-y-4">
          <div>
            <p className="mb-2 text-sm font-medium text-gray-700">Référence</p>
            {refImageUrl ? (
              <img
                src={refImageUrl}
                alt="Reference"
                className="max-h-[240px] w-full rounded-xl border border-gray-200 object-contain bg-gray-50"
              />
            ) : (
              <div className="flex h-[200px] items-center justify-center rounded-xl border border-dashed border-gray-300 bg-gray-50 text-gray-500">
                Sélectionnez une référence
              </div>
            )}
          </div>

          <div>
            <p className="mb-2 text-sm font-medium text-gray-700">Sonde</p>
            {probeFile && probePreviewUrl ? (
              <div className="relative">
                <img
                  src={probePreviewUrl}
                  alt="Probe"
                  className="max-h-[240px] w-full rounded-xl border border-gray-200 object-contain bg-gray-50"
                />
              </div>
            ) : (
              <div className="flex h-[200px] items-center justify-center rounded-xl border border-dashed border-gray-300 bg-gray-50 text-gray-500">
                Envoyer la sonde
              </div>
            )}
          </div>
        </div>
      </div>

      {result && (
        <section className="mt-12 border-t border-gray-200 pt-10">
          {result.formal_language && result.dfa ? (
            <>
              <h2 className="mb-2 text-base font-semibold text-gray-800">Langages formels et automates</h2>
              <p className="mb-6 text-sm text-gray-600">
                Chaîne théorique : Image → Symboles → Langage formel → Automate → Décision
              </p>

              {/* ── DFA Simulation — full width ─────────────────────── */}
              <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm mb-6">
                <h3 className="mb-4 text-sm font-semibold text-gray-800">Simulation DFA</h3>

                {/* coloured regex pills */}
                <RegexVisualizer regex={result.dfa.regex ?? ''} />

                {result.dfa.weighted_score !== undefined && (
                  <p className="mt-3 text-sm text-gray-600">
                    Score DFA pondéré :
                    <span className="ml-1 font-mono font-semibold">{result.dfa.weighted_score}</span>
                  </p>
                )}

                {/* interactive SVG automaton */}
                <div className="mt-5">
                  <DFADiagram
                    visitedStates={result.dfa.visited_states}
                    visitedEdges={result.dfa.visited_edges}
                    accepted={result.dfa.accepted}
                    onStepChange={(range) => setChipRange(range)}
                  />
                </div>
              </div>

              {/* ── Alphabet & Mot  +  Décisions — 2 columns ─── */}
              <div className="grid gap-6 md:grid-cols-2">

                {/* Alphabet & Mot */}
                <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
                  <h3 className="mb-3 text-sm font-semibold text-gray-800">Alphabet &amp; Mot</h3>
                  <p className="mb-1 text-sm text-gray-600">{result.formal_language.alphabet}</p>
                  <ul className="mb-2 text-sm text-gray-500 space-y-0.5">
                    {Object.entries(result.formal_language.legend).map(([k, v]) => (
                      <li key={k}><strong>{k}</strong> : {v}</li>
                    ))}
                  </ul>

                  {/* coloured chips — range highlighted by DFA stepper */}
                  <SymbolChips sequence={result.formal_language.sequence} highlightRange={chipRange} />

                  {result.formal_language.ref_word !== undefined && (
                    <p className="mt-3 text-sm text-gray-500">
                      Mot référence : <span className="font-mono">{result.formal_language.ref_word || 'ε'}</span>
                    </p>
                  )}

                  {result.edit_distance !== undefined && (
                    <div className="mt-3 rounded-lg bg-blue-50 p-3">
                      <p className="text-sm font-medium text-blue-800">Matching par distance d&apos;édition (Levenshtein)</p>
                      <p className="text-sm font-mono font-semibold text-blue-900">Score = {result.edit_distance.score.toFixed(4)}</p>
                      <p className="text-sm text-blue-700">1 − (distance / max(|w₁|, |w₂|))</p>
                    </div>
                  )}
                </div>

                {/* Décisions */}
                <div className="rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
                  <h3 className="mb-4 text-sm font-semibold text-gray-800">Décisions</h3>
                  <div className="space-y-4">
                    <div>
                      <p className="mb-1 text-sm font-medium text-gray-600">1. Décision langage (DFA)</p>
                      <span className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-semibold ${result.dfa.accepted ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                        {result.dfa.accepted ? <CheckCircle2 className="h-4 w-4" /> : <XCircle className="h-4 w-4" />}
                        {result.dfa.decision}
                      </span>
                    </div>
                    <div>
                      <p className="mb-1 text-sm font-medium text-gray-600">2. Décision biométrique</p>
                      <p className="mb-1 text-sm text-gray-600">Score {result.score.toFixed(4)} ≥ seuil {result.threshold} → {result.decision}</p>
                      <p className="mb-1 text-sm text-gray-500">Paires : {result.matched_pairs_count} / max({result.probe_minutiae_count}, {result.reference_minutiae_count})</p>
                      <span className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1 text-sm font-semibold ${result.decision === 'CORRESPONDANCE' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                        {result.decision === 'CORRESPONDANCE' ? <CheckCircle2 className="h-4 w-4" /> : <XCircle className="h-4 w-4" />}
                        {result.decision}
                      </span>
                    </div>
                    <div className="border-t border-gray-200 pt-4">
                      <p className="mb-1 text-sm font-medium text-gray-600">3. Décision finale du système</p>
                      <p className="text-sm text-gray-500">SI (DFA_ACCEPTÉ ET CORRESPONDANCE biométrique ET similarité des mots ≥ 0.4) → ACCÈS AUTORISÉ</p>
                      <span className={`mt-2 inline-flex items-center gap-2 rounded-full px-4 py-2 text-sm font-bold ${result.final_decision === 'ACCÈS AUTORISÉ' ? 'bg-green-200 text-green-900' : 'bg-red-200 text-red-900'}`}>
                        {result.final_decision === 'ACCÈS AUTORISÉ' ? <Fingerprint className="h-4 w-4" /> : <XCircle className="h-4 w-4" />}
                        {result.final_decision}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </>
          ) : (
            <div className="mt-8">
              <ResultsPanel
                score={result.score}
                decision={result.decision === 'CORRESPONDANCE' ? 'CORRESPONDANCE' : 'NON_CORRESPONDANCE'}
                matchedCount={result.matched_pairs_count}
                probeCount={result.probe_minutiae_count}
                refCount={result.reference_minutiae_count}
              />
            </div>
          )}
        </section>
      )}
    </main>
  )
}
