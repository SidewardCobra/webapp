'use client'

type ThresholdSliderProps = {
  value: number
  onChange: (v: number) => void
  min?: number
  max?: number
  step?: number
}

export function ThresholdSlider({
  value,
  onChange,
  min = 0,
  max = 1,
  step = 0.05,
}: ThresholdSliderProps) {
  return (
    <div className="rounded-2xl bg-white p-4 shadow-sm">
      <label className="mb-2 flex justify-between text-sm font-medium text-gray-700">
        <span>Seuil de correspondance</span>
        <span>{value.toFixed(2)}</span>
      </label>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={value}
        onChange={(e) => onChange(parseFloat(e.target.value))}
        className="w-full accent-blue-600"
      />
      <p className="mt-1 text-xs text-gray-500">Score ≥ seuil → CORRESPONDANCE</p>
    </div>
  )
}
