"use client";
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, Legend,
} from "recharts";
import type { DailyPoint } from "@/types/dashboard";
import { format, parseISO } from "date-fns";
import { ja } from "date-fns/locale";

interface TrendLineChartProps {
  data: DailyPoint[];
  metrics?: Array<{ key: keyof DailyPoint; label: string; color: string }>;
}

const DEFAULT_METRICS = [
  { key: "sessions" as const, label: "セッション数", color: "#4F46E5" },
  { key: "users" as const, label: "ユーザー数", color: "#10B981" },
];

export function TrendLineChart({ data, metrics = DEFAULT_METRICS }: TrendLineChartProps) {
  const formatted = data.map((d) => ({
    ...d,
    dateLabel: format(parseISO(d.date), "M/d", { locale: ja }),
  }));

  return (
    <ResponsiveContainer width="100%" height={280}>
      <LineChart data={formatted} margin={{ top: 5, right: 20, bottom: 5, left: 0 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
        <XAxis
          dataKey="dateLabel"
          tick={{ fontSize: 11, fill: "#9CA3AF" }}
          axisLine={false}
          tickLine={false}
        />
        <YAxis
          tick={{ fontSize: 11, fill: "#9CA3AF" }}
          axisLine={false}
          tickLine={false}
          width={50}
          tickFormatter={(v) => v.toLocaleString()}
        />
        <Tooltip
          formatter={(value: number, name: string) => [value.toLocaleString(), name]}
          labelStyle={{ color: "#374151" }}
          contentStyle={{ borderRadius: "8px", border: "1px solid #E5E7EB", fontSize: 12 }}
        />
        <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: 12 }} />
        {metrics.map((m) => (
          <Line
            key={m.key}
            type="monotone"
            dataKey={m.key}
            name={m.label}
            stroke={m.color}
            strokeWidth={2}
            dot={false}
            activeDot={{ r: 4 }}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}
