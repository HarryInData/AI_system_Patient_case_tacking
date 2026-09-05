import "./styles/dashboard.css";

export const metadata = {
  title: "MediKiosk — Doctor Consultation Dashboard",
  description: "AI-Powered Clinical History & Verified Case Records",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
