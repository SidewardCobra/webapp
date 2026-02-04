import Link from 'next/link'

export default function Home() {
  return (
    <main className="mx-auto max-w-2xl px-4 py-16 text-center">
      <h1 className="text-3xl font-semibold text-gray-900">
        Système de vérification d'empreintes
      </h1>
      <p className="mt-4 text-gray-600">
        Enregistrez des empreintes de référence et vérifiez-les.
      </p>
      <div className="mt-12 flex justify-center gap-6">
        <Link
          href="/enroll"
          className="rounded-xl bg-blue-600 px-6 py-3 font-medium text-white shadow-sm hover:bg-blue-700"
        >
          Enregistrement
        </Link>
        <Link
          href="/verify"
          className="rounded-xl border border-gray-300 bg-white px-6 py-3 font-medium text-gray-700 shadow-sm hover:bg-gray-50"
        >
          Vérification
        </Link>
      </div>
    </main>
  )
}
