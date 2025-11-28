
import type { Metadata } from "next";
import localFont from "next/font/local";
import "./globals.css";
import { TooltipProvider } from "@radix-ui/react-tooltip";

import Navigation from "./components/navigation";
import NavigationDrawer from "./components/drawernav";
import { ThemeProvider } from "./providers/ThemeProvider";
import { Toaster } from "@/components/ui/toaster";
import { PublicEnvScript } from 'next-runtime-env';
import { AuthProvider } from "./auth_context";


const geistSans = localFont({
  src: "./fonts/GeistVF.woff",
  variable: "--font-geist-sans",
  weight: "100 900",
});
const geistMono = localFont({
  src: "./fonts/GeistMonoVF.woff",
  variable: "--font-geist-mono",
  weight: "100 900",
});

export const metadata: Metadata = {
  title: "NSK SmartLAB",
  description: "Smartlab landing",
};

export default async function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {


  return (
    <html lang="en">
      <head>
        <PublicEnvScript />

      </head>
      <body className={`${geistSans.variable} ${geistMono.variable} antialiased`}>
        <ThemeProvider attribute="class" defaultTheme="system" enableSystem>
            <TooltipProvider>
              <div className="flex min-h-screen w-full flex-col bg-muted/40">
                <AuthProvider>
                  <Navigation />
                </AuthProvider>
                <div className="flex flex-col sm:gap-4 sm:py-4 sm:pl-14">
                  <header className="sticky top-0 z-30 flex h-14 items-center gap-4 border-b bg-background px-4 sm:static sm:h-auto sm:border-0 sm:bg-transparent sm:px-6">
                    <NavigationDrawer />
                  </header>
                  {children}
                  <Toaster />
                </div>

              </div>
            </TooltipProvider>
        </ThemeProvider>

      </body>
    </html>
  );
}
