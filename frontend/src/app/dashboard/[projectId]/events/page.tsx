"use client";
import { use } from "react";
import { DashboardLayout } from "@/components/layout/DashboardLayout";
import { Card } from "@/components/ui/Card";
import { Spinner } from "@/components/ui/Spinner";
import { Alert } from "@/components/ui/Alert";
import { Badge } from "@/components/ui/Badge";
import { useEventsDashboard } from "@/hooks/useDashboard";
import { format, subDays } from "date-fns";

interface Props { params: Promise<{ projectId: string }> }

const IMPORTANT_EVENTS = new Set(["purchase", "sign_up", "generate_lead", "begin_checkout", "add_to_cart"]);

export default function EventsPage({ params }: Props) {
  const { projectId } = use(params);
  const today = new Date();
  const periodEnd = format(today, "yyyy-MM-dd");
  const periodStart = format(subDays(today, 29), "yyyy-MM-dd");

  const { data, loading, error } = useEventsDashboard(projectId, periodStart, periodEnd);

  return (
    <DashboardLayout projectId={projectId}>
      <div className="space-y-6">
        <h2 className="text-xl font-bold text-gray-800">イベント分析</h2>
        <p className="text-sm text-gray-500 -mt-4">クリック・購入などユーザーの行動別データを確認できます</p>

        {loading && <div className="flex justify-center py-12"><Spinner size="lg" /></div>}
        {error && (
          <Alert variant="warning">データがありません。イベント別CSVをアップロードしてください。</Alert>
        )}

        {data && (
          <Card padding="none">
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-gray-100">
                    {["イベント名", "日本語ラベル", "イベント数", "ユーザー数", "ユーザーあたり"].map((h) => (
                      <th key={h} className="text-left px-4 py-3 text-xs font-medium text-gray-500">{h}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.events.map((ev) => (
                    <tr key={ev.event_name} className="border-b border-gray-50 hover:bg-gray-50">
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-2">
                          <span className="font-mono text-xs text-gray-700">{ev.event_name}</span>
                          {IMPORTANT_EVENTS.has(ev.event_name) && (
                            <Badge variant="success">重要</Badge>
                          )}
                        </div>
                      </td>
                      <td className="px-4 py-3 text-gray-600">
                        {ev.event_label || <span className="text-gray-300">-</span>}
                      </td>
                      <td className="px-4 py-3 font-medium text-gray-800">
                        {ev.event_count?.toLocaleString() ?? "-"}
                      </td>
                      <td className="px-4 py-3 text-gray-600">{ev.users?.toLocaleString() ?? "-"}</td>
                      <td className="px-4 py-3 text-gray-600">
                        {ev.events_per_user?.toFixed(2) ?? "-"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )}
      </div>
    </DashboardLayout>
  );
}
