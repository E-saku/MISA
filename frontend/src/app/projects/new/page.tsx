"use client";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useRouter } from "next/navigation";
import Link from "next/link";
import api from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Alert } from "@/components/ui/Alert";

const schema = z.object({
  name: z.string().min(1, "プロジェクト名を入力してください"),
  description: z.string().optional(),
  ga4_property_id: z.string().optional(),
});

type FormData = z.infer<typeof schema>;

export default function NewProjectPage() {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<FormData>({
    resolver: zodResolver(schema),
  });

  const onSubmit = async (data: FormData) => {
    setError(null);
    try {
      const res = await api.post("/projects", data);
      router.push(`/projects/${res.data.id}`);
    } catch (err: any) {
      setError(err.response?.data?.detail?.message || "プロジェクトの作成に失敗しました。");
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-4">
        <Link href="/projects" className="text-indigo-600 font-bold text-xl">MISA</Link>
      </header>
      <main className="max-w-2xl mx-auto px-6 py-8">
        <div className="mb-6">
          <Link href="/projects" className="text-sm text-indigo-600 hover:underline">
            ← プロジェクト一覧に戻る
          </Link>
        </div>
        <Card>
          <h2 className="text-xl font-bold text-gray-800 mb-6">新しいプロジェクトを作成</h2>

          {error && <Alert variant="error" className="mb-4">{error}</Alert>}

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                プロジェクト名 <span className="text-red-500">*</span>
              </label>
              <input
                {...register("name")}
                type="text"
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                placeholder="例: コーポレートサイト 2024年"
              />
              {errors.name && <p className="text-red-500 text-xs mt-1">{errors.name.message}</p>}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">説明（任意）</label>
              <textarea
                {...register("description")}
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                rows={3}
                placeholder="このプロジェクトの説明を入力してください"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                GA4プロパティID（任意）
              </label>
              <input
                {...register("ga4_property_id")}
                type="text"
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                placeholder="例: 12345678"
              />
              <p className="text-xs text-gray-400 mt-1">GA4管理画面のプロパティIDを入力してください（任意）</p>
            </div>

            <div className="flex gap-3 pt-2">
              <Button type="submit" loading={isSubmitting} size="lg">
                プロジェクトを作成
              </Button>
              <Button type="button" variant="secondary" size="lg" onClick={() => router.back()}>
                キャンセル
              </Button>
            </div>
          </form>
        </Card>
      </main>
    </div>
  );
}
