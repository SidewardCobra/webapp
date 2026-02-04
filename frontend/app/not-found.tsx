import Link from 'next/link'

export default function NotFound() {
  return (
    <main className="mx-auto max-w-xl px-4 py-16 text-center">
      <h1 className="text-4xl font-bold text-gray-900">404</h1>
      <p className="mt-2 text-gray-600">Cette page n&apos;existe pas.</p>
      <div className="mt-8 flex justify-center gap-4">
        <Link
          href="/"
          className="rounded-xl bg-blue-600 px-6 py-3 font-medium text-white hover:bg-blue-700"
        >
          Accueil
        </Link>
        <Link
          href="/enroll"
          className="rounded-xl border border-gray-300 px-6 py-3 font-medium text-gray-700 hover:bg-gray-50"
        >
          Enregistrement
        </Link>
        <Link
          href="/verify"
          className="rounded-xl border border-gray-300 px-6 py-3 font-medium text-gray-700 hover:bg-gray-50"
        >
          Vérification
        </Link>
      </div>
    </main>
  )
}
