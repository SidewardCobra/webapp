const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000'
const FETCH_TIMEOUT_MS = 60000 // 60 s pour l'extraction de minuties

async function fetchWithTimeout(url: string, options: RequestInit, timeout = FETCH_TIMEOUT_MS) {
  const ctrl = new AbortController()
  const id = setTimeout(() => ctrl.abort(), timeout)
  try {
    const res = await fetch(url, { ...options, signal: ctrl.signal })
    return res
  } finally {
    clearTimeout(id)
  }
}

export async function enroll(file: File, label?: string) {
  const form = new FormData()
  form.append('file', file)
  if (label) form.append('label', label)
  const res = await fetchWithTimeout(`${API_BASE}/enroll`, {
    method: 'POST',
    body: form,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Échec de l\'enregistrement')
  }
  return res.json()
}

export async function getReferences() {
  const res = await fetchWithTimeout(`${API_BASE}/references`, {}, 10000)
  if (!res.ok) throw new Error('Échec du chargement des références')
  return res.json()
}

export async function getReference(id: string) {
  const res = await fetchWithTimeout(`${API_BASE}/reference/${id}`, {}, 10000)
  if (!res.ok) throw new Error('Référence introuvable')
  return res.json()
}

export async function verify(refId: string, file: File, threshold: number) {
  const form = new FormData()
  form.append('file', file)
  form.append('threshold', String(threshold))
  const res = await fetchWithTimeout(`${API_BASE}/verify/${refId}`, {
    method: 'POST',
    body: form,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    const msg = err.detail || 'Échec de la vérification'
    throw new Error(res.status === 0 ? 'Délai dépassé ou réseau indisponible' : msg)
  }
  return res.json()
}
