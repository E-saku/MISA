import { clsx } from "clsx";

type AlertVariant = "info" | "warning" | "error" | "success";

interface AlertProps {
  variant?: AlertVariant;
  title?: string;
  children: React.ReactNode;
  className?: string;
}

const styles: Record<AlertVariant, { container: string; icon: string }> = {
  info: { container: "bg-blue-50 border-blue-200 text-blue-800", icon: "ℹ️" },
  warning: { container: "bg-yellow-50 border-yellow-200 text-yellow-800", icon: "⚠️" },
  error: { container: "bg-red-50 border-red-200 text-red-800", icon: "✕" },
  success: { container: "bg-green-50 border-green-200 text-green-800", icon: "✓" },
};

export function Alert({ variant = "info", title, children, className }: AlertProps) {
  const s = styles[variant];
  return (
    <div className={clsx("rounded-lg border p-4", s.container, className)}>
      {title && (
        <div className="flex items-center gap-2 font-semibold mb-1">
          <span>{s.icon}</span>
          <span>{title}</span>
        </div>
      )}
      <div className="text-sm">{children}</div>
    </div>
  );
}
