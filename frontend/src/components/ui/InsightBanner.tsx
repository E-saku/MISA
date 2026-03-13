"use client";
import { useState } from "react";
import { clsx } from "clsx";
import type { Insight } from "@/types/dashboard";
import api from "@/lib/api";

interface InsightBannerProps {
  insights: Insight[];
  projectId: string;
}

const severityStyles = {
  info: "bg-blue-50 border-blue-200 text-blue-800",
  warning: "bg-yellow-50 border-yellow-200 text-yellow-800",
  critical: "bg-red-50 border-red-200 text-red-800",
};

const severityIcons = {
  info: "💡",
  warning: "⚠️",
  critical: "🚨",
};

export function InsightBanner({ insights, projectId }: InsightBannerProps) {
  const [dismissed, setDismissed] = useState<Set<string>>(new Set());
  const [expanded, setExpanded] = useState<string | null>(null);

  const visible = insights.filter((i) => !dismissed.has(i.id));

  if (visible.length === 0) return null;

  const handleDismiss = async (id: string) => {
    try {
      await api.patch(`/projects/${projectId}/insights/${id}/dismiss`);
      setDismissed((prev) => new Set([...prev, id]));
    } catch {}
  };

  return (
    <div className="space-y-2">
      <h3 className="text-sm font-semibold text-gray-600">
        自動分析レポート（{visible.length}件）
      </h3>
      {visible.map((insight) => (
        <div
          key={insight.id}
          className={clsx("rounded-lg border p-4", severityStyles[insight.severity])}
        >
          <div className="flex items-start justify-between gap-2">
            <div className="flex items-start gap-2 flex-1">
              <span className="text-base mt-0.5">{severityIcons[insight.severity]}</span>
              <div>
                <p className="font-medium text-sm">{insight.title}</p>
                {expanded === insight.id && (
                  <p className="mt-1 text-sm opacity-80">{insight.body}</p>
                )}
              </div>
            </div>
            <div className="flex items-center gap-2 flex-shrink-0">
              <button
                onClick={() => setExpanded(expanded === insight.id ? null : insight.id)}
                className="text-xs underline opacity-70 hover:opacity-100"
              >
                {expanded === insight.id ? "閉じる" : "詳細"}
              </button>
              <button
                onClick={() => handleDismiss(insight.id)}
                className="text-xs opacity-50 hover:opacity-80"
                title="非表示にする"
              >
                ✕
              </button>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
