import { clsx } from "clsx";

interface CardProps {
  children: React.ReactNode;
  className?: string;
  padding?: "sm" | "md" | "lg" | "none";
}

export function Card({ children, className, padding = "md" }: CardProps) {
  const paddings = { sm: "p-4", md: "p-6", lg: "p-8", none: "" };
  return (
    <div className={clsx("bg-white rounded-xl shadow-sm border border-gray-100", paddings[padding], className)}>
      {children}
    </div>
  );
}
