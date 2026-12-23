import React, { useEffect, useState } from 'react';
import {
  BookOpen,
  ExternalLink,
  Loader2,
  Search,
  Sparkles,
  GitBranch,
  Calendar,
  CheckCircle2,
  History,
  Scale,
  PlusCircle,
  FileCheck
} from 'lucide-react';
import {
  fetchLegalCategories,
  searchLegalKnowledge,
  fetchStatuteRegistry,
  updateStatuteSource,
  compareRetrieval
} from '../services/api';
import {
  getOfflineLegalCategories,
  searchOfflineLegalKnowledge
} from '../services/offlineLegalFallback';
import { TRANSLATIONS } from '../services/i18n';

export default function KnowledgePage({ currentLang, onAskAboutTopic }) {
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;
  const [activeTab, setActiveTab] = useState('explorer'); // 'explorer', 'registry', 'benchmark'

  // Explorer state (seeded immediately from bundled dataset for instant zero-spinner rendering)
  const [categories, setCategories] = useState(() => getOfflineLegalCategories());
  const [selected, setSelected] = useState('');
  const [query, setQuery] = useState('');
  const [records, setRecords] = useState(() => searchOfflineLegalKnowledge('', '').results || []);
  const [loading, setLoading] = useState(false);
  const [selectedRecord, setSelectedRecord] = useState(null);

  // Registry state
  const [statutes, setStatutes] = useState([]);
  const [registryLoading, setRegistryLoading] = useState(false);
  const [showUpdateModal, setShowUpdateModal] = useState(false);
  const [updateForm, setUpdateForm] = useState({
    statute_id: '',
    new_version: '',
    effective_date: '',
    official_source_url: '',
    amendment_note: '',
    verified_by: 'LegalSaathi Verification Officer'
  });
  const [updateStatus, setUpdateStatus] = useState('');

  // Benchmark / Comparison state
  const [compareQuery, setCompareQuery] = useState('What are my rights if an employer refuses to pay my salary?');
  const [compareResult, setCompareResult] = useState(null);
  const [comparing, setComparing] = useState(false);

  const loadExplorer = async (nextQuery = query, nextCategory = selected) => {
    setRecords(searchOfflineLegalKnowledge(nextQuery, nextCategory).results || []);
    try {
      const result = await searchLegalKnowledge(nextQuery, nextCategory);
      setRecords(result.results || []);
    } finally {
      setLoading(false);
    }
  };

  const loadRegistry = async () => {
    setRegistryLoading(true);
    try {
      const data = await fetchStatuteRegistry();
      setStatutes(data || []);
      if (data && data.length > 0 && !updateForm.statute_id) {
        setUpdateForm((prev) => ({
          ...prev,
          statute_id: data[0].statute_id,
          official_source_url: data[0].canonical_source_url
        }));
      }
    } finally {
      setRegistryLoading(false);
    }
  };

  const handleRunComparison = async () => {
    if (!compareQuery.trim()) return;
    setComparing(true);
    try {
      const res = await compareRetrieval(compareQuery);
      setCompareResult(res);
    } catch (err) {
      console.error(err);
    } finally {
      setComparing(false);
    }
  };

  useEffect(() => {
    (async () => {
      try {
        const cats = await fetchLegalCategories();
        setCategories(cats);
      } finally {
        await loadExplorer('', '');
      }
    })();
  }, []);

  useEffect(() => {
    if (activeTab === 'registry') {
      loadRegistry();
    } else if (activeTab === 'benchmark' && !compareResult) {
      handleRunComparison();
    }
  }, [activeTab]);

  const handleUpdateSubmit = async (e) => {
    e.preventDefault();
    setUpdateStatus('Saving update and re-indexing knowledge base...');
    try {
      const res = await updateStatuteSource(updateForm);
      setUpdateStatus(`✅ ${res.message}`);
      await loadRegistry();
      await loadExplorer();
      setTimeout(() => {
        setShowUpdateModal(false);
        setUpdateStatus('');
      }, 1800);
    } catch (err) {
      setUpdateStatus(`❌ ${err.message}`);
    }
  };

  const explanation = (record) =>
    currentLang === 'hi' && record.simplified_explanation_hi
      ? record.simplified_explanation_hi
      : currentLang === 'kn' && record.simplified_explanation_kn
      ? record.simplified_explanation_kn
      : record.simplified_explanation;

  return (
    <div className="page-enter mx-auto max-w-6xl space-y-6 py-7">
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-stone-200 dark:border-stone-800 pb-5">
        <div>
          <span className="font-mono text-[10px] text-amber-600 dark:text-amber-400 font-bold tracking-widest uppercase block">
            OFFICIAL COMPENDIUM · BHARAT STATUTES
          </span>
          <h1 className="flex items-center gap-2 text-2xl sm:text-3xl font-serif font-bold text-stone-900 dark:text-stone-100 mt-0.5">
            <BookOpen className="h-6 w-6 text-amber-600 dark:text-amber-400" />
            {t.explorerTitle}
          </h1>
          <p className="mt-1 font-editorial italic text-sm text-stone-500 dark:text-stone-400">{t.explorerSubtitle}</p>
        </div>

        {/* Tab Switcher */}
        <div className="flex rounded-xl bg-slate-100 p-1 dark:bg-slate-800 text-xs font-semibold">
          <button
            onClick={() => setActiveTab('explorer')}
            className={`rounded-lg px-3 py-1.5 transition ${
              activeTab === 'explorer'
                ? 'bg-white text-slate-900 shadow-sm dark:bg-slate-700 dark:text-white'
                : 'text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white'
            }`}
          >
            Statute Explorer
          </button>
          <button
            onClick={() => setActiveTab('registry')}
            className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition ${
              activeTab === 'registry'
                ? 'bg-white text-slate-900 shadow-sm dark:bg-slate-700 dark:text-white'
                : 'text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white'
            }`}
          >
            <GitBranch className="w-3.5 h-3.5 text-teal-600" />
            <span>Source & Version Registry</span>
          </button>
          <button
            onClick={() => setActiveTab('benchmark')}
            className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition ${
              activeTab === 'benchmark'
                ? 'bg-white text-slate-900 shadow-sm dark:bg-slate-700 dark:text-white'
                : 'text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white'
            }`}
          >
            <Scale className="w-3.5 h-3.5 text-indigo-600" />
            <span>Hybrid vs TF-IDF</span>
          </button>
        </div>
      </header>

      {/* TAB 1: STATUTE EXPLORER */}
      {activeTab === 'explorer' && (
        <div className="space-y-4">
          <form
            onSubmit={(event) => {
              event.preventDefault();
              loadExplorer();
            }}
            className="flex gap-2"
          >
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
              <input
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder={t.searchPlaceholder}
                className="w-full rounded-xl border border-slate-300 bg-white py-2.5 pl-9 pr-3 text-sm outline-none focus:border-teal-500 focus:ring-2 focus:ring-teal-100 dark:border-slate-700 dark:bg-slate-900 dark:focus:ring-teal-950 text-slate-800 dark:text-slate-100"
              />
            </div>
            <button className="rounded-xl bg-teal-600 px-4 text-sm font-semibold text-white hover:bg-teal-700 shadow-sm">
              {t.search}
            </button>
          </form>

          <div className="flex gap-2 overflow-x-auto pb-1">
            <button
              onClick={() => {
                setSelected('');
                loadExplorer(query, '');
              }}
              className={`whitespace-nowrap rounded-full px-3 py-1.5 text-xs font-semibold ${
                !selected
                  ? 'bg-slate-900 text-white dark:bg-slate-100 dark:text-slate-900'
                  : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300'
              }`}
            >
              {t.allCategories}
            </button>
            {categories.map((category) => (
              <button
                key={category}
                onClick={() => {
                  const next = selected === category ? '' : category;
                  setSelected(next);
                  loadExplorer(query, next);
                }}
                className={`whitespace-nowrap rounded-full px-3 py-1.5 text-xs font-semibold ${
                  selected === category
                    ? 'bg-teal-600 text-white'
                    : 'bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300'
                }`}
              >
                {category}
              </button>
            ))}
          </div>

          {loading ? (
            <div className="flex justify-center py-20 text-teal-600">
              <Loader2 className="h-6 w-6 animate-spin" />
            </div>
          ) : records.length === 0 ? (
            <div className="rounded-2xl border border-slate-200 bg-white p-10 text-center text-sm text-slate-500 dark:border-slate-800 dark:bg-slate-900">
              {t.noResults}
            </div>
          ) : (
            <div className="grid gap-5 lg:grid-cols-3">
              <div className="space-y-3 lg:col-span-2">
                {records.map((record) => (
                  <button
                    key={record.document_id}
                    onClick={() => setSelectedRecord(record)}
                    className={`w-full rounded-2xl border bg-white p-4 text-left shadow-sm transition hover:border-teal-400 dark:bg-slate-900 ${
                      selectedRecord?.document_id === record.document_id
                        ? 'border-teal-500 ring-2 ring-teal-100 dark:ring-teal-950'
                        : 'border-slate-200 dark:border-slate-800'
                    }`}
                  >
                    <div className="flex justify-between items-start gap-3">
                      <div>
                        <div className="flex items-center gap-2">
                          <span className="text-xs font-semibold text-teal-700 dark:text-teal-300">
                            {record.legal_category}
                          </span>
                          <span className="text-[10px] bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 px-1.5 py-0.5 rounded font-mono">
                            v{record.statute_version || '2024.1'}
                          </span>
                        </div>
                        <h2 className="mt-1 font-bold text-slate-900 dark:text-white">{record.title}</h2>
                        <p className="mt-1 text-xs text-slate-500">
                          {record.act_name} · {record.section_number}
                        </p>
                      </div>
                      <span className="text-[10px] text-slate-400 whitespace-nowrap">
                        Effective: {record.effective_date}
                      </span>
                    </div>
                    <p className="mt-2 line-clamp-2 text-sm leading-5 text-slate-600 dark:text-slate-300">
                      {explanation(record)}
                    </p>
                  </button>
                ))}
              </div>

              <aside className="h-fit rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900 lg:sticky lg:top-20 space-y-3">
                {selectedRecord ? (
                  <>
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-semibold text-teal-700 dark:text-teal-300">
                        {selectedRecord.legal_category}
                      </span>
                      <span className="text-[10px] bg-teal-50 dark:bg-teal-950 text-teal-700 dark:text-teal-300 px-2 py-0.5 rounded-full font-mono">
                        v{selectedRecord.statute_version || '2024.1'}
                      </span>
                    </div>
                    <h2 className="font-bold text-slate-900 dark:text-white">{selectedRecord.title}</h2>
                    <p className="text-xs text-slate-500 font-medium">
                      {selectedRecord.act_name} — {selectedRecord.section_number}
                    </p>

                    <div className="text-xs text-slate-600 dark:text-slate-400 space-y-1 bg-slate-50 dark:bg-slate-800 p-2.5 rounded-xl border border-slate-200 dark:border-slate-700">
                      <div><strong>Effective Date:</strong> {selectedRecord.effective_date || 'In Force'}</div>
                      <div><strong>Jurisdiction:</strong> {selectedRecord.state_jurisdiction || 'National'}</div>
                      {selectedRecord.applicability && (
                        <div className="text-[11px] pt-1 border-t border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300">
                          <strong>Applicability:</strong> {selectedRecord.applicability}
                        </div>
                      )}
                    </div>

                    <p className="text-sm leading-6 text-slate-600 dark:text-slate-300">
                      {explanation(selectedRecord)}
                    </p>

                    <div className="pt-2 space-y-2">
                      <a
                        href={selectedRecord.official_source_url}
                        target="_blank"
                        rel="noreferrer"
                        className="flex items-center justify-center gap-1 rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 hover:text-teal-600 dark:border-slate-700 dark:text-slate-200"
                      >
                        <ExternalLink className="h-3.5 w-3.5" />
                        {t.officialSource}
                      </a>
                      <button
                        onClick={() =>
                          onAskAboutTopic?.(
                            `Can you explain ${selectedRecord.act_name} ${selectedRecord.section_number} in simple terms?`
                          )
                        }
                        className="flex w-full items-center justify-center gap-1 rounded-xl bg-teal-600 px-3 py-2 text-xs font-semibold text-white hover:bg-teal-700"
                      >
                        <Sparkles className="h-3.5 w-3.5" />
                        {t.readMore}
                      </button>
                    </div>
                  </>
                ) : (
                  <p className="text-sm text-slate-500 dark:text-slate-400">{t.homeTopicHint}</p>
                )}
              </aside>
            </div>
          )}
        </div>
      )}

      {/* TAB 2: SOURCE & VERSION REGISTRY */}
      {activeTab === 'registry' && (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-50 dark:bg-slate-800/80 p-4 rounded-2xl border border-slate-200 dark:border-slate-700">
            <div>
              <h2 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <GitBranch className="w-4 h-4 text-teal-600" />
                Statute Provenance, Version & Effective Date Registry
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Tracks official legislative sources, versions, commencement dates, and historical amendments for all verified Indian statutes.
              </p>
            </div>
            <button
              onClick={() => setShowUpdateModal(true)}
              className="inline-flex items-center gap-1.5 rounded-xl bg-teal-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-teal-700 shadow-sm"
            >
              <PlusCircle className="w-3.5 h-3.5" />
              <span>Record Statute Update</span>
            </button>
          </div>

          {registryLoading ? (
            <div className="flex justify-center py-20 text-teal-600">
              <Loader2 className="h-6 w-6 animate-spin" />
            </div>
          ) : (
            <div className="grid gap-3">
              {statutes.map((item) => (
                <div
                  key={item.statute_id}
                  className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900 space-y-2.5"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-slate-800 pb-2">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-xs font-bold text-teal-700 dark:text-teal-300 bg-teal-50 dark:bg-teal-950 px-2 py-0.5 rounded border border-teal-200 dark:border-teal-800">
                        {item.statute_id}
                      </span>
                      <h3 className="font-bold text-sm text-slate-900 dark:text-white">{item.act_name}</h3>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-xs bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 px-2 py-0.5 rounded font-mono font-bold">
                        v{item.current_version}
                      </span>
                      <span className="inline-flex items-center text-[10px] text-emerald-700 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950 px-2 py-0.5 rounded border border-emerald-200 dark:border-emerald-800">
                        <CheckCircle2 className="w-3 h-3 mr-1" />
                        Verified
                      </span>
                    </div>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-4 gap-2 text-xs text-slate-600 dark:text-slate-300">
                    <div>
                      <span className="text-slate-400 block text-[11px]">Effective Date:</span>
                      <span className="font-semibold flex items-center gap-1">
                        <Calendar className="w-3 h-3 text-teal-600" />
                        {item.effective_date}
                      </span>
                    </div>
                    <div>
                      <span className="text-slate-400 block text-[11px]">Jurisdiction:</span>
                      <span className="font-semibold">{item.state_jurisdiction} ({item.jurisdiction})</span>
                    </div>
                    <div>
                      <span className="text-slate-400 block text-[11px]">Amendments Tracked:</span>
                      <span className="font-semibold">{item.amendment_count} Gazette Notes</span>
                    </div>
                    <div>
                      <span className="text-slate-400 block text-[11px]">Verified By:</span>
                      <span className="font-semibold">{item.verified_by}</span>
                    </div>
                  </div>

                  {item.repealed_predecessors && (
                    <div className="text-[11px] text-slate-600 dark:text-slate-400 bg-slate-50 dark:bg-slate-800/60 p-2 rounded-lg border border-slate-200 dark:border-slate-700">
                      <strong>Replaced / Transitional Note:</strong> {item.repealed_predecessors}
                    </div>
                  )}

                  <div className="flex items-center justify-between text-xs pt-1">
                    <span className="text-[11px] text-slate-400">
                      Last Verified: {item.last_verified_date}
                    </span>
                    <a
                      href={item.canonical_source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-teal-600 hover:text-teal-700 font-semibold text-xs"
                    >
                      <span>{item.official_source_name}</span>
                      <ExternalLink className="w-3 h-3" />
                    </a>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Modal for Recording Statute Update */}
          {showUpdateModal && (
            <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 animate-fade-in">
              <div className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-xl dark:bg-slate-900 border border-slate-200 dark:border-slate-800 space-y-4">
                <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
                  <h3 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                    <GitBranch className="w-4 h-4 text-teal-600" />
                    Record Statute Source & Version Update
                  </h3>
                  <button onClick={() => setShowUpdateModal(false)} className="text-slate-400 hover:text-slate-600 text-lg font-bold">
                    ×
                  </button>
                </div>

                <form onSubmit={handleUpdateSubmit} className="space-y-3 text-xs">
                  <div>
                    <label className="block font-semibold text-slate-700 dark:text-slate-300 mb-1">
                      Target Statute:
                    </label>
                    <select
                      value={updateForm.statute_id}
                      onChange={(e) => {
                        const id = e.target.value;
                        const match = statutes.find((s) => s.statute_id === id);
                        setUpdateForm((prev) => ({
                          ...prev,
                          statute_id: id,
                          official_source_url: match?.canonical_source_url || prev.official_source_url
                        }));
                      }}
                      className="w-full rounded-lg border border-slate-300 bg-white p-2 dark:border-slate-700 dark:bg-slate-800 text-slate-800 dark:text-slate-100"
                    >
                      {statutes.map((s) => (
                        <option key={s.statute_id} value={s.statute_id}>
                          {s.statute_id} — {s.act_name}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="block font-semibold text-slate-700 dark:text-slate-300 mb-1">
                        New Version:
                      </label>
                      <input
                        required
                        value={updateForm.new_version}
                        onChange={(e) => setUpdateForm({ ...updateForm, new_version: e.target.value })}
                        placeholder="e.g. 2024.2 - Amendment"
                        className="w-full rounded-lg border border-slate-300 bg-white p-2 dark:border-slate-700 dark:bg-slate-800 text-slate-800 dark:text-slate-100"
                      />
                    </div>
                    <div>
                      <label className="block font-semibold text-slate-700 dark:text-slate-300 mb-1">
                        Effective Date:
                      </label>
                      <input
                        required
                        type="date"
                        value={updateForm.effective_date}
                        onChange={(e) => setUpdateForm({ ...updateForm, effective_date: e.target.value })}
                        className="w-full rounded-lg border border-slate-300 bg-white p-2 dark:border-slate-700 dark:bg-slate-800 text-slate-800 dark:text-slate-100"
                      />
                    </div>
                  </div>

                  <div>
                    <label className="block font-semibold text-slate-700 dark:text-slate-300 mb-1">
                      Official Source URL:
                    </label>
                    <input
                      required
                      type="url"
                      value={updateForm.official_source_url}
                      onChange={(e) => setUpdateForm({ ...updateForm, official_source_url: e.target.value })}
                      className="w-full rounded-lg border border-slate-300 bg-white p-2 dark:border-slate-700 dark:bg-slate-800 text-slate-800 dark:text-slate-100"
                    />
                  </div>

                  <div>
                    <label className="block font-semibold text-slate-700 dark:text-slate-300 mb-1">
                      Amendment Description & Gazette Notification:
                    </label>
                    <textarea
                      required
                      rows={2}
                      value={updateForm.amendment_note}
                      onChange={(e) => setUpdateForm({ ...updateForm, amendment_note: e.target.value })}
                      placeholder="e.g. S.O. Notification regarding revised pecuniary thresholds."
                      className="w-full rounded-lg border border-slate-300 bg-white p-2 dark:border-slate-700 dark:bg-slate-800 text-slate-800 dark:text-slate-100"
                    />
                  </div>

                  {updateStatus && (
                    <p className="text-xs font-semibold text-teal-700 dark:text-teal-300">
                      {updateStatus}
                    </p>
                  )}

                  <div className="flex justify-end gap-2 pt-2">
                    <button
                      type="button"
                      onClick={() => setShowUpdateModal(false)}
                      className="rounded-xl border border-slate-200 px-4 py-2 font-semibold text-slate-600 hover:bg-slate-50 dark:border-slate-700 dark:text-slate-300"
                    >
                      Cancel
                    </button>
                    <button
                      type="submit"
                      className="rounded-xl bg-teal-600 px-4 py-2 font-semibold text-white hover:bg-teal-700"
                    >
                      Save Version & Reindex
                    </button>
                  </div>
                </form>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 3: BENCHMARK & COMPARISON */}
      {activeTab === 'benchmark' && (
        <div className="space-y-4">
          <div className="bg-slate-50 dark:bg-slate-800/80 p-4 rounded-2xl border border-slate-200 dark:border-slate-700 space-y-3">
            <div>
              <h2 className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                <Scale className="w-4 h-4 text-indigo-600" />
                Live Retrieval Comparison: TF-IDF vs Multilingual Dense Semantic vs Upgraded Hybrid + Reranker
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
                Directly compare results from baseline lexical TF-IDF matching against the upgraded hybrid engine.
              </p>
            </div>

            <div className="flex gap-2">
              <input
                value={compareQuery}
                onChange={(e) => setCompareQuery(e.target.value)}
                placeholder="Enter any legal question to compare retrieval engines..."
                className="flex-1 rounded-xl border border-slate-300 bg-white px-3 py-2 text-xs outline-none focus:border-teal-500 dark:border-slate-700 dark:bg-slate-900 text-slate-800 dark:text-slate-100"
              />
              <button
                onClick={handleRunComparison}
                disabled={comparing}
                className="rounded-xl bg-indigo-600 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
              >
                {comparing ? 'Benchmarking...' : 'Compare Engines'}
              </button>
            </div>
          </div>

          {compareResult && (
            <div className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {/* Column 1: Baseline TF-IDF */}
                <div className="rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900 space-y-3">
                  <div className="border-b border-slate-100 dark:border-slate-800 pb-2">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Baseline 1</span>
                    <h3 className="font-bold text-sm text-slate-900 dark:text-white">TF-IDF Keyword Only</h3>
                  </div>
                  <div className="space-y-2">
                    {compareResult.tfidf_results.map((r) => (
                      <div key={r.rank} className="p-2.5 rounded-lg bg-slate-50 dark:bg-slate-800/60 text-xs">
                        <div className="flex justify-between font-semibold text-slate-800 dark:text-slate-200">
                          <span>#{r.rank} {r.doc_id}</span>
                          <span className="font-mono text-slate-500">{r.score.toFixed(3)}</span>
                        </div>
                        <p className="text-[11px] text-slate-600 dark:text-slate-400 mt-0.5 line-clamp-1">{r.act_name}</p>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Column 2: Dense Semantic */}
                <div className="rounded-2xl border border-slate-200 bg-white p-4 dark:border-slate-800 dark:bg-slate-900 space-y-3">
                  <div className="border-b border-slate-100 dark:border-slate-800 pb-2">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Baseline 2</span>
                    <h3 className="font-bold text-sm text-slate-900 dark:text-white">Dense Multilingual Semantic</h3>
                  </div>
                  <div className="space-y-2">
                    {compareResult.semantic_results.map((r) => (
                      <div key={r.rank} className="p-2.5 rounded-lg bg-slate-50 dark:bg-slate-800/60 text-xs">
                        <div className="flex justify-between font-semibold text-slate-800 dark:text-slate-200">
                          <span>#{r.rank} {r.doc_id}</span>
                          <span className="font-mono text-slate-500">{r.score.toFixed(3)}</span>
                        </div>
                        <p className="text-[11px] text-slate-600 dark:text-slate-400 mt-0.5 line-clamp-1">{r.act_name}</p>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Column 3: Upgraded Hybrid + Reranker */}
                <div className="rounded-2xl border border-teal-300 bg-teal-50/40 p-4 dark:border-teal-800 dark:bg-teal-950/20 space-y-3 shadow-sm">
                  <div className="border-b border-teal-200 dark:border-teal-800 pb-2">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-teal-600 dark:text-teal-400">Recommended</span>
                    <h3 className="font-bold text-sm text-teal-950 dark:text-teal-100">Hybrid + Domain Reranker</h3>
                  </div>
                  <div className="space-y-2">
                    {compareResult.hybrid_results.map((r) => (
                      <div key={r.rank} className="p-2.5 rounded-lg bg-white dark:bg-slate-800 text-xs border border-teal-200 dark:border-teal-900">
                        <div className="flex justify-between font-semibold text-teal-900 dark:text-teal-200">
                          <span>#{r.rank} {r.doc_id}</span>
                          <span className="font-mono text-teal-600 dark:text-teal-400 font-bold">{r.score.toFixed(3)}</span>
                        </div>
                        <p className="text-[11px] text-slate-700 dark:text-slate-300 mt-0.5 font-medium line-clamp-1">{r.act_name}</p>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              <div className="p-3 bg-slate-50 dark:bg-slate-800 rounded-xl border border-slate-200 dark:border-slate-700 text-xs text-slate-600 dark:text-slate-300">
                <strong>Architectural Note:</strong> {compareResult.explanation}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
