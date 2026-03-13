"use client";
import { clsx } from "clsx";
import type { KpiValue } from "@/types/dashboard";

interface KpiCardProps {
  label: string;
  kpi: KpiValue;
  format?: "number" | "percent" | "seconds" | "yen";
  invertTrend?: boolean;
  onHelp?: () => void;
}

function formatValue(value: number | null, format: string): string {
  if (value === null || value === undefined) return "-";
  switch (format) {
    case "percent": return `${(value * 100).toFixed(1)}%`;
    case "seconds": {
      const m = Math.floor(value / 60);
      const s = Math.floor(value % 60);
      return m > 0 ? `${m}分${s}秒` : `${s}秒`;
    }
    case "yen": return `¥${value.toLocaleString()}`;
    default: return value.toLocaleString();
  }
}

export function KpiCard({ label, kpi, format = "number", onHelp }: KpiCardProps) {
  const { value, change_rate, trend } = kpi;

  const isPositive = trend === "up" || trend === "down_good";
  const isNegative = trend === "down_bad" || trend === "up_bad";

  return (
    <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5 flex flex-col gap-2">
      <div className="flex items-center justify-between">
        <span className="text-sm font-medium text-gray-500">{label}</span>
        {onHelp && (
          <button
            onClick={onHelp}
            className="text-gray-400 hover:text-gray-600 text-xs border border-gray-200 rounded-full w-5 h-5 flex items-center justify-center"
            title="この指標について"
          >
            ?
          </button>
        )}
      </div>
      <div className="text-2xl font-bold text-gray-900">
        {formatValue(value, format)}
      </div>
      {change_rate !== null && change_rate !== undefined && (
        <div className={clsx("flex items-center gap-1 text-sm font-medium", {
          "text-green-600": isPositive,
          "text-red-600": isNegative,
          "text-gray-500": !isPositive && !isNegative,
        })}>
          <span>
            {change_rate > 0 ? "▲" : change_rate < 0 ? "▼" : "±"}
            {Math.abs(change_rate * 100).toFixed(1)}%
          </span>
          <span className="text-gray-400 font-normal">前期比</span>
        </div>
      )}
    </div>
  );
}
