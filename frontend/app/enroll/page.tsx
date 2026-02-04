'use client'

import { useState } from 'react'
import { Loader2 } from 'lucide-react'
import { UploadCard } from '@/components/UploadCard'
import { enroll } from '@/lib/api'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'

export default function EnrollPage() {
  const [file, setFile] = useState<File | null>(null)
  const [label, setLabel] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<{
    reference_id: string
    label: string
    template_summary: { total: number; terminations: number; bifurcations: number }
    image_url: string
    overlay_url: string | null
    created_at: string
  } | null>(null)
  const [error, setError] = useState<string | null>(null)

  const handleEnroll = async () => {
    if (!file) return
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const res = await enroll(file, label || undefined)
      setResult(res)
    } catch (e) {
      const msg = e instanceof Error
        ? (e.name === 'AbortError' ? 'Délai dépassé (60 s)' : e.message)
        : 'Échec de l\'enregistrement'
      setError(msg)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="mx-auto max-w-3xl px-4 py-8">
      <h1 className="text-2xl font-semibold">Enregistrement</h1>
      <p className="mt-1 text-gray-600">Envoyez une empreinte de référence pour l'enregistrer.</p>

      <div className="mt-8 space-y-6">
        <div>
          <label className="mb-2 block text-sm font-medium text-gray-700">Libellé (optionnel)</label>
          <input
            type="text"
            value={label}
            onChange={(e) => setLabel(e.target.value)}
            placeholder="ex. Priscille Patate Douce"
            className="w-full rounded-xl border border-gray-300 px-4 py-3 focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
          />
        </div>

        <UploadCard onFileSelect={(f) => { setFile(f); setResult(null); setError(null) }} />

        {error && (
          <div className="rounded-xl bg-red-50 p-4 text-red-700">{error}</div>
        )}

        <button
          onClick={handleEnroll}
          disabled={!file || loading}
          className="w-full rounded-xl bg-blue-600 py-3 font-medium text-white shadow-sm hover:bg-blue-700 disabled:opacity-50"
        >
          {loading ? 'Traitement…' : 'Enregistrer'}
        </button>

        {loading && (
          <div className="flex items-center gap-2 text-sm text-gray-600">
            <Loader2 className="h-5 w-5 animate-spin" />
            Extraction des minuties…
          </div>
        )}

        {result && (
          <div className="space-y-4 rounded-2xl border border-green-200 bg-green-50 p-6">
            <div className="flex items-center gap-2">
              <span className="rounded-full bg-green-600 px-3 py-1 text-sm font-semibold text-white">
                Enregistrement réussi
              </span>
              <span className="font-mono text-green-800">ID: {result.reference_id}</span>
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <p className="mb-2 text-sm font-medium text-gray-700">Image de référence</p>
                <img
                  src={`${API_BASE}${result.image_url}`}
                  alt="Reference"
                  className="max-h-[200px] rounded-lg border border-gray-200 object-contain"
                />
              </div>
              {result.overlay_url && (
                <div>
                  <p className="mb-2 text-sm font-medium text-gray-700">Superposition des minuties</p>
                  <img
                    src={`${API_BASE}${result.overlay_url}`}
                    alt="Minutiae"
                    className="max-h-[200px] rounded-lg border border-gray-200 object-contain"
                  />
                </div>
              )}
            </div>

            <div className="text-sm text-gray-700">
              <p>Terminaisons : {result.template_summary.terminations}</p>
              <p>Bifurcations : {result.template_summary.bifurcations}</p>
              <p>Total minuties : {result.template_summary.total}</p>
            </div>
          </div>
        )}
      </div>
    </main>
  )
}
