"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import { FolderOpen, Plus, Upload, FileText, Trash2, DollarSign, AlertTriangle } from "lucide-react";
import { toast } from "sonner";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface Dataroom {
  id: string;
  name: string;
  description: string | null;
  report_id: string | null;
  document_count: number;
  created_at: string;
  updated_at: string;
}

interface Document {
  id: string;
  filename: string;
  document_type: string;
  processing_status: string;
  created_at: string;
}

interface FinancialMetrics {
  document_id: string;
  filename: string;
  revenue: number | null;
  ebitda: number | null;
  total_debt: number | null;
  debt_to_equity_ratio: number | null;
  current_ratio: number | null;
  roe: number | null;
}

interface RiskFlag {
  id: number;
  document_id: string;
  filename: string;
  risk_type: string;
  severity: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  description: string;
  cited_source: string | null;
  created_at: string;
}

export default function DataroomsPage() {
  const [datarooms, setDatarooms] = useState<Dataroom[]>([]);
  const [selectedDataroom, setSelectedDataroom] = useState<string | null>(null);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [metrics, setMetrics] = useState<FinancialMetrics[]>([]);
  const [riskFlags, setRiskFlags] = useState<RiskFlag[]>([]);
  const [loading, setLoading] = useState(true);
  const [createOpen, setCreateOpen] = useState(false);
  const [uploadOpen, setUploadOpen] = useState(false);
  const [metricsOpen, setMetricsOpen] = useState(false);
  const [riskFlagsOpen, setRiskFlagsOpen] = useState(false);

  const [newDataroom, setNewDataroom] = useState({
    name: "",
    description: ""
  });

  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [documentType, setDocumentType] = useState("Financial Statement");

  useEffect(() => {
    fetchDatarooms();
  }, []);

  useEffect(() => {
    if (selectedDataroom) {
      fetchDocuments(selectedDataroom);
    }
  }, [selectedDataroom]);

  const fetchDatarooms = async () => {
    try {
      const response = await fetch(`${API_URL}/api/v1/datarooms/`);
      if (response.ok) {
        const data = await response.json();
        setDatarooms(data);
      }
    } catch (error) {
      console.error("Failed to fetch datarooms:", error);
      toast.error("Failed to load datarooms");
    } finally {
      setLoading(false);
    }
  };

  const fetchDocuments = async (dataroomId: string) => {
    try {
      const response = await fetch(`${API_URL}/api/v1/datarooms/${dataroomId}/documents`);
      if (response.ok) {
        const data = await response.json();
        setDocuments(data);
      }
    } catch (error) {
      console.error("Failed to fetch documents:", error);
    }
  };

  const fetchMetrics = async (dataroomId: string) => {
    try {
      const response = await fetch(`${API_URL}/api/v1/datarooms/${dataroomId}/metrics`);
      if (response.ok) {
        const data = await response.json();
        setMetrics(data.metrics);
        setMetricsOpen(true);
      }
    } catch (error) {
      console.error("Failed to fetch metrics:", error);
      toast.error("Failed to load financial metrics");
    }
  };

  const fetchRiskFlags = async (dataroomId: string) => {
    try {
      const response = await fetch(`${API_URL}/api/v1/datarooms/${dataroomId}/risk-flags`);
      if (response.ok) {
        const data = await response.json();
        setRiskFlags(data.risk_flags);
        setRiskFlagsOpen(true);
      }
    } catch (error) {
      console.error("Failed to fetch risk flags:", error);
      toast.error("Failed to load risk flags");
    }
  };

  const createDataroom = async () => {
    try {
      const response = await fetch(`${API_URL}/api/v1/datarooms/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(newDataroom)
      });

      if (response.ok) {
        toast.success("Dataroom created successfully");
        setCreateOpen(false);
        setNewDataroom({ name: "", description: "" });
        fetchDatarooms();
      }
    } catch (error) {
      console.error("Failed to create dataroom:", error);
      toast.error("Failed to create dataroom");
    }
  };

  const uploadDocument = async () => {
    if (!uploadFile || !selectedDataroom) return;

    const formData = new FormData();
    formData.append("file", uploadFile);
    formData.append("document_type", documentType);

    try {
      const response = await fetch(
        `${API_URL}/api/v1/datarooms/${selectedDataroom}/upload?document_type=${encodeURIComponent(documentType)}`,
        {
          method: "POST",
          body: formData
        }
      );

      if (response.ok) {
        toast.success("Document uploaded successfully");
        setUploadOpen(false);
        setUploadFile(null);
        fetchDocuments(selectedDataroom);
        fetchDatarooms();
      }
    } catch (error) {
      console.error("Failed to upload document:", error);
      toast.error("Failed to upload document");
    }
  };

  const deleteDataroom = async (dataroomId: string) => {
    try {
      const response = await fetch(`${API_URL}/api/v1/datarooms/${dataroomId}`, {
        method: "DELETE"
      });

      if (response.ok) {
        toast.success("Dataroom deleted successfully");
        if (selectedDataroom === dataroomId) {
          setSelectedDataroom(null);
          setDocuments([]);
        }
        fetchDatarooms();
      }
    } catch (error) {
      console.error("Failed to delete dataroom:", error);
      toast.error("Failed to delete dataroom");
    }
  };

  if (loading) {
    return <div className="flex items-center justify-center h-96">Loading...</div>;
  }

  return (
    <div className="container mx-auto p-6 space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Financial Data Rooms</h1>
          <p className="text-muted-foreground">
            Manage your financial documents and extract key metrics for M&A analysis
          </p>
        </div>
        <Dialog open={createOpen} onOpenChange={setCreateOpen}>
          <DialogTrigger asChild>
            <Button>
              <Plus className="mr-2 h-4 w-4" />
              New Data Room
            </Button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Create New Data Room</DialogTitle>
              <DialogDescription>
                Create a new data room to organize financial documents
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4">
              <div>
                <Label htmlFor="name">Name</Label>
                <Input
                  id="name"
                  value={newDataroom.name}
                  onChange={(e) => setNewDataroom({ ...newDataroom, name: e.target.value })}
                  placeholder="Q4 2024 Financial Documents"
                />
              </div>
              <div>
                <Label htmlFor="description">Description</Label>
                <Textarea
                  id="description"
                  value={newDataroom.description}
                  onChange={(e) => setNewDataroom({ ...newDataroom, description: e.target.value })}
                  placeholder="Financial documents for the Q4 2024 period..."
                />
              </div>
            </div>
            <DialogFooter>
              <Button variant="outline" onClick={() => setCreateOpen(false)}>Cancel</Button>
              <Button onClick={createDataroom}>Create</Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card className="md:col-span-1">
          <CardHeader>
            <CardTitle>Data Rooms</CardTitle>
            <CardDescription>Select a data room to manage</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2">
            {datarooms.length === 0 ? (
              <p className="text-sm text-muted-foreground">No data rooms yet</p>
            ) : (
              datarooms.map((dr) => (
                <div
                  key={dr.id}
                  className={`p-3 rounded-lg border cursor-pointer transition-colors ${
                    selectedDataroom === dr.id ? "bg-accent" : "hover:bg-accent/50"
                  }`}
                  onClick={() => setSelectedDataroom(dr.id)}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <FolderOpen className="h-4 w-4" />
                        <h4 className="font-medium text-sm">{dr.name}</h4>
                      </div>
                      {dr.description && (
                        <p className="text-xs text-muted-foreground mt-1">{dr.description}</p>
                      )}
                      <div className="flex items-center gap-2 mt-2">
                        <Badge variant="secondary" className="text-xs">
                          {dr.document_count} {dr.document_count === 1 ? "document" : "documents"}
                        </Badge>
                      </div>
                    </div>
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={(e) => {
                        e.stopPropagation();
                        deleteDataroom(dr.id);
                      }}
                    >
                      <Trash2 className="h-4 w-4 text-destructive" />
                    </Button>
                  </div>
                </div>
              ))
            )}
          </CardContent>
        </Card>

        <Card className="md:col-span-2">
          <CardHeader>
            <div className="flex items-center justify-between">
              <div>
                <CardTitle>Documents</CardTitle>
                <CardDescription>
                  {selectedDataroom ? "Manage documents in this data room" : "Select a data room to view documents"}
                </CardDescription>
              </div>
              {selectedDataroom && (
                <div className="flex gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => fetchMetrics(selectedDataroom)}
                  >
                    <DollarSign className="mr-2 h-4 w-4" />
                    Metrics
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => fetchRiskFlags(selectedDataroom)}
                  >
                    <AlertTriangle className="mr-2 h-4 w-4" />
                    Risk Flags
                  </Button>
                  <Dialog open={uploadOpen} onOpenChange={setUploadOpen}>
                    <DialogTrigger asChild>
                      <Button size="sm">
                        <Upload className="mr-2 h-4 w-4" />
                        Upload
                      </Button>
                    </DialogTrigger>
                    <DialogContent>
                      <DialogHeader>
                        <DialogTitle>Upload Document</DialogTitle>
                        <DialogDescription>
                          Upload a PDF financial document for analysis
                        </DialogDescription>
                      </DialogHeader>
                      <div className="space-y-4">
                        <div>
                          <Label htmlFor="file">File (PDF only)</Label>
                          <Input
                            id="file"
                            type="file"
                            accept=".pdf"
                            onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
                          />
                        </div>
                        <div>
                          <Label htmlFor="docType">Document Type</Label>
                          <Input
                            id="docType"
                            value={documentType}
                            onChange={(e) => setDocumentType(e.target.value)}
                            placeholder="Financial Statement, Balance Sheet, etc."
                          />
                        </div>
                      </div>
                      <DialogFooter>
                        <Button variant="outline" onClick={() => setUploadOpen(false)}>Cancel</Button>
                        <Button onClick={uploadDocument} disabled={!uploadFile}>Upload</Button>
                      </DialogFooter>
                    </DialogContent>
                  </Dialog>
                </div>
              )}
            </div>
          </CardHeader>
          <CardContent>
            {!selectedDataroom ? (
              <div className="text-center py-12 text-muted-foreground">
                <FolderOpen className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <p>Select a data room from the left to view its documents</p>
              </div>
            ) : documents.length === 0 ? (
              <div className="text-center py-12 text-muted-foreground">
                <FileText className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <p>No documents in this data room yet</p>
                <p className="text-sm">Upload your first document to get started</p>
              </div>
            ) : (
              <div className="space-y-2">
                {documents.map((doc) => (
                  <div
                    key={doc.id}
                    className="flex items-center justify-between p-3 rounded-lg border"
                  >
                    <div className="flex items-center gap-3">
                      <FileText className="h-4 w-4" />
                      <div>
                        <p className="font-medium text-sm">{doc.filename}</p>
                        <div className="flex gap-2 mt-1">
                          <Badge variant="outline" className="text-xs">{doc.document_type}</Badge>
                          <Badge
                            variant={doc.processing_status === "completed" ? "default" : "secondary"}
                            className="text-xs"
                          >
                            {doc.processing_status}
                          </Badge>
                        </div>
                      </div>
                    </div>
                    <p className="text-xs text-muted-foreground">
                      {new Date(doc.created_at).toLocaleDateString()}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      <Dialog open={metricsOpen} onOpenChange={setMetricsOpen}>
        <DialogContent className="max-w-4xl">
          <DialogHeader>
            <DialogTitle>Financial Metrics</DialogTitle>
            <DialogDescription>
              Extracted financial metrics from uploaded documents
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-4 max-h-96 overflow-y-auto">
            {metrics.length === 0 ? (
              <p className="text-sm text-muted-foreground text-center py-8">
                No financial metrics available yet
              </p>
            ) : (
              metrics.map((metric) => (
                <Card key={metric.document_id}>
                  <CardHeader>
                    <CardTitle className="text-base">{metric.filename}</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                      <div>
                        <p className="text-xs text-muted-foreground">Revenue</p>
                        <p className="font-medium">{metric.revenue ? `$${metric.revenue.toLocaleString()}` : "N/A"}</p>
                      </div>
                      <div>
                        <p className="text-xs text-muted-foreground">EBITDA</p>
                        <p className="font-medium">{metric.ebitda ? `$${metric.ebitda.toLocaleString()}` : "N/A"}</p>
                      </div>
                      <div>
                        <p className="text-xs text-muted-foreground">Total Debt</p>
                        <p className="font-medium">{metric.total_debt ? `$${metric.total_debt.toLocaleString()}` : "N/A"}</p>
                      </div>
                      <div>
                        <p className="text-xs text-muted-foreground">Debt to Equity Ratio</p>
                        <p className="font-medium">{metric.debt_to_equity_ratio?.toFixed(2) || "N/A"}</p>
                      </div>
                      <div>
                        <p className="text-xs text-muted-foreground">Current Ratio</p>
                        <p className="font-medium">{metric.current_ratio?.toFixed(2) || "N/A"}</p>
                      </div>
                      <div>
                        <p className="text-xs text-muted-foreground">ROE</p>
                        <p className="font-medium">{metric.roe ? `${metric.roe.toFixed(2)}%` : "N/A"}</p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))
            )}
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={riskFlagsOpen} onOpenChange={setRiskFlagsOpen}>
        <DialogContent className="max-w-4xl">
          <DialogHeader>
            <DialogTitle>Financial Risk Flags</DialogTitle>
            <DialogDescription>
              Identified financial risks from document analysis
            </DialogDescription>
          </DialogHeader>
          <div className="space-y-3 max-h-96 overflow-y-auto">
            {riskFlags.length === 0 ? (
              <p className="text-sm text-muted-foreground text-center py-8">
                No risk flags identified yet
              </p>
            ) : (
              riskFlags.map((flag) => (
                <Card key={flag.id} className="border-l-4" style={{
                  borderLeftColor:
                    flag.severity === "CRITICAL" ? "#ef4444" :
                    flag.severity === "HIGH" ? "#f97316" :
                    flag.severity === "MEDIUM" ? "#eab308" : "#22c55e"
                }}>
                  <CardHeader className="pb-3">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <AlertTriangle className="h-4 w-4" style={{
                            color:
                              flag.severity === "CRITICAL" ? "#ef4444" :
                              flag.severity === "HIGH" ? "#f97316" :
                              flag.severity === "MEDIUM" ? "#eab308" : "#22c55e"
                          }} />
                          <CardTitle className="text-sm">{flag.risk_type}</CardTitle>
                        </div>
                        <p className="text-xs text-muted-foreground">{flag.filename}</p>
                      </div>
                      <Badge
                        variant={
                          flag.severity === "CRITICAL" || flag.severity === "HIGH" ? "destructive" :
                          flag.severity === "MEDIUM" ? "default" : "secondary"
                        }
                        className="ml-2"
                      >
                        {flag.severity}
                      </Badge>
                    </div>
                  </CardHeader>
                  <CardContent className="pt-0">
                    <p className="text-sm">{flag.description}</p>
                    {flag.cited_source && (
                      <p className="text-xs text-muted-foreground mt-2">
                        Source: {flag.cited_source}
                      </p>
                    )}
                  </CardContent>
                </Card>
              ))
            )}
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
