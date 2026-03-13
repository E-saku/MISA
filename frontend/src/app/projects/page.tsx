"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import api from "@/lib/api";
import { useAuth } from "@/hooks/useAuth";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Spinner } from "@/components/ui/Spinner";
import { Alert } from "@/components/ui/Alert";
import type { ProjectListItem } from "@/types/project";
import { format } from "date-fns";
import { ja } from "date-fns/locale";

export default function ProjectsPage() {
  const router = useRouter();
  const { user, logout } = useAuth();
  const [projects, setProjects] = useState<ProjectListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api.get("/projects")
      .then((res) => setProjects(res.data.items))
      .catch(() => setError("プロジェクトの読み込みに失敗しました。"))
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
        <h1 className="text-xl font-bold text-indigo-600">MISA</h1>
        <div className="flex items-center gap-4">
          <span className="text-sm text-gray-500">{user?.name}</span>
          <button onClick={logout} className="text-sm text-gray-400 hover:text-gray-600">ログアウト</button>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-6 py-8">
        <div className="flex items-center justify-between mb-6">
          <h2 className="text-xl font-bold text-gray-800">プロジェクト一覧</h2>
          <Button onClick={() => router.push("/projects/new")}>
            + 新しいプロジェクト
          </Button>
        </div>

        {loading && (
          <div className="flex justify-center py-12">
            <Spinner size="lg" />
          </div>
        )}

        {error && <Alert variant="error">{error}</Alert>}

        {!loading && !error && projects.length === 0 && (
          <Card className="text-center py-16">
            <p className="text-5xl mb-4">📊</p>
            <h3 className="text-lg font-semibold text-gray-700 mb-2">プロジェクトがありません</h3>
            <p className="text-sm text-gray-500 mb-6">
              まず新しいプロジェクトを作成して、GA4のCSVをアップロードしましょう。
            </p>
            <Button onClick={() => router.push("/projects/new")}>
              プロジェクトを作成する
            </Button>
          </Card>
        )}

        <div className="grid gap-4">
          {projects.map((p) => (
            <Card key={p.id} className="hover:border-indigo-200 transition-colors cursor-pointer" onClick={() => router.push(`/projects/${p.id}`)}>
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-semibold text-gray-800">{p.name}</h3>
                  {p.description && <p className="text-sm text-gray-500 mt-0.5">{p.description}</p>}
                  <div className="flex items-center gap-4 mt-2 text-xs text-gray-400">
                    <span>CSVアップロード: {p.upload_count}件</span>
                    {p.last_uploaded_at && (
                      <span>最終更新: {format(new Date(p.last_uploaded_at), "M月d日", { locale: ja })}</span>
                    )}
                  </div>
                </div>
                <div className="flex gap-2">
                  <Link
                    href={`/dashboard/${p.id}`}
                    onClick={(e) => e.stopPropagation()}
                    className="text-sm bg-indigo-50 text-indigo-600 px-3 py-1.5 rounded-lg hover:bg-indigo-100 transition-colors"
                  >
                    ダッシュボード
                  </Link>
                </div>
              </div>
            </Card>
          ))}
        </div>
      </main>
    </div>
  );
}
