"use client";

import { CopilotPopup } from "@copilotkit/react-ui";
import { Sidebar } from "@/components/global/Sidebar";
import { ThemeProvider as NextThemesProvider } from "next-themes";
import { Header } from "@/components/global/Header";

export default function AuthedLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <NextThemesProvider
        attribute="class"
        defaultTheme="system"
        enableSystem
        disableTransitionOnChange
    >
        <div className="flex min-h-screen w-full flex-col bg-background">
            <Sidebar />
            <div className="flex flex-col sm:pl-14">
                <Header />
                <main className="grid flex-1 items-start gap-4 p-4 sm:px-6 sm:py-4 md:gap-8">
                    {children}
                </main>
            </div>
        </div>
        <CopilotPopup />
    </NextThemesProvider>
  );
}
