export interface Period {
  start: string;
  end: string;
}

export interface KpiValue {
  value: number | null;
  prev_value: number | null;
  change_rate: number | null;
  trend: "up" | "down_good" | "down_bad" | "up_bad" | null;
}

export interface DailyPoint {
  date: string;
  sessions: number | null;
  users: number | null;
  conversions: number | null;
}

export interface SummaryDashboard {
  period: Period;
  kpis: {
    sessions: KpiValue;
    users: KpiValue;
    new_users: KpiValue;
    pageviews: KpiValue;
    bounce_rate: KpiValue;
    avg_session_duration_sec: KpiValue;
    conversions: KpiValue;
    conversion_rate: KpiValue;
  };
  daily_trend: DailyPoint[];
}

export interface ChannelRow {
  channel_group: string;
  sessions: number | null;
  users: number | null;
  bounce_rate: number | null;
  avg_session_duration_sec: number | null;
  conversions: number | null;
  conversion_rate: number | null;
  revenue: number | null;
  sessions_share: number | null;
}

export interface ChannelsDashboard {
  period: Period;
  channels: ChannelRow[];
}

export interface LandingPageRow {
  landing_page: string;
  sessions: number | null;
  users: number | null;
  bounce_rate: number | null;
  avg_session_duration_sec: number | null;
  conversions: number | null;
  conversion_rate: number | null;
  revenue: number | null;
}

export interface LandingPagesDashboard {
  period: Period;
  landing_pages: LandingPageRow[];
  total: number;
}

export interface DeviceRow {
  device_category: string;
  device_label: string;
  sessions: number | null;
  users: number | null;
  bounce_rate: number | null;
  avg_session_duration_sec: number | null;
  conversions: number | null;
  conversion_rate: number | null;
  revenue: number | null;
  sessions_share: number | null;
}

export interface DevicesDashboard {
  period: Period;
  devices: DeviceRow[];
}

export interface EventRow {
  event_name: string;
  event_label: string | null;
  event_count: number | null;
  users: number | null;
  events_per_user: number | null;
}

export interface EventsDashboard {
  period: Period;
  events: EventRow[];
}

export interface Insight {
  id: string;
  insight_type: string;
  severity: "info" | "warning" | "critical";
  title: string;
  body: string;
  metric_key: string | null;
  metric_value: number | null;
  period_start: string | null;
  period_end: string | null;
  created_at: string;
}

export interface InsightsListResponse {
  insights: Insight[];
  total: number;
}

export interface MetricDictionaryItem {
  key: string;
  label_ja: string;
  label_en: string;
  description_ja: string;
  unit: string | null;
  category: string | null;
}
