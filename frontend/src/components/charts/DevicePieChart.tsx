"use client";
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from "recharts";
import type { DeviceRow } from "@/types/dashboard";

const COLORS = ["#4F46E5", "#10B981", "#F59E0B", "#EF4444"];

interface DevicePieChartProps {
  devices: DeviceRow[];
}

export function DevicePieChart({ devices }: DevicePieChartProps) {
  const data = devices
    .filter((d) => d.sessions !== null)
    .map((d) => ({
      name: d.device_label,
      value: d.sessions,
    }));

  return (
    <ResponsiveContainer width="100%" height={240}>
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          innerRadius={60}
          outerRadius={90}
          paddingAngle={3}
          dataKey="value"
        >
          {data.map((_, idx) => (
            <Cell key={idx} fill={COLORS[idx % COLORS.length]} />
          ))}
        </Pie>
        <Tooltip
          formatter={(value: number) => [value.toLocaleString() + "回", "セッション数"]}
          contentStyle={{ borderRadius: "8px", border: "1px solid #E5E7EB", fontSize: 12 }}
        />
        <Legend iconType="circle" iconSize={8} wrapperStyle={{ fontSize: 12 }} />
      </PieChart>
    </ResponsiveContainer>
  );
}
