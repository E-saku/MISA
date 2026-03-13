import { CsvUploadForm } from "@/components/forms/CsvUploadForm";
import { Card } from "@/components/ui/Card";
import Link from "next/link";

interface Props {
  params: Promise<{ projectId: string }>;
}

export default async function UploadPage({ params }: Props) {
  const { projectId } = await params;

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex items-center gap-4">
        <Link href="/projects" className="text-indigo-600 font-bold text-xl">MISA</Link>
        <span className="text-gray-300">/</span>
        <Link href={`/projects/${projectId}`} className="text-sm text-gray-500 hover:text-gray-700">
          プロジェクト詳細
        </Link>
        <span className="text-gray-300">/</span>
        <span className="text-sm text-gray-700 font-medium">CSVアップロード</span>
      </header>
      <main className="max-w-3xl mx-auto px-6 py-8">
        <Card>
          <h2 className="text-xl font-bold text-gray-800 mb-2">GA4データをアップロード</h2>
          <p className="text-sm text-gray-500 mb-6">
            GA4からエクスポートしたCSVをアップロードすると、自動的にダッシュボードに反映されます。
          </p>
          <CsvUploadForm projectId={projectId} />
        </Card>
      </main>
    </div>
  );
}
