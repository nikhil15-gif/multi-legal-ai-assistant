import React, { useState } from 'react';
import { ExternalLink, CheckCircle2, ChevronDown, ChevronUp, FileBadge2, Calendar, MapPin, AlertCircle } from 'lucide-react';
import { TRANSLATIONS } from '../services/i18n';

export default function SourceCard({ citation, currentLang }) {
  const [expanded, setExpanded] = useState(false);
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;

  const isPreTransition = citation.temporal_validity && citation.temporal_validity.toLowerCase().includes('pre-');

  return (
    <div className="editorial-card bg-stone-50/60 dark:bg-slate-900/80 border border-stone-200/90 dark:border-stone-800 rounded-xl p-3.5 sm:p-4 shadow-2xs hover:border-amber-400/60 transition min-w-0 break-words">
      <div className="flex flex-wrap items-start justify-between gap-1.5">
        <div className="flex items-center flex-wrap gap-1.5 min-w-0 max-w-full">
          <FileBadge2 className="w-4 h-4 text-amber-600 dark:text-amber-400 flex-shrink-0" />
          <span className="text-[11px] sm:text-xs font-mono font-bold px-2 py-0.5 rounded border border-amber-300/60 bg-amber-100/60 dark:bg-amber-950/60 text-amber-900 dark:text-amber-300 uppercase tracking-wide max-w-full whitespace-normal break-words">
            {citation.act_name}
          </span>
          <span className="text-xs font-mono font-bold text-stone-800 dark:text-stone-200">
            {citation.section_number}
          </span>
          {citation.statute_version && (
            <span className="text-[10px] px-1.5 py-0.5 rounded bg-stone-200/80 dark:bg-stone-800 text-stone-700 dark:text-stone-300 font-mono">
              v{citation.statute_version}
            </span>
          )}
        </div>
        
        <span className="editorial-stamp inline-flex items-center text-[9px] text-emerald-800 dark:text-emerald-400 bg-emerald-50/80 dark:bg-emerald-950/60 border border-emerald-600/30 px-2 py-0.5 rounded-xs font-mono">
          <CheckCircle2 className="w-2.5 h-2.5 mr-1" />
          {t.officialSource}
        </span>
      </div>

      <h5 className="font-serif text-sm font-bold text-stone-900 dark:text-stone-100 mt-2">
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
