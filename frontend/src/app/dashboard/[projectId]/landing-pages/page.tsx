"use client";
import { useState, use } from "react";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { Card } from "@/components/ui/Card";
import { Spinner } from "@/components/ui/Spinner";
import { Alert } from "@/components/ui/Alert";
import { useLandingPagesDashboard } from "@/hooks/useDashboard";
import { format, subDays } from "date-fns";
import { clsx } from "clsx";

interface Props { params: Promise<{ projectId: string }> }

export default function LandingPagesPage({ params }: Props) {
  const { projectId } = use(params);
  const today = new Date();
  const periodEnd = format(today, "yyyy-MM-dd");
  const periodStart = format(subDays(today, 29), "yyyy-MM-dd");

  const { data, loading, error } = useLandingPagesDashboard(projectId, periodStart, periodEnd);

  return (
    <DashboardLayout projectId={projectId}>
      <div className="space-y-6">
        <h2 className="text-xl font-bold text-gray-800">ランディングページ分析</h2>
        <p className="text-sm text-gray-500 -mt-4">最初に訪れたページ別のデータを確認できます</p>

        {loading && <div className="flex justify-center py-12"><Spinner size="lg" /></div>}
        {error && (
          <Alert variant="warning">データがありません。ランディングページ別CSVをアップロードしてください。</Alert>
        )}

        {data && (
          <Card padding="none">
            <div className="px-4 py-3 border-b border-gray-100 flex items-center justify-between">
              <span className="text-sm font-semibold text-gray-700">
                全{data.total}ページ（上位{data.landing_pages.length}件表示）
              </span>
              <div className="flex items-center gap-2 text-xs text-gray-400">
                <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded bg-red-200 inline-block" />直帰率60%以上</span>
                <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded bg-green-200 inline-block" />CV率3%以上</span>
              </div>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-100">
                    {["ページURL", "セッション数", "ユーザー数", "直帰率", "平均滞在時間", "CV数", "CV率"].map((h) => (
                      <th key={h} className="text-left px-4 py-3 text-xs font-medium text-gray-500">{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.landing_pages.map((lp) => {
                    const highBounce = lp.bounce_rate != null && lp.bounce_rate > 0.6;
                    const highCvr = lp.conversion_rate != null && lp.conversion_rate > 0.03;
                    return (
                      <tr key={lp.landing_page} className={clsx(
                        "border-b border-gray-50 hover:bg-gray-50",
                        highBounce ? "bg-red-50/40" : highCvr ? "bg-green-50/40" : ""
                      )}>
                        <td className="px-4 py-3 font-mono text-xs text-gray-700 max-w-xs truncate" title={lp.landing_page}>
                          {lp.landing_page}
                        </td>
                        <td className="px-4 py-3 text-gray-600">{lp.sessions?.toLocaleString() ?? "-"}</td>
                        <td className="px-4 py-3 text-gray-600">{lp.users?.toLocaleString() ?? "-"}</td>
                        <td className={clsx("px-4 py-3 font-medium", highBounce ? "text-red-600" : "text-gray-600")}>
                          {lp.bounce_rate != null ? `${(lp.bounce_rate * 100).toFixed(1)}%` : "-"}
                        </td>
                        <td className="px-4 py-3 text-gray-600">
                          {lp.avg_session_duration_sec != null
                            ? `${Math.floor(lp.avg_session_duration_sec / 60)}分${Math.floor(lp.avg_session_duration_sec % 60)}秒`
                            : "-"}
                        </td>
                        <td className="px-4 py-3 text-gray-600">{lp.conversions?.toLocaleString() ?? "-"}</td>
                        <td className={clsx("px-4 py-3 font-medium", highCvr ? "text-green-600" : "text-gray-600")}>
                          {lp.conversion_rate != null ? `${(lp.conversion_rate * 100).toFixed(2)}%` : "-"}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </Card>
        )}
      </div>
    </DashboardLayout>
  );
}
