"use client";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import type { ChannelRow } from "@/types/dashboard";

interface ChannelBarChartProps {
  channels: ChannelRow[];
}

export function ChannelBarChart({ channels }: ChannelBarChartProps) {
  const data = channels
    .filter((c) => c.sessions !== null)
    .map((c) => ({
      name: c.channel_group.length > 12 ? c.channel_group.slice(0, 12) + "…" : c.channel_group,
      fullName: c.channel_group,
      sessions: c.sessions,
    }));

  return (
    <ResponsiveContainer width="100%" height={280}>
      <BarChart data={data} layout="vertical" margin={{ top: 5, right: 20, bottom: 5, left: 100 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" horizontal={false} />
        <XAxis
          type="number"
          tick={{ fontSize: 11, fill: "#9CA3AF" }}
          axisLine={false}
          tickLine={false}
          tickFormatter={(v) => v.toLocaleString()}
        />
        <YAxis
          type="category"
          dataKey="name"
          tick={{ fontSize: 11, fill: "#6B7280" }}
          axisLine={false}
          tickLine={false}
          width={100}
        />
        <Tooltip
          formatter={(value: number) => [value.toLocaleString(), "セッション数"]}
          labelFormatter={(label, payload) => payload?.[0]?.payload?.fullName || label}
          contentStyle={{ borderRadius: "8px", border: "1px solid #E5E7EB", fontSize: 12 }}
        />
        <Bar dataKey="sessions" fill="#4F46E5" radius={[0, 4, 4, 0]} />
      </BarChart>
    </ResponsiveContainer>
  );
}
