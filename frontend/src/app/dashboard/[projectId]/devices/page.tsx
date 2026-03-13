"use client";
import { use } from "react";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { Card } from "@/components/ui/Card";
import { Spinner } from "@/components/ui/Spinner";
import { Alert } from "@/components/ui/Alert";
import { DevicePieChart } from "@/components/charts/DevicePieChart";
import { useDevicesDashboard } from "@/hooks/useDashboard";
import { format, subDays } from "date-fns";

interface Props { params: Promise<{ projectId: string }> }

export default function DevicesPage({ params }: Props) {
  const { projectId } = use(params);
  const today = new Date();
  const periodEnd = format(today, "yyyy-MM-dd");
  const periodStart = format(subDays(today, 29), "yyyy-MM-dd");

  const { data, loading, error } = useDevicesDashboard(projectId, periodStart, periodEnd);

  return (
    <DashboardLayout projectId={projectId}>
      <div className="space-y-6">
        <h2 className="text-xl font-bold text-gray-800">デバイス分析</h2>
        <p className="text-sm text-gray-500 -mt-4">スマートフォン・パソコン・タブレット別のデータを確認できます</p>

        {loading && <div className="flex justify-center py-12"><Spinner size="lg" /></div>}
        {error && (
          <Alert variant="warning">データがありません。デバイス別CSVをアップロードしてください。</Alert>
        )}

        {data && (
          <>
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card>
                <h3 className="text-sm font-semibold text-gray-600 mb-4">デバイス別セッション割合</h3>
                <DevicePieChart devices={data.devices} />
              </Card>

              <Card>
                <h3 className="text-sm font-semibold text-gray-600 mb-4">デバイス別KPI比較</h3>
                <div className="space-y-4">
                  {data.devices.map((d) => (
                    <div key={d.device_category} className="flex items-center justify-between py-2 border-b border-gray-50 last:border-0">
                      <div>
                        <p className="font-medium text-gray-700">{d.device_label}</p>
                        <p className="text-xs text-gray-400">
                          シェア: {d.sessions_share != null ? `${(d.sessions_share * 100).toFixed(0)}%` : "-"}
                        </p>
                      </div>
                      <div className="text-right text-sm">
                        <p className="text-gray-700">{d.sessions?.toLocaleString() ?? "-"} セッション</p>
                        <p className="text-gray-500 text-xs">
                          CV率: {d.conversion_rate != null ? `${(d.conversion_rate * 100).toFixed(2)}%` : "-"}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </Card>
            </div>

            <Card padding="none">
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-gray-100">
                      {["デバイス", "セッション数", "シェア", "ユーザー数", "直帰率", "平均滞在時間", "CV数", "CV率"].map((h) => (
                        <th key={h} className="text-left px-4 py-3 text-xs font-medium text-gray-500">{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {data.devices.map((d) => (
                      <tr key={d.device_category} className="border-b border-gray-50 hover:bg-gray-50">
                        <td className="px-4 py-3 font-medium text-gray-800">{d.device_label}</td>
                        <td className="px-4 py-3 text-gray-600">{d.sessions?.toLocaleString() ?? "-"}</td>
                        <td className="px-4 py-3 text-gray-600">
                          {d.sessions_share != null ? `${(d.sessions_share * 100).toFixed(0)}%` : "-"}
                        </td>
                        <td className="px-4 py-3 text-gray-600">{d.users?.toLocaleString() ?? "-"}</td>
                        <td className="px-4 py-3 text-gray-600">
                          {d.bounce_rate != null ? `${(d.bounce_rate * 100).toFixed(1)}%` : "-"}
                        </td>
                        <td className="px-4 py-3 text-gray-600">
                          {d.avg_session_duration_sec != null
                            ? `${Math.floor(d.avg_session_duration_sec / 60)}分${Math.floor(d.avg_session_duration_sec % 60)}秒`
                            : "-"}
                        </td>
                        <td className="px-4 py-3 text-gray-600">{d.conversions?.toLocaleString() ?? "-"}</td>
                        <td className="px-4 py-3 text-gray-600">
                          {d.conversion_rate != null ? `${(d.conversion_rate * 100).toFixed(2)}%` : "-"}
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
