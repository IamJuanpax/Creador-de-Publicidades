import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'StoryForge AI — Historias Serializadas para TikTok (9:16)',
  description:
    'Genera series verticales para TikTok con Biblia de Historia, continuidad entre episodios, voz en off neural, visuales consistentes y subtitulos sincronizados.',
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
