"use client";
import { useState, use } from "react";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { KpiCard } from "@/components/ui/KpiCard";
import { Card } from "@/components/ui/Card";
import { Alert } from "@/components/ui/Alert";
import { Spinner } from "@/components/ui/Spinner";
import { InsightBanner } from "@/components/ui/InsightBanner";
import { TrendLineChart } from "@/components/charts/TrendLineChart";
import { useSummaryDashboard, useInsights } from "@/hooks/useDashboard";
import { format, subDays } from "date-fns";

interface Props {
  params: Promise<{ projectId: string }>;
}

const KPI_CONFIG = [
  { key: "sessions" as const, label: "セッション数", format: "number" as const },
  { key: "users" as const, label: "ユーザー数", format: "number" as const },
  { key: "new_users" as const, label: "新規ユーザー数", format: "number" as const },
  { key: "bounce_rate" as const, label: "直帰率", format: "percent" as const },
  { key: "avg_session_duration_sec" as const, label: "平均滞在時間", format: "seconds" as const },
  { key: "conversions" as const, label: "コンバージョン数", format: "number" as const },
  { key: "conversion_rate" as const, label: "コンバージョン率", format: "percent" as const },
];

export default function SummaryPage({ params }: Props) {
  const { projectId } = use(params);
  const today = new Date();
  const [periodEnd] = useState(format(today, "yyyy-MM-dd"));
  const [periodStart] = useState(format(subDays(today, 29), "yyyy-MM-dd"));

  const { data, loading, error } = useSummaryDashboard(projectId, periodStart, periodEnd);
  const { data: insightsData } = useInsights(projectId);

  return (
    <DashboardLayout projectId={projectId}>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-bold text-gray-800">サマリーダッシュボード</h2>
          <div className="text-sm text-gray-500">
            {periodStart} 〜 {periodEnd}
          </div>
        </div>

        {/* インサイトバナー */}
        {insightsData && insightsData.insights.length > 0 && (
          <InsightBanner insights={insightsData.insights} projectId={projectId} />
        )}

        {loading && (
          <div className="flex justify-center py-12">
            <Spinner size="lg" />
          </div>
        )}

        {error && (
          <Alert variant="warning" title="データがありません">
            この期間のデータがまだありません。まずCSVをアップロードしてください。
          </Alert>
        )}

        {data && (
          <>
            {/* KPIカード */}
            <div className="grid grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {KPI_CONFIG.map(({ key, label, format }) => (
                <KpiCard
                  key={key}
                  label={label}
                  kpi={data.kpis[key] || { value: null, prev_value: null, change_rate: null, trend: null }}
                  format={format}
                />
              ))}
            </div>

            {/* 日次トレンドグラフ */}
            <Card>
              <h3 className="text-sm font-semibold text-gray-600 mb-4">
                日次トレンド
              </h3>
              {data.daily_trend.length > 0 ? (
                <TrendLineChart data={data.daily_trend} />
              ) : (
                <div className="text-center py-8 text-gray-400 text-sm">
                  データがありません
                </div>
              )}
            </Card>
          </>
        )}
      </div>
    </DashboardLayout>
  );
}
