import {
  CopilotRuntime,
  OpenAIAdapter,
  copilotRuntimeNextJSAppRouterEndpoint,
} from "@copilotkit/runtime";
import { NextRequest } from "next/server";

const BACKEND_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const POST = async (req: NextRequest) => {
  const { handleRequest } = copilotRuntimeNextJSAppRouterEndpoint({
    runtime: new CopilotRuntime({
      actions: [
        {
          name: "list_reports",
          description: "Get a list of all completed reports in the system. Returns report summaries including IDs, titles, companies, compatibility scores, and creation dates.",
          parameters: [],
          handler: async () => {
            try {
              const response = await fetch(`${BACKEND_URL}/api/v1/reports`);
              if (!response.ok) {
                return { error: "Failed to fetch reports" };
              }
              const reports = await response.json();
              
              if (!reports || reports.length === 0) {
                return { message: "No reports found in the system." };
              }
              
              const reportSummaries = reports.slice(0, 10).map((report: any) => ({
                id: report.id,
                title: report.title,
                acquirer: report.acquirer_brand,
                target: report.target_brand,
                score: report.analysis?.cultural_compatibility_score || "N/A",
                created: report.created_at,
                status: report.status
              }));
              
              return { reports: reportSummaries };
            } catch (error) {
              return { error: "Failed to fetch reports from backend" };
            }
          },
        },
        {
          name: "get_report_details",
          description: "Get detailed information about a specific report by its ID. Returns full analysis including cultural compatibility score, strategic summary, culture clashes, and growth opportunities.",
          parameters: [
            {
              name: "report_id",
              type: "string",
              description: "UUID of the report to retrieve",
              required: true,
            },
          ],
          handler: async (args: any) => {
            const { report_id } = args;
            try {
              const response = await fetch(`${BACKEND_URL}/api/v1/reports/${report_id}`);
              if (!response.ok) {
                return { error: "Report not found" };
              }
              const report = await response.json();
              
              return {
                title: report.title,
                acquirer: report.acquirer_brand,
                target: report.target_brand,
                score: report.analysis?.cultural_compatibility_score,
                affinity_score: report.analysis?.affinity_overlap_score,
                strategic_summary: report.analysis?.strategic_summary,
                culture_clashes_count: report.culture_clashes?.length || 0,
                growth_opportunities_count: report.untapped_growths?.length || 0,
                culture_clashes: report.culture_clashes?.slice(0, 3),
                growth_opportunities: report.untapped_growths?.slice(0, 3),
              };
            } catch (error) {
              return { error: "Failed to fetch report details" };
            }
          },
        },
        {
          name: "analyze_cultural_compatibility",
          description: "Get insights about cultural compatibility between two companies from existing reports. Useful for understanding alignment scores, potential issues, and strategic fit.",
          parameters: [
            {
              name: "acquirer",
              type: "string",
              description: "Name of the acquiring company",
              required: true,
            },
            {
              name: "target",
              type: "string",
              description: "Name of the target company",
              required: true,
            },
          ],
          handler: async (args: any) => {
            const { acquirer, target } = args;
            try {
              const response = await fetch(`${BACKEND_URL}/api/v1/reports`);
              if (!response.ok) {
                return { error: "Failed to fetch reports" };
              }
              const reports = await response.json();
              
              const matchingReport = reports.find(
                (r: any) =>
                  r.acquirer_brand.toLowerCase() === acquirer.toLowerCase() &&
                  r.target_brand.toLowerCase() === target.toLowerCase()
              );
              
              if (matchingReport) {
                const analysis = matchingReport.analysis;
                return {
                  found: true,
                  score: analysis?.cultural_compatibility_score,
                  affinity_score: analysis?.affinity_overlap_score,
                  strategic_summary: analysis?.strategic_summary,
                  report_id: matchingReport.id,
                };
              } else {
                return {
                  found: false,
                  message: `No existing analysis found for ${acquirer} → ${target}. You can create a new report to analyze these companies.`,
                };
              }
            } catch (error) {
              return { error: "Failed to analyze compatibility" };
            }
          },
        },
        {
          name: "get_report_summary",
          description: "Get a concise summary of a report's key findings, including compatibility score, main insights, and recommendations. Perfect for quick overviews.",
          parameters: [
            {
              name: "report_id",
              type: "string",
              description: "UUID of the report to summarize",
              required: true,
            },
          ],
          handler: async (args: any) => {
            const { report_id } = args;
            try {
              const response = await fetch(`${BACKEND_URL}/api/v1/reports/${report_id}`);
              if (!response.ok) {
                return { error: "Report not found" };
              }
              const report = await response.json();
              const analysis = report.analysis;
              
              return {
                title: report.title,
                companies: `${report.acquirer_brand} → ${report.target_brand}`,
                compatibility_score: analysis?.cultural_compatibility_score,
                affinity_score: analysis?.affinity_overlap_score,
                culture_clashes: report.culture_clashes?.length || 0,
                growth_opportunities: report.untapped_growths?.length || 0,
                key_insight: analysis?.strategic_summary?.substring(0, 300) + "...",
              };
            } catch (error) {
              return { error: "Failed to get report summary" };
            }
          },
        },
      ],
    }),
    serviceAdapter: new OpenAIAdapter({ 
      model: "gpt-4o-mini",
    }),
    endpoint: "/api/copilotkit",
  });

  return handleRequest(req);
};
