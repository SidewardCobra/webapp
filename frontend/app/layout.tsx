import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'Vérification d\'empreintes',
  description: 'Enregistrer et vérifier des empreintes digitales',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="fr" suppressHydrationWarning>
      <body suppressHydrationWarning>
        <nav className="border-b border-gray-200 bg-white">
          <div className="mx-auto max-w-6xl px-4">
            <div className="flex h-14 items-center gap-6">
              <a href="/" className="text-lg font-semibold">Vérification d'empreintes</a>
              <a href="/enroll" className="text-gray-600 hover:text-gray-900">Enregistrement</a>
              <a href="/verify" className="text-gray-600 hover:text-gray-900">Vérification</a>
            </div>
          </div>
        </nav>
        {children}
      </body>
    </html>
  )
}
