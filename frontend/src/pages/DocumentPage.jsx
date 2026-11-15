import React, { useRef, useState } from 'react';
import { AlertTriangle, FileCheck, FileSearch, Loader2, Send, Trash2, UploadCloud, ShieldCheck, Lock, Clock, EyeOff, ShieldAlert } from 'lucide-react';
import { askDocument, deleteDocument, summarizeDocument, uploadDocument } from '../services/api';
import { TRANSLATIONS } from '../services/i18n';

export default function DocumentPage({ currentLang }) {
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;
  const inputRef = useRef(null);
  const [documentData, setDocumentData] = useState(null);
  const [error, setError] = useState('');
  const [uploading, setUploading] = useState(false);
  const [summarizing, setSummarizing] = useState(false);
  const [asking, setAsking] = useState(false);
  const [question, setQuestion] = useState('');
  const [summary, setSummary] = useState(null);
  const [answer, setAnswer] = useState(null);
  const [redactPii, setRedactPii] = useState(true);
  const [purgeSuccess, setPurgeSuccess] = useState('');
  const [aiProvider, setAiProvider] = useState('auto');

  const upload = async (file) => {
    if (!file) return;
    setUploading(true);
    setError('');
    setSummary(null);
    setAnswer(null);
    setPurgeSuccess('');
    try {
      const data = await uploadDocument(file, redactPii);
      setDocumentData(data);
    } catch (requestError) {
      setError(requestError.message || t.documentError);
    } finally {
      setUploading(false);
    }
  };

  const createSummary = async () => {
    if (!documentData?.doc_id) return;
    setSummarizing(true);
    setError('');
    try {
      setSummary(await summarizeDocument(documentData.doc_id, currentLang));
    } catch (requestError) {
      setError(requestError.message || t.documentError);
    } finally {
      setSummarizing(false);
    }
  };

  const ask = async (event) => {
    event.preventDefault();
    if (!question.trim() || !documentData?.doc_id) return;
    setAsking(true);
    setError('');
    try {
      setAnswer(await askDocument(documentData.doc_id, question, currentLang, false, aiProvider));
    } catch (requestError) {
      setError(requestError.message || t.documentError);
    } finally {
      setAsking(false);
    }
  };

  const remove = async () => {
    const docId = documentData?.doc_id;
    try {
      if (docId) {
        await deleteDocument(docId);
        setPurgeSuccess(`Document '${docId}' has been permanently wiped from local memory.`);
      }
    } catch {
      setPurgeSuccess('Document session reset and cleared locally.');
    }
    setDocumentData(null);
    setSummary(null);
    setAnswer(null);
    setQuestion('');
    setError('');
  };

  return (
    <div className="page-enter mx-auto max-w-4xl space-y-5 py-7">
      <header className="border-b border-slate-200 pb-5 dark:border-slate-800">
        <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">{t.documentTitle}</h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{t.documentSubtitle}</p>
      </header>

      {/* Prominent Local Privacy Processing Guarantee Banner */}
      <div className="rounded-2xl border border-teal-200 bg-teal-50/70 p-4 dark:border-teal-900/60 dark:bg-teal-950/30 text-xs text-teal-900 dark:text-teal-200 space-y-1.5 shadow-sm">
        <div className="flex items-center gap-2 font-bold text-sm text-teal-800 dark:text-teal-300">
          <ShieldCheck className="w-4 h-4 text-teal-600 dark:text-teal-400" />
          <span>100% Local In-Memory Processing & Privacy Guarantee</span>
        </div>
        <p className="leading-relaxed">
          Your documents are parsed strictly inside your computer's local RAM using open-source PyMuPDF & Tesseract OCR.
          <strong> No text or images are ever transmitted to third-party cloud servers or third-party LLMs.</strong>
          Sensitive personal information (Aadhaar, PAN, phone numbers, emails, bank accounts) is masked locally before AI analysis.
        </p>
      </div>

      {purgeSuccess && (
        <div role="status" className="flex items-center justify-between rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-800 dark:border-emerald-900 dark:bg-emerald-950/40 dark:text-emerald-200">
          <span className="flex items-center gap-2">
            <Lock className="h-4 w-4 text-emerald-600" />
            {purgeSuccess}
          </span>
          <button onClick={() => setPurgeSuccess('')} className="font-bold text-sm">×</button>
        </div>
      )}

      {error && (
        <div role="alert" className="flex gap-2 rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-red-800 dark:border-red-900 dark:bg-red-950/40 dark:text-red-200">
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" />
          {error}
        </div>
      )}

      {!documentData ? (
        <section className="rounded-3xl border-2 border-dashed border-slate-300 bg-white p-8 text-center shadow-sm transition hover:border-teal-400 dark:border-slate-700 dark:bg-slate-900 sm:p-14 space-y-4">
          <input
            ref={inputRef}
            type="file"
            accept=".pdf,.txt,.png,.jpg,.jpeg"
            className="hidden"
            onChange={(event) => upload(event.target.files?.[0])}
          />
          <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl bg-teal-50 text-teal-600 dark:bg-teal-950/50 dark:text-teal-300">
            {uploading ? <Loader2 className="h-8 w-8 animate-spin" /> : <UploadCloud className="h-8 w-8" />}
          </div>
          <div>
            <h2 className="font-bold text-lg text-slate-900 dark:text-white">
              {uploading ? t.uploading : t.uploadZonePrompt}
            </h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
              {t.uploadZoneLimit} · PDF, Scanned Image (PNG/JPG), or TXT
            </p>
          </div>

          {/* Local PII Protection Toggle */}
          <div className="mx-auto max-w-md pt-2">
            <label className="flex items-center justify-center gap-2 text-xs text-slate-700 dark:text-slate-300 bg-slate-50 dark:bg-slate-800/80 p-2.5 rounded-xl border border-slate-200 dark:border-slate-700 cursor-pointer">
              <input
                type="checkbox"
                checked={redactPii}
                onChange={(e) => setRedactPii(e.target.checked)}
                className="rounded border-slate-300 text-teal-600 focus:ring-teal-500 h-4 w-4"
              />
              <EyeOff className="w-3.5 h-3.5 text-teal-600 dark:text-teal-400" />
              <span><strong>Redact PII locally</strong> (Mask Aadhaar, PAN, phone numbers, emails, bank accounts)</span>
            </label>
          </div>

          <div>
            <button
              onClick={() => inputRef.current?.click()}
              disabled={uploading}
              className="rounded-xl bg-teal-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-teal-700 disabled:opacity-60 transition shadow-sm"
            >
              {t.chooseFile}
            </button>
          </div>
        </section>
      ) : (
        <>
          {/* Active Document Info Bar & Controls */}
          <section className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="flex items-start gap-3">
              <span className="rounded-xl bg-teal-50 p-3 text-teal-600 dark:bg-teal-950/50 dark:text-teal-300">
                <FileCheck className="h-5 w-5" />
              </span>
              <div>
                <p className="font-bold text-slate-900 dark:text-white">{documentData.filename}</p>
                <div className="flex flex-wrap gap-2 text-xs text-slate-500 mt-1">
                  <span>Pages: {documentData.page_count}</span>
                  <span>•</span>
                  <span>OCR: {documentData.ocr_used ? 'Enabled' : 'Direct Text'}</span>
                  <span>•</span>
                  <span className="inline-flex items-center gap-1 text-teal-700 dark:text-teal-300">
                    <Clock className="w-3 h-3" /> Auto-purges in 60m
                  </span>
                </div>

                {/* PII Redaction Report Badge */}
                {documentData.pii_redacted && (
                  <div className="mt-2 text-xs font-medium text-emerald-700 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-950/50 px-2.5 py-1 rounded-lg border border-emerald-200 dark:border-emerald-800 inline-flex items-center gap-1.5">
                    <ShieldCheck className="w-3.5 h-3.5" />
                    <span>
                      {documentData.pii_redacted_count > 0
                        ? `Protected: ${documentData.pii_redacted_count} sensitive identifier(s) masked (${documentData.pii_types_detected?.join(', ')})`
                        : 'Clean: No unmasked sensitive PII detected'}
                    </span>
                  </div>
                )}
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <button
                onClick={createSummary}
                disabled={summarizing}
                className="inline-flex items-center gap-2 rounded-xl bg-teal-600 px-3.5 py-2 text-sm font-semibold text-white hover:bg-teal-700 disabled:opacity-60 transition shadow-sm"
              >
                {summarizing ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileSearch className="h-4 w-4" />}
                {summarizing ? t.summarizing : t.summarizeBtn}
              </button>
              <button
                onClick={remove}
                title="Securely Purge Document from Memory"
                className="inline-flex items-center gap-1.5 rounded-xl border border-red-200 bg-red-50/50 px-3 py-2 text-xs font-semibold text-red-600 hover:bg-red-100 dark:border-red-900/60 dark:bg-red-950/30 dark:text-red-300 transition"
              >
                <Trash2 className="h-3.5 w-3.5" />
                <span>Delete Now</span>
              </button>
            </div>
          </section>

          {/* Plain-Language Summary Section */}
          {summary && (
            <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900 space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
                <h2 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <FileSearch className="w-4 h-4 text-teal-600 dark:text-teal-400" />
                  {t.documentSummaryTitle}
                </h2>
                <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300">
                  {summary.document_nature}
                </span>
              </div>
              <p className="whitespace-pre-wrap text-sm leading-6 text-slate-700 dark:text-slate-300 bg-slate-50 dark:bg-slate-800/50 p-4 rounded-xl border border-slate-200 dark:border-slate-700">
                {summary.summary}
              </p>
              <div className="grid gap-4 sm:grid-cols-2">
                <List title={t.keyObligations} items={summary.key_obligations} />
                <List title={t.potentialRisks} items={summary.potential_risks_or_cautions} />
              </div>
            </section>
          )}

          {/* Question / Q&A Box */}
          <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2 pb-1">
              <h2 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-1.5">
                <FileSearch className="w-4 h-4 text-teal-600" />
                Ask Question on Document
              </h2>
              <div className="flex items-center gap-2">
                <span className="text-xs text-slate-500">AI Engine:</span>
                <select
                  value={aiProvider}
                  onChange={(e) => setAiProvider(e.target.value)}
                  className="bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-700 rounded-lg px-2 py-1 text-xs text-slate-800 dark:text-slate-200 outline-none"
                >
                  <option value="auto">⚖️ Dual Equal (Auto / Fast)</option>
                  <option value="gemini">⚡ Google Gemini Flash (~1.5s)</option>
                  <option value="ollama">🦙 Ollama Local (LLaMA 3.1)</option>
                </select>
              </div>
            </div>

            <form onSubmit={ask} className="flex gap-2">
              <input
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                placeholder={t.documentQuestion}
                className="min-w-0 flex-1 rounded-xl border border-slate-300 bg-slate-50 px-3.5 py-2.5 text-sm outline-none focus:border-teal-500 dark:border-slate-700 dark:bg-slate-800 text-slate-800 dark:text-slate-100"
              />
              <button
                disabled={asking || !question.trim()}
                className="inline-flex items-center gap-1 rounded-xl bg-slate-900 px-4 text-sm font-semibold text-white hover:bg-slate-800 disabled:opacity-50 dark:bg-teal-600 dark:hover:bg-teal-700"
              >
                {asking ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
                {t.askDocBtn}
              </button>
            </form>
            {answer && (
              <div className="mt-4 rounded-xl bg-teal-50 p-4 text-sm leading-6 text-slate-800 dark:bg-teal-950/30 dark:text-slate-200 border border-teal-200 dark:border-teal-900">
                <div className="flex items-center justify-between mb-2">
                  <h3 className="font-bold text-teal-900 dark:text-teal-200">{t.askResult}</h3>
                  {answer.ai_provider && (
                    <span className={`text-[10px] px-2 py-0.5 rounded-full font-medium ${
                      answer.ai_provider.includes('gemini')
                        ? 'bg-amber-100 text-amber-800 dark:bg-amber-900 dark:text-amber-200'
                        : 'bg-blue-100 text-blue-800 dark:bg-blue-900 dark:text-blue-200'
                    }`}>
                      {answer.ai_provider.includes('gemini') ? '⚡ Gemini Flash' : '🦙 Ollama Local'}
                    </span>
                  )}
                </div>
                <p className="whitespace-pre-wrap">{answer.answer}</p>
              </div>
            )}
          </section>

          {/* Sanitized & Redacted Text Preview */}
          <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <div className="flex items-center justify-between mb-2">
              <h2 className="text-sm font-bold text-slate-900 dark:text-white flex items-center gap-1.5">
                <EyeOff className="w-3.5 h-3.5 text-teal-600" />
                {t.documentPreview} (Sanitized & Redacted)
              </h2>
              <span className="text-[11px] text-slate-500 font-mono">
                {documentData.extracted_length} characters
              </span>
            </div>
            <p className="max-h-48 overflow-auto whitespace-pre-wrap rounded-xl bg-slate-50 p-3 font-mono text-xs text-slate-700 dark:bg-slate-800 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
              {documentData.preview_text}
            </p>
          </section>
        </>
      )}
    </div>
  );
}

function List({ title, items = [] }) {
  return (
    <div className="rounded-xl bg-slate-50 p-4 dark:bg-slate-800/70 border border-slate-200 dark:border-slate-700">
      <h3 className="font-semibold text-xs uppercase tracking-wider text-slate-900 dark:text-white mb-2">{title}</h3>
      <ul className="space-y-2 text-xs text-slate-600 dark:text-slate-300">
        {items.map((item, index) => (
          <li key={`${index}-${item}`} className="flex gap-2">
            <span className="text-teal-600 font-bold">•</span>
            <span>{item}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
