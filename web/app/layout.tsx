import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'AdForge AI — Fabrica Automatizada de Creativos Publicitarios',
  description:
    'Transforma fotos crudas de productos en packs de creativos listos para pautar en Meta Ads y TikTok Ads.',
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="es" className="dark">
      <body className="min-h-screen font-sans antialiased">{children}</body>
    </html>
  );
}
