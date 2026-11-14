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
      <header className="rounded-3xl bg-slate-900 p-7 text-white sm:p-9">
        <span className="inline-flex items-center gap-2 text-xs font-semibold text-teal-300"><Scale className="h-4 w-4" />{t.tagline}</span>
        <h1 className="mt-3 text-3xl font-extrabold">{t.aboutTitle}</h1>
        <p className="mt-2 text-sm text-slate-300">{t.aboutSubtitle}</p>
      </header>
      <div className="grid gap-4 sm:grid-cols-3">
        {cards.map(({ icon: Icon, title, text, colour }) => (
          <article key={title} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
            <span className={`inline-flex rounded-xl p-2.5 ${colour}`}><Icon className="h-5 w-5" /></span>
            <h2 className="mt-4 font-bold text-slate-900 dark:text-white">{title}</h2>
            <p className="mt-2 text-sm leading-6 text-slate-600 dark:text-slate-300">{text}</p>
          </article>
        ))}
      </div>
    </div>
  );
}
