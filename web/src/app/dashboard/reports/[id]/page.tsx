"use client";

import useSWR from 'swr';
import { ReportView, ReportViewSkeleton } from '@/components/report/ReportView';
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert"
import { AlertCircle, Download, Loader2 } from 'lucide-react';
import { useParams } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { useState } from 'react';
import { toast } from 'sonner';
import { Report } from '@/types/report';
import { useCopilotReadable } from "@copilotkit/react-core";

const fetcher = (url: string) => fetch(url).then((res) => res.json());

export default function ReportPage() {
    const { id } = useParams<{ id: string }>();
    const { data: report, error, isLoading } = useSWR<Report>(
        `/api/v1/reports/${id}`,
        fetcher
    );
    const [isDownloading, setIsDownloading] = useState(false);

    // Provide context to CopilotKit about the current report being viewed
    useCopilotReadable({
        description: "The currently viewed cultural due diligence report with full analysis details",
        value: report ? {
            id: report.id,
            title: report.title,
            acquirer: report.acquirer_brand,
            target: report.target_brand,
            compatibility_score: report.analysis?.cultural_compatibility_score,
            affinity_score: report.analysis?.affinity_overlap_score,
            strategic_summary: report.analysis?.strategic_summary,
            culture_clashes: report.culture_clashes,
            growth_opportunities: report.untapped_growths,
        } : null,
    });

    const handleDownload = async () => {
        if (!report) return;
        setIsDownloading(true);
        try {
            const res = await fetch(`/api/v1/reports/${report.id}/download-pdf`);
            if (!res.ok) {
                const errorData = await res.json();
                throw new Error(errorData.detail || "Failed to download PDF.");
            }
            const blob = await res.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `DealWitIt_Report_${report.acquirer_brand}_vs_${report.target_brand}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            a.remove();
        } catch (err: any) {
            toast.error("Download Failed", { description: err.message });
        } finally {
            setIsDownloading(false);
        }
    };

    if (isLoading) {
        return <ReportViewSkeleton />;
    }

    if (error) {
        return (
             <div className="container mx-auto py-10">
                <Alert variant="destructive">
                    <AlertCircle className="h-4 w-4" />
                    <AlertTitle>Error</AlertTitle>
                    <AlertDescription>{error.message}</AlertDescription>
                </Alert>
            </div>
        )
    }

    if (!report) {
        return null;
    }

    return (
        <ReportView report={report}>
            <Button onClick={handleDownload} disabled={isDownloading}>
                {isDownloading ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <Download className="mr-2 h-4 w-4" />}
                {isDownloading ? 'Preparing...' : 'Download PDF'}
            </Button>
        </ReportView>
    );
}
