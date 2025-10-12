"use client";

import { useState, useEffect } from "react";
import useSWR from 'swr';
import { PromptInputBox } from "@/components/global/PromptInputBox";
import { DashboardGreeting } from "@/components/global/DashboardGreeting";
import { useRouter } from "next/navigation";
import { Report } from "@/types/report";
import { DemoReportCard } from "@/components/global/DemoReportCard";
import { AnimatePresence, motion } from "framer-motion";
import { useCopilotReadable } from "@copilotkit/react-core";

const DEMO_REPORT_TITLE = "Demo Report: Nike vs. Patagonia";
const DEMO_DISMISS_KEY = "alloy_demo_dismissed";

const fetcher = (url: string) => {
    const backendUrl = `http://localhost:8000${url}`;
    return fetch(backendUrl).then((res) => {
        if (!res.ok) {
            throw new Error('Failed to fetch reports');
        }
        return res.json();
    });
};

export default function DashboardPage() {
    const router = useRouter();
    const [isPristine, setIsPristine] = useState(true);

    // Fetch reports to find the demo
    const { data: reports } = useSWR<Report[]>(`/api/v1/reports`, fetcher);

    const [demoReport, setDemoReport] = useState<Report | null>(null);
    const [showDemoCard, setShowDemoCard] = useState(false);

    useEffect(() => {
        if (reports) {
            const foundDemo = reports.find(r => r.title === DEMO_REPORT_TITLE);
            // Check localStorage only after a slight delay to prevent flash of content on load
            setTimeout(() => {
                const isDismissed = localStorage.getItem(DEMO_DISMISS_KEY) === 'true';
                if (foundDemo && !isDismissed) {
                    setDemoReport(foundDemo);
                    setShowDemoCard(true);
                } else {
                    setDemoReport(null);
                    setShowDemoCard(false);
                }
            }, 200);
        }
    }, [reports]);

    const handleDismissDemo = () => {
        setShowDemoCard(false);
        localStorage.setItem(DEMO_DISMISS_KEY, 'true');
    };

    const onReportCreated = () => {
        // After a report is created, reset the state and redirect
        setIsPristine(true);
        router.push('/dashboard/reports');
    };

    // Provide context to CopilotKit about the dashboard state and available reports
    useCopilotReadable({
        description: "Dashboard overview with available reports and system status. The user can create new cultural due diligence reports from this page by entering company names.",
        value: {
            page: "Dashboard",
            available_reports: reports?.slice(0, 5).map(r => ({
                id: r.id,
                title: r.title,
                companies: `${r.acquirer_brand} → ${r.target_brand}`,
                score: r.analysis?.cultural_compatibility_score,
                status: r.status,
            })) || [],
            total_reports: reports?.length || 0,
            demo_report_available: !!demoReport,
            user_action: isPristine ? "viewing_dashboard" : "creating_report",
        },
    });

    return (
        <div className="relative flex flex-col items-center justify-center min-h-[calc(100vh-8rem)] w-full transition-all duration-500 ease-in-out">
            {/* Subtle background pattern */}
            <div 
              className="absolute inset-0 z-[-1] h-full w-full bg-transparent"
              style={{
                backgroundImage: 'linear-gradient(to right, hsl(var(--border) / 0.4) 1px, transparent 1px), linear-gradient(to bottom, hsl(var(--border) / 0.4) 1px, transparent 1px)',
                backgroundSize: '36px 36px',
                maskImage: 'radial-gradient(ellipse 80% 50% at 50% 0%, #000 70%, transparent 110%)'
              }}
            />
            
            <div className="w-full max-w-3xl flex flex-col items-center gap-8 px-4 py-8">
                <DashboardGreeting isVisible={isPristine} />
            
                <PromptInputBox 
                  onReportCreated={onReportCreated} 
                  onPristineChange={setIsPristine} 
                />
            </div>

            {/* --- MODIFIED: Floating Demo Card Container in Bottom-Right --- */}
            <AnimatePresence>
                {showDemoCard && demoReport && (
                    <motion.div
                        className="fixed bottom-0 right-0 z-50 p-4 sm:p-6"
                        initial={{ opacity: 0, y: 100 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: 100, transition: { duration: 0.3 } }}
                        transition={{ type: 'spring', stiffness: 120, damping: 20, duration: 0.5 }}
                    >
                        <DemoReportCard report={demoReport} onDismiss={handleDismissDemo} />
                    </motion.div>
                )}
            </AnimatePresence>
        </div>
    );
}
