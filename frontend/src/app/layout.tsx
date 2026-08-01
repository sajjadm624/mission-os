import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Mission OS",
  description: "Operation Australia 2027",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body>{children}</body>
    </html>
  );
}
