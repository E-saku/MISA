"use client";
import { useState, useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { clsx } from "clsx";
import { useRouter } from "next/navigation";
import api from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { Alert } from "@/components/ui/Alert";
import type { CsvType, UploadErrorDetail } from "@/types/upload";

const CSV_TYPES: { value: CsvType; label: string; description: string; icon: string }[] = [
  { value: "summary", label: "日別サマリー", description: "GA4で「日付別」で出力したCSV", icon: "📊" },
  { value: "channels", label: "チャネル別", description: "流入経路（SEO・広告など）別のデータ", icon: "🔀" },
  { value: "landing_pages", label: "ランディングページ別", description: "最初に訪問したページ別のデータ", icon: "📄" },
  { value: "devices", label: "デバイス別", description: "スマホ・PC・タブレット別のデータ", icon: "📱" },
  { value: "events", label: "イベント別", description: "クリックや購入などのユーザー行動別", icon: "🎯" },
];

type Step = "select-type" | "select-file" | "uploading" | "success" | "error";

interface CsvUploadFormProps {
  projectId: string;
}

export function CsvUploadForm({ projectId }: CsvUploadFormProps) {
  const router = useRouter();
  const [step, setStep] = useState<Step>("select-type");
  const [csvType, setCsvType] = useState<CsvType | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [uploadResult, setUploadResult] = useState<{ row_count: number; period_start?: string; period_end?: string } | null>(null);
  const [uploadErrors, setUploadErrors] = useState<UploadErrorDetail[]>([]);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const onDrop = useCallback((acceptedFiles: File[]) => {
    if (acceptedFiles.length > 0) {
      setFile(acceptedFiles[0]);
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { "text/csv": [".csv"] },
    maxFiles: 1,
  });

  const handleUpload = async () => {
    if (!file || !csvType) return;
    setStep("uploading");

    const formData = new FormData();
    formData.append("file", file);
    formData.append("csv_type", csvType);

    try {
      const res = await api.post(`/projects/${projectId}/uploads`, formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      setUploadResult({ row_count: res.data.row_count || 0 });
      setStep("success");
    } catch (err: any) {
      const detail = err.response?.data?.detail;
      if (detail?.errors) {
        setUploadErrors(detail.errors);
        setErrorMessage(detail.message || "CSVの形式に問題があります。");
      } else {
        setErrorMessage(detail?.message || "アップロードに失敗しました。");
      }
      setStep("error");
    }
  };

  return (
    <div className="max-w-2xl mx-auto">
      {/* ステップ1: CSV種別選択 */}
      {step === "select-type" && (
        <div>
          <h2 className="text-lg font-semibold text-gray-800 mb-4">
            どのCSVをアップロードしますか？
          </h2>
          <div className="space-y-2">
            {CSV_TYPES.map((type) => (
              <button
                key={type.value}
                onClick={() => { setCsvType(type.value); setStep("select-file"); }}
                className={clsx(
                  "w-full flex items-start gap-4 p-4 rounded-xl border-2 text-left transition-all hover:border-indigo-400 hover:bg-indigo-50",
                  csvType === type.value ? "border-indigo-500 bg-indigo-50" : "border-gray-200 bg-white"
                )}
              >
                <span className="text-2xl">{type.icon}</span>
                <div>
                  <p className="font-medium text-gray-800">{type.label}</p>
                  <p className="text-sm text-gray-500">{type.description}</p>
                </div>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* ステップ2: ファイル選択 */}
      {step === "select-file" && (
        <div>
          <button onClick={() => setStep("select-type")} className="text-sm text-indigo-600 hover:underline mb-4 flex items-center gap-1">
            ← CSV種別を変更
          </button>
          <div className="mb-4 p-3 bg-indigo-50 rounded-lg text-sm text-indigo-700">
            選択中: <strong>{CSV_TYPES.find(t => t.value === csvType)?.label}</strong>
          </div>

          <div
            {...getRootProps()}
            className={clsx(
              "border-2 border-dashed rounded-xl p-10 text-center cursor-pointer transition-colors",
              isDragActive ? "border-indigo-400 bg-indigo-50" : "border-gray-300 hover:border-gray-400 bg-white"
            )}
          >
            <input {...getInputProps()} />
            <p className="text-3xl mb-3">📁</p>
            {file ? (
              <div>
                <p className="font-medium text-gray-800">{file.name}</p>
                <p className="text-sm text-gray-500 mt-1">
                  {(file.size / 1024).toFixed(0)} KB
                </p>
              </div>
            ) : (
              <div>
                <p className="text-gray-600 font-medium">
                  {isDragActive ? "ここにドロップ！" : "CSVファイルをドラッグ＆ドロップ"}
                </p>
                <p className="text-sm text-gray-400 mt-1">または クリックしてファイルを選択</p>
                <p className="text-xs text-gray-400 mt-2">対応形式: .csv（UTF-8 / Shift-JIS）｜最大10MB</p>
              </div>
            )}
          </div>

          {file && (
            <div className="mt-4 flex gap-2">
              <Button onClick={handleUpload} size="lg" className="flex-1">
                アップロード開始
              </Button>
              <Button variant="secondary" onClick={() => setFile(null)}>
                ファイルを変更
              </Button>
            </div>
          )}
        </div>
      )}

      {/* ステップ3: アップロード中 */}
      {step === "uploading" && (
        <div className="text-center py-16">
          <div className="flex justify-center mb-4">
            <svg className="animate-spin h-12 w-12 text-indigo-600" fill="none" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
            </svg>
          </div>
          <p className="text-gray-600 font-medium">CSVを解析中です...</p>
          <p className="text-sm text-gray-400 mt-1">しばらくお待ちください</p>
        </div>
      )}

      {/* ステップ4a: 成功 */}
      {step === "success" && (
        <div className="text-center py-12">
          <div className="text-5xl mb-4">✅</div>
          <h2 className="text-xl font-bold text-gray-800 mb-2">アップロード完了！</h2>
          <p className="text-gray-500 text-sm">
            {uploadResult?.row_count}件のデータを保存しました
          </p>
          <div className="mt-6 flex flex-col gap-2">
            <Button onClick={() => router.push(`/dashboard/${projectId}`)} size="lg">
              ダッシュボードを見る
            </Button>
            <Button
              variant="secondary"
              onClick={() => { setStep("select-type"); setCsvType(null); setFile(null); }}
            >
              別のCSVをアップロード
            </Button>
          </div>
        </div>
      )}

      {/* ステップ4b: エラー */}
      {step === "error" && (
        <div>
          <div className="text-center mb-6">
            <div className="text-4xl mb-3">⚠️</div>
            <h2 className="text-lg font-bold text-gray-800">CSVに問題が見つかりました</h2>
            <p className="text-sm text-gray-500 mt-1">以下を修正してから再アップロードしてください</p>
          </div>

          {errorMessage && (
            <Alert variant="error" className="mb-4">{errorMessage}</Alert>
          )}

          {uploadErrors.length > 0 && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4 space-y-2">
              {uploadErrors.map((err, i) => (
                <div key={i} className="text-sm text-red-700">
                  <span className="font-medium">・</span> {err.message}
                </div>
              ))}
            </div>
          )}

          <div className="mt-6">
            <Button
              variant="secondary"
              onClick={() => { setStep("select-type"); setCsvType(null); setFile(null); setUploadErrors([]); setErrorMessage(null); }}
              className="w-full"
            >
              別のファイルを選択する
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
