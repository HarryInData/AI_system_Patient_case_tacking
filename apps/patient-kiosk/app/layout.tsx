import "./styles/kiosk.css";

export const metadata = {
  title: "MediKiosk — Patient Self Intake",
  description: "AI-Powered Clinical Intake for OPDs",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="hi">
      <body>{children}</body>
    </html>
  );
}
