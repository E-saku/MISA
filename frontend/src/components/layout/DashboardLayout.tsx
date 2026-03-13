"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { clsx } from "clsx";
import { useAuth } from "@/hooks/useAuth";

interface NavItem {
  href: string;
  label: string;
  icon: string;
}

interface DashboardLayoutProps {
  children: React.ReactNode;
  projectId: string;
  projectName?: string;
}

export function DashboardLayout({ children, projectId, projectName }: DashboardLayoutProps) {
  const pathname = usePathname();
  const { user, logout } = useAuth();

  const navItems: NavItem[] = [
    { href: `/dashboard/${projectId}`, label: "サマリー", icon: "📊" },
    { href: `/dashboard/${projectId}/channels`, label: "チャネル分析", icon: "🔀" },
    { href: `/dashboard/${projectId}/landing-pages`, label: "LP分析", icon: "📄" },
    { href: `/dashboard/${projectId}/devices`, label: "デバイス分析", icon: "📱" },
    { href: `/dashboard/${projectId}/events`, label: "イベント分析", icon: "🎯" },
  ];

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Link href="/projects" className="text-indigo-600 font-bold text-lg">MISA</Link>
          {projectName && (
            <>
              <span className="text-gray-300">/</span>
              <span className="text-gray-700 font-medium truncate max-w-xs">{projectName}</span>
            </>
          )}
        </div>
        <div className="flex items-center gap-4">
          <Link
            href={`/upload/${projectId}`}
            className="text-sm bg-indigo-600 text-white px-4 py-1.5 rounded-lg hover:bg-indigo-700 transition-colors"
          >
            CSVをアップロード
          </Link>
          <div className="flex items-center gap-2">
            <span className="text-sm text-gray-600">{user?.name}</span>
            <button onClick={logout} className="text-xs text-gray-400 hover:text-gray-600">
              ログアウト
            </button>
          </div>
        </div>
      </header>

      <div className="flex flex-1">
        {/* Sidebar */}
        <aside className="w-52 bg-white border-r border-gray-200 py-4 flex-shrink-0">
          <nav className="space-y-1 px-3">
            {navItems.map((item) => {
              const isActive = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={clsx(
                    "flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm font-medium transition-colors",
                    isActive
                      ? "bg-indigo-50 text-indigo-700"
                      : "text-gray-600 hover:bg-gray-50 hover:text-gray-900"
                  )}
                >
                  <span>{item.icon}</span>
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>
        </aside>

        {/* Main content */}
        <main className="flex-1 p-6 overflow-auto bg-gray-50">
          {children}
        </main>
      </div>
    </div>
  );
}
