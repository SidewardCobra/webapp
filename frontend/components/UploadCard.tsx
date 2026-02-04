'use client'

import { useCallback, useEffect, useState } from 'react'
import { ImagePlus } from 'lucide-react'

type UploadCardProps = {
  onFileSelect: (file: File) => void
  accept?: string
  disabled?: boolean
}

export function UploadCard({ onFileSelect, accept = 'image/*', disabled }: UploadCardProps) {
  const [drag, setDrag] = useState(false)
  const [preview, setPreview] = useState<string | null>(null)

  useEffect(() => {
    return () => {
      if (preview) URL.revokeObjectURL(preview)
    }
  }, [preview])

  const handleFile = useCallback((file: File) => {
    if (!file.type.startsWith('image/')) return
    setPreview((prev) => {
      if (prev) URL.revokeObjectURL(prev)
      return URL.createObjectURL(file)
    })
    onFileSelect(file)
  }, [onFileSelect])

  const onDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDrag(false)
    const f = e.dataTransfer.files[0]
    if (f) handleFile(f)
  }, [handleFile])

  const onDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setDrag(true)
  }, [])

  const onDragLeave = useCallback(() => setDrag(false), [])

  const onInputChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0]
    if (f) handleFile(f)
  }, [handleFile])

  return (
    <div
      onDrop={onDrop}
      onDragOver={onDragOver}
      onDragLeave={onDragLeave}
      className={`
        relative flex min-h-[200px] cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-6 transition-colors
        ${drag ? 'border-blue-500 bg-blue-50' : 'border-gray-300 bg-white hover:border-gray-400'}
        ${disabled ? 'pointer-events-none opacity-60' : ''}
      `}
    >
      <input
        type="file"
        accept={accept}
        onChange={onInputChange}
        className="absolute inset-0 cursor-pointer opacity-0"
        disabled={disabled}
      />
      {preview ? (
        <img
          src={preview}
          alt="Preview"
          className="max-h-[180px] max-w-full rounded-lg object-contain"
        />
      ) : (
        <>
          <div className="rounded-full bg-gray-100 p-5">
            <ImagePlus className="h-12 w-12 text-gray-500" strokeWidth={1.5} />
          </div>
          <p className="mt-2 text-sm text-gray-600">Glissez-déposez ou cliquez pour envoyer</p>
        </>
      )}
    </div>
  )
}
