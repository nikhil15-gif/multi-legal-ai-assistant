import React from 'react';
import { BookOpen, LockKeyhole, Scale, TriangleAlert } from 'lucide-react';
import { TRANSLATIONS } from '../services/i18n';

export default function AboutPage({ currentLang }) {
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;
  const cards = [
    { icon: BookOpen, title: t.aboutPurpose, text: t.aboutPurposeText, colour: 'text-teal-600 bg-teal-50 dark:bg-teal-950/40' },
    { icon: LockKeyhole, title: t.aboutPrivacy, text: t.aboutPrivacyText, colour: 'text-blue-600 bg-blue-50 dark:bg-blue-950/40' },
    { icon: TriangleAlert, title: t.aboutLimits, text: t.aboutLimitsText, colour: 'text-amber-600 bg-amber-50 dark:bg-amber-950/40' }
  ];

  return (
    <div className="page-enter mx-auto max-w-4xl space-y-6 py-7">
      <header className="rounded-2xl border border-amber-900/30 bg-slate-950 p-7 text-white sm:p-9 shadow-xl">
        <span className="inline-flex items-center gap-2 font-mono text-[11px] font-bold uppercase tracking-wider text-amber-300">
          <Scale className="h-4 w-4" />{t.tagline}
        </span>
        <h1 className="mt-3 font-serif text-3xl sm:text-4xl font-bold text-stone-100">{t.aboutTitle}</h1>
        <p className="mt-2 font-editorial italic text-base text-stone-300/90">{t.aboutSubtitle}</p>
      </header>
      <div className="grid gap-4 sm:grid-cols-3">
        {cards.map(({ icon: Icon, title, text, colour }) => (
          <article key={title} className="editorial-card rounded-xl border border-stone-200/90 bg-white p-6 shadow-sm dark:border-stone-800 dark:bg-slate-900/90">
            <span className={`inline-flex rounded-lg p-2.5 ${colour}`}><Icon className="h-5 w-5" /></span>
            <h2 className="mt-4 font-serif text-lg font-bold text-stone-900 dark:text-stone-100">{title}</h2>
            <p className="mt-2 text-xs leading-relaxed text-stone-600 dark:text-stone-300 font-sans">{text}</p>
          </article>
        ))}
      </div>
    </div>
  );
}
