import './globals.css'
import type { Metadata } from 'next'

export const metadata: Metadata = {
    title: 'Fandom Perfection',
    description: 'Premium Fandom Scraper',
}

export default function RootLayout({
    children,
}: {
    children: React.ReactNode
}) {
    return (
        <html lang="en" suppressHydrationWarning>
            <body suppressHydrationWarning>{children}</body>
        </html>
    )
}
