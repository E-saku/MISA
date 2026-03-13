"use client";
import { useState, use } from "react";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { Card } from "@/components/ui/Card";
import { Spinner } from "@/components/ui/Spinner";
import { Alert } from "@/components/ui/Alert";
import { ChannelBarChart } from "@/components/charts/ChannelBarChart";
import { useChannelsDashboard } from "@/hooks/useDashboard";
import { format, subDays } from "date-fns";
import { clsx } from "clsx";

interface Props { params: Promise<{ projectId: string }> }

export default function ChannelsPage({ params }: Props) {
  const { projectId } = use(params);
  const today = new Date();
  const periodEnd = format(today, "yyyy-MM-dd");
  const periodStart = format(subDays(today, 29), "yyyy-MM-dd");

  const { data, loading, error } = useChannelsDashboard(projectId, periodStart, periodEnd);

  return (
    <DashboardLayout projectId={projectId}>
      <div className="space-y-6">
        <h2 className="text-xl font-bold text-gray-800">チャネル分析</h2>
        <p className="text-sm text-gray-500 -mt-4">どの経路からユーザーが来ているか確認できます</p>

        {loading && <div className="flex justify-center py-12"><Spinner size="lg" /></div>}
        {error && (
          <Alert variant="warning">データがありません。チャネル別CSVをアップロードしてください。</Alert>
        )}

        {data && (
          <>
            <Card>
              <h3 className="text-sm font-semibold text-gray-600 mb-4">チャネル別セッション数</h3>
              <ChannelBarChart channels={data.channels} />
            </Card>

            <Card padding="none">
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-gray-100">
                      {["チャネル", "セッション数", "ユーザー数", "直帰率", "平均滞在時間", "CV数", "CV率"].map((h) => (
                        <th key={h} className="text-left px-4 py-3 text-xs font-medium text-gray-500">{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {data.channels.map((ch) => (
                      <tr key={ch.channel_group} className="border-b border-gray-50 hover:bg-gray-50">
                        <td className="px-4 py-3 font-medium text-gray-800">{ch.channel_group}</td>
                        <td className="px-4 py-3 text-gray-600">{ch.sessions?.toLocaleString() ?? "-"}</td>
                        <td className="px-4 py-3 text-gray-600">{ch.users?.toLocaleString() ?? "-"}</td>
                        <td className={clsx("px-4 py-3", ch.bounce_rate && ch.bounce_rate > 0.6 ? "text-red-600 font-medium" : "text-gray-600")}>
                          {ch.bounce_rate != null ? `${(ch.bounce_rate * 100).toFixed(1)}%` : "-"}
                        </td>
                        <td className="px-4 py-3 text-gray-600">
                          {ch.avg_session_duration_sec != null
                            ? `${Math.floor(ch.avg_session_duration_sec / 60)}分${Math.floor(ch.avg_session_duration_sec % 60)}秒`
                            : "-"}
                        </td>
                        <td className="px-4 py-3 text-gray-600">{ch.conversions?.toLocaleString() ?? "-"}</td>
                        <td className={clsx("px-4 py-3", ch.conversion_rate && ch.conversion_rate > 0.03 ? "text-green-600 font-medium" : "text-gray-600")}>
                          {ch.conversion_rate != null ? `${(ch.conversion_rate * 100).toFixed(2)}%` : "-"}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          </>
        )}
      </div>
    </DashboardLayout>
  );
}
