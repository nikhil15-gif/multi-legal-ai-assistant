import React, { useState } from 'react';
import { ExternalLink, CheckCircle2, ChevronDown, ChevronUp, FileBadge2, Calendar, MapPin, AlertCircle } from 'lucide-react';
import { TRANSLATIONS } from '../services/i18n';

export default function SourceCard({ citation, currentLang }) {
  const [expanded, setExpanded] = useState(false);
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;

  const isPreTransition = citation.temporal_validity && citation.temporal_validity.toLowerCase().includes('pre-');

  return (
    <div className="bg-slate-50 dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700/80 rounded-xl p-3.5 shadow-sm hover:border-teal-500/50 transition">
      <div className="flex flex-wrap items-start justify-between gap-1.5">
        <div className="flex items-center space-x-2 flex-wrap gap-1">
          <FileBadge2 className="w-4 h-4 text-teal-600 dark:text-teal-400 flex-shrink-0" />
          <span className="text-xs font-semibold px-2 py-0.5 rounded-full bg-teal-100 dark:bg-teal-950/60 text-teal-800 dark:text-teal-300 border border-teal-200 dark:border-teal-800">
            {citation.act_name}
          </span>
          <span className="text-xs font-bold text-slate-700 dark:text-slate-300">
            {citation.section_number}
          </span>
          {citation.statute_version && (
            <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-200 dark:bg-slate-700 text-slate-700 dark:text-slate-300 font-mono">
              v{citation.statute_version}
            </span>
          )}
        </div>
        
        <span className="inline-flex items-center text-[10px] font-medium text-emerald-700 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 px-1.5 py-0.5 rounded">
          <CheckCircle2 className="w-3 h-3 mr-1" />
          {t.officialSource}
        </span>
      </div>

      <h5 className="text-xs font-semibold text-slate-800 dark:text-slate-200 mt-2">
        {citation.provision_title}
      </h5>

      {/* Date & Jurisdiction Badges */}
      <div className="mt-2 flex flex-wrap gap-1.5 text-[11px]">
        {citation.effective_date && (
          <span className="inline-flex items-center gap-1 text-slate-600 dark:text-slate-400 bg-slate-100 dark:bg-slate-900/60 px-2 py-0.5 rounded border border-slate-200 dark:border-slate-800">
            <Calendar className="w-3 h-3 text-teal-600 dark:text-teal-400" />
            <span>Effective: {citation.effective_date}</span>
          </span>
        )}
        {citation.jurisdiction_match && (
          <span className="inline-flex items-center gap-1 text-slate-600 dark:text-slate-400 bg-slate-100 dark:bg-slate-900/60 px-2 py-0.5 rounded border border-slate-200 dark:border-slate-800">
            <MapPin className="w-3 h-3 text-indigo-600 dark:text-indigo-400" />
            <span>{citation.jurisdiction_match}</span>
          </span>
        )}
        {citation.temporal_validity && (
          <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded border ${
            isPreTransition
              ? 'bg-amber-50 dark:bg-amber-950/50 text-amber-700 dark:text-amber-300 border-amber-200 dark:border-amber-800'
              : 'bg-teal-50 dark:bg-teal-950/50 text-teal-700 dark:text-teal-300 border-teal-200 dark:border-teal-800'
          }`}>
            <AlertCircle className="w-3 h-3" />
            <span>{citation.temporal_validity}</span>
          </span>
        )}
      </div>

      {/* Applicability note */}
      {citation.applicability && (
        <div className="mt-2 text-[11px] text-slate-600 dark:text-slate-300 bg-blue-50/50 dark:bg-blue-950/30 p-2 rounded-lg border border-blue-100 dark:border-blue-900/40">
          <strong className="text-blue-800 dark:text-blue-300 font-semibold">Scope of Application:</strong> {citation.applicability}
        </div>
      )}

      {expanded && (
        <div className="mt-2.5 pt-2 border-t border-slate-200 dark:border-slate-700 text-xs text-slate-600 dark:text-slate-400 space-y-2">
          <p className="italic bg-white dark:bg-slate-900/60 p-2.5 rounded-lg border border-slate-100 dark:border-slate-800">
            "{citation.relevant_text}"
          </p>
          <div className="flex items-center justify-between text-[11px] text-slate-500">
            <span>{t.officialSource}: {citation.official_source_name}</span>
          </div>
        </div>
      )}

      <div className="mt-3 flex items-center justify-between text-xs">
        <button
          onClick={() => setExpanded(!expanded)}
          className="text-teal-600 dark:text-teal-400 hover:text-teal-700 flex items-center space-x-1 font-medium"
        >
          <span>{expanded ? t.close : t.readMore}</span>
          {expanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
        </button>

        {citation.official_source_url && (
          <a
            href={citation.official_source_url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center space-x-1 text-slate-500 hover:text-teal-600 dark:hover:text-teal-400"
          >
            <span>{t.officialSource}</span>
            <ExternalLink className="w-3 h-3" />
          </a>
        )}
      </div>
    </div>
  );
}
