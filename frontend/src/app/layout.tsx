import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MISA - GA4ダッシュボード",
  description: "GA4のCSVをアップロードして、わかりやすいダッシュボードで確認できるツールです",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ja">
      <body className="bg-gray-50 text-gray-900 antialiased">
        {children}
      </body>
    </html>
  );
}
