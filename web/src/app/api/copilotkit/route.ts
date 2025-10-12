import {
  CopilotRuntime,
  OpenAIAdapter,
  copilotRuntimeNextJSAppRouterEndpoint,
} from "@copilotkit/runtime";
import { NextRequest } from "next/server";

const BACKEND_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// Helper to get auth token from request
function getAuthToken(req: NextRequest): string | null {
  const authHeader = req.headers.get("authorization");
  if (authHeader?.startsWith("Bearer ")) {
    return authHeader.substring(7);
  }
  return null;
}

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
        {
          name: "get_culture_clashes",
          description: "Get detailed information about cultural clashes identified in a specific report. Returns the areas of conflict, severity levels, and descriptions of potential issues.",
          parameters: [
            {
              name: "report_id",
              type: "string",
              description: "UUID of the report",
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
              
              if (!report.culture_clashes || report.culture_clashes.length === 0) {
                return { message: "No culture clashes identified in this report." };
              }
              
              return {
                total_clashes: report.culture_clashes.length,
                clashes: report.culture_clashes.map((clash: any) => ({
                  area: clash.area,
                  severity: clash.severity,
                  description: clash.description,
                  recommendation: clash.recommendation || "No specific recommendation provided"
                }))
              };
            } catch (error) {
              return { error: "Failed to fetch culture clashes" };
            }
          },
        },
        {
          name: "get_growth_opportunities",
          description: "Get detailed information about untapped growth opportunities identified in a specific report. Returns opportunities for synergy, expansion, and strategic advantage.",
          parameters: [
            {
              name: "report_id",
              type: "string",
              description: "UUID of the report",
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
              
              if (!report.untapped_growths || report.untapped_growths.length === 0) {
                return { message: "No growth opportunities identified in this report." };
              }
              
              return {
                total_opportunities: report.untapped_growths.length,
                opportunities: report.untapped_growths.map((growth: any) => ({
                  opportunity: growth.opportunity,
                  potential_impact: growth.potential_impact,
                  description: growth.description,
                  strategy: growth.strategy || "No specific strategy provided"
                }))
              };
            } catch (error) {
              return { error: "Failed to fetch growth opportunities" };
            }
          },
        },
        {
          name: "check_backend_health",
          description: "Check if the backend API is running and responsive. Useful for troubleshooting connection issues.",
          parameters: [],
          handler: async () => {
            try {
              const response = await fetch(`${BACKEND_URL}/api/v1/health`);
              if (!response.ok) {
                return { 
                  status: "unhealthy",
                  message: "Backend API returned an error"
                };
              }
              const data = await response.json();
              return {
                status: "healthy",
                message: "Backend is running and responsive",
                details: data
              };
            } catch (error) {
              return { 
                status: "down",
                message: "Cannot connect to backend API. Please ensure the backend is running."
              };
            }
          },
        },
        {
          name: "explain_compatibility_score",
          description: "Explain what the cultural compatibility score means and how it's calculated. Useful for users who want to understand the scoring methodology.",
          parameters: [
            {
              name: "score",
              type: "number",
              description: "The compatibility score to explain (0-100)",
              required: false,
            },
          ],
          handler: async (args: any) => {
            const score = args.score;
            
            const explanation = {
              methodology: "The cultural compatibility score is calculated using a weighted average of: 60% affinity overlap (brand compatibility based on audience and values) and 40% persona expansion potential (growth opportunities in new markets).",
              scoring_guide: {
                "90-100": "Exceptional fit - Highly aligned cultures with strong synergy potential",
                "75-89": "Strong fit - Compatible cultures with good alignment",
                "60-74": "Moderate fit - Some cultural alignment with manageable differences",
                "45-59": "Weak fit - Significant cultural differences requiring attention",
                "0-44": "Poor fit - Major cultural incompatibilities"
              },
              components: {
                affinity_overlap: "Measures how well the two companies' brand identities, values, and target audiences align",
                expansion_score: "Assesses potential for reaching new customer segments and markets"
              }
            };
            
            if (score !== undefined && score !== null) {
              let interpretation = "";
              if (score >= 90) interpretation = "Exceptional fit - This is an ideal cultural match";
              else if (score >= 75) interpretation = "Strong fit - These companies align well culturally";
              else if (score >= 60) interpretation = "Moderate fit - Some integration work will be needed";
              else if (score >= 45) interpretation = "Weak fit - Significant cultural challenges expected";
              else interpretation = "Poor fit - Major cultural restructuring would be required";
              
              return {
                ...explanation,
                your_score: score,
                interpretation
              };
            }
            
            return explanation;
          },
        },
        {
          name: "compare_reports",
          description: "Compare multiple reports to find patterns or identify the best acquisition targets. Useful for evaluating multiple potential deals.",
          parameters: [
            {
              name: "report_ids",
              type: "string[]",
              description: "Array of report IDs to compare (maximum 5)",
              required: true,
            },
          ],
          handler: async (args: any) => {
            const { report_ids } = args;
            
            if (!Array.isArray(report_ids) || report_ids.length === 0) {
              return { error: "Please provide an array of report IDs" };
            }
            
            if (report_ids.length > 5) {
              return { error: "Maximum 5 reports can be compared at once" };
            }
            
            try {
              const reports = await Promise.all(
                report_ids.map(async (id: string) => {
                  const response = await fetch(`${BACKEND_URL}/api/v1/reports/${id}`);
                  if (!response.ok) return null;
                  return response.json();
                })
              );
              
              const validReports = reports.filter(r => r !== null);
              
              if (validReports.length === 0) {
                return { error: "None of the specified reports were found" };
              }
              
              const comparison = validReports.map((report: any) => ({
                id: report.id,
                title: report.title,
                companies: `${report.acquirer_brand} → ${report.target_brand}`,
                compatibility_score: report.analysis?.cultural_compatibility_score || 0,
                affinity_score: report.analysis?.affinity_overlap_score || 0,
                culture_clashes: report.culture_clashes?.length || 0,
                growth_opportunities: report.untapped_growths?.length || 0,
                created: report.created_at
              })).sort((a, b) => b.compatibility_score - a.compatibility_score);
              
              return {
                total_compared: validReports.length,
                best_option: comparison[0],
                all_reports: comparison,
                recommendation: `Based on compatibility scores, ${comparison[0].title} appears to be the strongest option with a score of ${comparison[0].compatibility_score}/100.`
              };
            } catch (error) {
              return { error: "Failed to compare reports" };
            }
          },
        },
        {
          name: "search_reports_by_company",
          description: "Search for all reports involving a specific company, either as acquirer or target. Useful for tracking a company's M&A activity analysis.",
          parameters: [
            {
              name: "company_name",
              type: "string",
              description: "Name of the company to search for",
              required: true,
            },
          ],
          handler: async (args: any) => {
            const { company_name } = args;
            try {
              const response = await fetch(`${BACKEND_URL}/api/v1/reports`);
              if (!response.ok) {
                return { error: "Failed to fetch reports" };
              }
              const reports = await response.json();
              
              const matchingReports = reports.filter((r: any) =>
                r.acquirer_brand.toLowerCase().includes(company_name.toLowerCase()) ||
                r.target_brand.toLowerCase().includes(company_name.toLowerCase())
              );
              
              if (matchingReports.length === 0) {
                return {
                  message: `No reports found involving "${company_name}". Try searching with a different company name.`
                };
              }
              
              return {
                company_name,
                total_reports: matchingReports.length,
                reports: matchingReports.map((r: any) => ({
                  id: r.id,
                  title: r.title,
                  role: r.acquirer_brand.toLowerCase().includes(company_name.toLowerCase()) ? "acquirer" : "target",
                  other_company: r.acquirer_brand.toLowerCase().includes(company_name.toLowerCase()) ? r.target_brand : r.acquirer_brand,
                  score: r.analysis?.cultural_compatibility_score || "N/A",
                  created: r.created_at
                }))
              };
            } catch (error) {
              return { error: "Failed to search reports" };
            }
          },
        },
        {
          name: "get_report_statistics",
          description: "Get overall statistics about all reports in the system, including average scores, most analyzed companies, and recent activity.",
          parameters: [],
          handler: async () => {
            try {
              const response = await fetch(`${BACKEND_URL}/api/v1/reports`);
              if (!response.ok) {
                return { error: "Failed to fetch reports" };
              }
              const reports = await response.json();
              
              if (reports.length === 0) {
                return { message: "No reports in the system yet." };
              }
              
              const completedReports = reports.filter((r: any) => r.status === "COMPLETED");
              const scores = completedReports
                .filter((r: any) => r.analysis?.cultural_compatibility_score)
                .map((r: any) => r.analysis.cultural_compatibility_score);
              
              const avgScore = scores.length > 0
                ? Math.round(scores.reduce((a: number, b: number) => a + b, 0) / scores.length)
                : 0;
              
              const companies = new Map();
              reports.forEach((r: any) => {
                companies.set(r.acquirer_brand, (companies.get(r.acquirer_brand) || 0) + 1);
                companies.set(r.target_brand, (companies.get(r.target_brand) || 0) + 1);
              });
              
              const topCompanies = Array.from(companies.entries())
                .sort((a, b) => b[1] - a[1])
                .slice(0, 5)
                .map(([name, count]) => ({ company: name, reports: count }));
              
              return {
                total_reports: reports.length,
                completed_reports: completedReports.length,
                pending_reports: reports.filter((r: any) => r.status === "PENDING").length,
                average_compatibility_score: avgScore,
                highest_score: scores.length > 0 ? Math.max(...scores) : 0,
                lowest_score: scores.length > 0 ? Math.min(...scores) : 0,
                most_analyzed_companies: topCompanies,
                recent_reports: reports.slice(0, 3).map((r: any) => ({
                  title: r.title,
                  created: r.created_at
                }))
              };
            } catch (error) {
              return { error: "Failed to fetch statistics" };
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
