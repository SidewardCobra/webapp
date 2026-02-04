'use client'

type ResultsPanelProps = {
  score?: number
  decision?: 'CORRESPONDANCE' | 'NON_CORRESPONDANCE'
  matchedCount?: number
  probeCount?: number
  refCount?: number
}

export function ResultsPanel({ score, decision, matchedCount, probeCount, refCount }: ResultsPanelProps) {
  return (
    <div className="rounded-2xl bg-white p-6 shadow-sm">
      <h3 className="mb-4 text-lg font-semibold">Résultat</h3>
      <div className="space-y-3">
        {score !== undefined && (
          <div className="flex justify-between">
            <span className="text-gray-600">Score</span>
            <span className="font-mono">{score.toFixed(4)}</span>
          </div>
        )}
        {matchedCount !== undefined && probeCount !== undefined && refCount !== undefined && (
          <div className="flex justify-between text-sm text-gray-500">
            <span>Paires correspondantes</span>
            <span>{matchedCount} / max({probeCount}, {refCount})</span>
          </div>
        )}
        {decision && (
          <div className="mt-4">
            <span
              className={`inline-flex rounded-full px-4 py-2 text-sm font-semibold ${
                decision === 'CORRESPONDANCE' ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
              }`}
            >
              {decision === 'CORRESPONDANCE' ? 'CORRESPONDANCE' : 'NON CORRESPONDANCE'}
            </span>
          </div>
        )}
      </div>
    </div>
  )
}
