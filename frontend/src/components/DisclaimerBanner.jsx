import React, { useState } from 'react';
import { AlertTriangle, ChevronDown, ChevronUp, Scale, ShieldAlert } from 'lucide-react';
import { TRANSLATIONS } from '../services/i18n';

export default function DisclaimerBanner({ currentLang }) {
  const [expanded, setExpanded] = useState(false);
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;

  return (
    <aside className="border-b border-amber-900/15 dark:border-amber-500/20 bg-amber-50/70 dark:bg-amber-950/25 px-4 py-2 transition-all">
      <div className="max-w-7xl mx-auto flex items-start sm:items-center justify-between text-xs text-amber-950 dark:text-amber-200">
        <div className="flex items-start sm:items-center space-x-2.5">
          <div className="flex items-center gap-1.5 px-2 py-0.5 rounded border border-amber-600/30 bg-amber-100/60 dark:bg-amber-900/40 text-[10px] font-mono font-bold uppercase tracking-wider text-amber-900 dark:text-amber-300 flex-shrink-0 mt-0.5 sm:mt-0">
            <Scale className="w-3 h-3 text-amber-700 dark:text-amber-400" />
            <span>GAZETTE NOTICE</span>
          </div>
          <div className="font-editorial">
            <span className="font-semibold text-amber-900 dark:text-amber-100">{t.disclaimerTitle}: </span>
            <span className="italic">{t.disclaimerText}</span>
            {expanded && (
              <div className="mt-2 text-amber-900/90 dark:text-amber-300/90 leading-relaxed border-t border-amber-300/40 dark:border-amber-800/40 pt-2 space-y-1 font-sans text-[11px]">
                <p>• {t.disclaimerScope}</p>
                <p>• {t.disclaimerEmergency}</p>
                <p>• {t.disclaimerAid}</p>
              </div>
            )}
          </div>
        </div>
        <button
          onClick={() => setExpanded(!expanded)}
          className="ml-3 text-amber-800 dark:text-amber-300 hover:text-amber-950 flex items-center space-x-1 font-mono text-[11px] uppercase font-bold tracking-wider whitespace-nowrap focus:outline-none"
        >
          <span>{expanded ? t.disclaimerLess : t.disclaimerDetails}</span>
          {expanded ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
        </button>
      </div>
    </aside>
  );
}
