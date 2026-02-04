'use client'

export type Reference = {
  id: string
  label: string
  image_url: string
  created_at: string
}

type ReferencePickerProps = {
  references: Reference[]
  selectedId: string | null
  onSelect: (id: string) => void
  loading?: boolean
}

export function ReferencePicker({ references, selectedId, onSelect, loading }: ReferencePickerProps) {
  if (loading) {
    return <div className="rounded-2xl bg-white p-4 shadow-sm">Chargement des références…</div>
  }
  if (!references.length) {
    return (
      <div className="rounded-2xl border border-amber-200 bg-amber-50 p-4 text-amber-800">
        Aucune référence enregistrée. Enregistrez au moins une empreinte d'abord.
      </div>
    )
  }
  return (
    <div className="rounded-2xl bg-white p-4 shadow-sm">
      <label className="mb-2 block text-sm font-medium text-gray-700">Référence</label>
      <select
        value={selectedId ?? ''}
        onChange={(e) => onSelect(e.target.value)}
        className="w-full rounded-xl border border-gray-300 px-4 py-3 focus:border-blue-500 focus:ring-1 focus:ring-blue-500"
      >
        <option value="">Sélectionner une référence…</option>
        {references.map((r) => (
          <option key={r.id} value={r.id}>
            {r.label} ({r.id})
          </option>
        ))}
      </select>
    </div>
  )
}
