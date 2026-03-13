export interface UploadSummary {
  id: string;
  csv_type: string;
  filename: string;
  status: "pending" | "processing" | "success" | "error";
  period_start: string | null;
  period_end: string | null;
  row_count: number | null;
  created_at: string;
}

export interface ProjectListItem {
  id: string;
  name: string;
  description: string | null;
  upload_count: number;
  last_uploaded_at: string | null;
  created_at: string;
}

export interface ProjectDetail {
  id: string;
  name: string;
  description: string | null;
  ga4_property_id: string | null;
  uploads: UploadSummary[];
  created_at: string;
}

export interface CreateProjectRequest {
  name: string;
  description?: string;
  ga4_property_id?: string;
}
