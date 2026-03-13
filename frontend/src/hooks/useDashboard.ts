"use client";
import { useState, useEffect } from "react";
import api from "@/lib/api";
import type {
  SummaryDashboard, ChannelsDashboard, LandingPagesDashboard,
  DevicesDashboard, EventsDashboard, InsightsListResponse,
} from "@/types/dashboard";

function useFetch<T>(url: string | null) {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!url) return;
    let cancelled = false;
    setLoading(true);
    setError(null);
    api.get(url)
      .then((res) => { if (!cancelled) setData(res.data); })
      .catch((err) => {
        if (!cancelled) setError(err.response?.data?.detail?.message || "データの取得に失敗しました。");
      })
      .finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [url]);

  return { data, loading, error };
}

export function useSummaryDashboard(projectId: string, periodStart: string, periodEnd: string) {
  const url = projectId && periodStart && periodEnd
    ? `/projects/${projectId}/dashboard/summary?period_start=${periodStart}&period_end=${periodEnd}`
    : null;
  return useFetch<SummaryDashboard>(url);
}

export function useChannelsDashboard(projectId: string, periodStart: string, periodEnd: string) {
  const url = projectId && periodStart && periodEnd
    ? `/projects/${projectId}/dashboard/channels?period_start=${periodStart}&period_end=${periodEnd}`
    : null;
  return useFetch<ChannelsDashboard>(url);
}

export function useLandingPagesDashboard(projectId: string, periodStart: string, periodEnd: string) {
  const url = projectId && periodStart && periodEnd
    ? `/projects/${projectId}/dashboard/landing-pages?period_start=${periodStart}&period_end=${periodEnd}`
    : null;
  return useFetch<LandingPagesDashboard>(url);
}

export function useDevicesDashboard(projectId: string, periodStart: string, periodEnd: string) {
  const url = projectId && periodStart && periodEnd
    ? `/projects/${projectId}/dashboard/devices?period_start=${periodStart}&period_end=${periodEnd}`
    : null;
  return useFetch<DevicesDashboard>(url);
}

export function useEventsDashboard(projectId: string, periodStart: string, periodEnd: string) {
  const url = projectId && periodStart && periodEnd
    ? `/projects/${projectId}/dashboard/events?period_start=${periodStart}&period_end=${periodEnd}`
    : null;
  return useFetch<EventsDashboard>(url);
}

export function useInsights(projectId: string) {
  const url = projectId ? `/projects/${projectId}/insights` : null;
  return useFetch<InsightsListResponse>(url);
}
