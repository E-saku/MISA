export type CsvType = "summary" | "channels" | "landing_pages" | "devices" | "events";

export interface UploadErrorDetail {
  row: number | null;
  column: string | null;
  error_code: string;
  message: string;
  raw_value: string | null;
}

export interface UploadResponse {
  upload_id: string;
  status: string;
  message: string;
}

export interface UploadStatusResponse {
  id: string;
  status: string;
  csv_type: string;
  filename: string;
  period_start: string | null;
  period_end: string | null;
  row_count: number | null;
  errors: UploadErrorDetail[];
}
