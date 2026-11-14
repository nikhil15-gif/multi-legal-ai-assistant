import React from 'react';
import { ArrowRight, BookOpen, FileCheck2, FileText, Gavel, Landmark, MessageSquare, Mic, Scale, ShieldCheck, Sparkles } from 'lucide-react';
import { TRANSLATIONS } from '../services/i18n';
import ladyJusticeHero from '../assets/lady-justice-hero.png';
import legalLibraryStillLife from '../assets/legal-library-still-life.png';

export default function HomePage({ onNavigate, currentLang, onStartChatWithPrompt }) {
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;
  const topics = [
    { label: t.topicConsumer, prompt: t.promptConsumer },
    { label: t.topicWork, prompt: t.promptWork },
    { label: t.topicProperty, prompt: t.promptProperty },
    { label: t.topicSafety, prompt: t.promptSafety }
  ];
  const steps = [
    { icon: MessageSquare, title: t.homeStepAsk, text: t.homeStepAskText, action: () => onNavigate('chat') },
    { icon: BookOpen, title: t.homeStepExplore, text: t.homeStepExploreText, action: () => onNavigate('knowledge') },
    { icon: FileText, title: t.homeStepDocument, text: t.homeStepDocumentText, action: () => onNavigate('document') }
  ];

  return (
    <div className="home-page max-w-6xl mx-auto py-7 sm:py-10 space-y-10">
      <section className="hero-prism relative isolate min-h-[455px] overflow-hidden rounded-[2rem] bg-slate-950 p-7 text-white shadow-2xl shadow-slate-900/20 sm:p-12">
        <img src={ladyJusticeHero} alt="" className="absolute inset-0 -z-20 h-full w-full object-cover object-center sm:object-right" />
        <div className="absolute inset-0 -z-10 bg-gradient-to-r from-slate-950 via-slate-950/95 to-slate-950/15" />
        <div className="legal-orbit absolute -left-10 bottom-8 -z-10 h-32 w-32 rounded-full border border-amber-300/25" />
        <div className="absolute bottom-7 right-7 hidden rounded-2xl border border-amber-200/20 bg-slate-950/45 px-4 py-3 text-xs text-white/80 backdrop-blur-md sm:block"><span className="font-bold text-amber-200">112</span> · {t.footerEmergency}</div>
        <div className="home-reveal relative max-w-xl">
          <div className="inline-flex items-center gap-2 rounded-full bg-amber-200/10 px-3 py-1.5 text-xs font-semibold text-amber-100 ring-1 ring-amber-200/30 backdrop-blur-sm">
            <ShieldCheck className="h-4 w-4" /> {t.homeEyebrow}
          </div>
          <h1 className="mt-5 text-3xl font-extrabold leading-[1.08] tracking-tight sm:text-5xl">{t.homeTitle}</h1>
          <p className="mt-5 max-w-lg text-sm leading-6 text-slate-200 sm:text-base">{t.homeSubtitle}</p>
          <div className="mt-7 flex flex-wrap gap-3">
            <button onClick={() => onNavigate('chat')} className="hero-cta inline-flex items-center gap-2 rounded-xl bg-amber-300 px-5 py-3 text-sm font-bold text-slate-950 shadow-lg shadow-amber-400/20 transition hover:-translate-y-0.5 hover:bg-amber-200 focus:outline-none focus:ring-4 focus:ring-amber-300/30">
              <MessageSquare className="h-4 w-4" />{t.startChatting}<ArrowRight className="h-4 w-4" />
            </button>
            <button onClick={() => onNavigate('document')} className="inline-flex items-center gap-2 rounded-xl border border-white/25 bg-white/10 px-5 py-3 text-sm font-semibold text-white backdrop-blur-sm transition hover:bg-white/20 focus:outline-none focus:ring-4 focus:ring-slate-500/30">
              <FileText className="h-4 w-4" />{t.uploadDoc}
            </button>
          </div>
        </div>
        <div className="absolute bottom-6 left-7 right-7 hidden grid-cols-4 divide-x divide-white/15 rounded-2xl border border-white/10 bg-slate-950/45 px-3 py-2.5 backdrop-blur-md sm:grid">
          <LegalMark icon={Landmark} label={t.navExplorer} />
          <LegalMark icon={Scale} label={t.disclaimerTitle} />
          <LegalMark icon={Gavel} label={t.navChat} />
          <LegalMark icon={FileCheck2} label={t.navDocument} />
        </div>
      </section>

      <section className="relative">
        <div className="flex items-center gap-2"><span className="grid h-8 w-8 place-items-center rounded-xl bg-orange-50 text-orange-600 dark:bg-orange-950/40"><Sparkles className="h-4 w-4" /></span><h2 className="text-xl font-bold text-slate-900 dark:text-white">{t.homeHow}</h2></div>
        <div className="mt-4 grid gap-3 sm:grid-cols-3">
          {steps.map(({ icon: Icon, title, text, action }) => (
            <button key={title} onClick={action} className="action-tile group rounded-2xl border border-slate-200 bg-white p-5 text-left shadow-sm transition hover:-translate-y-1 hover:border-teal-300 hover:shadow-xl hover:shadow-teal-950/5 dark:border-slate-800 dark:bg-slate-900 dark:hover:border-teal-800 focus:outline-none focus:ring-4 focus:ring-teal-100 dark:focus:ring-teal-950">
              <span className="flex h-11 w-11 items-center justify-center rounded-xl bg-gradient-to-br from-teal-50 to-cyan-100 text-teal-700 dark:from-teal-950/80 dark:to-slate-800 dark:text-teal-300"><Icon className="h-5 w-5" /></span>
              <h3 className="mt-4 font-bold text-slate-900 dark:text-white">{title}</h3>
              <p className="mt-1 text-sm leading-5 text-slate-500 dark:text-slate-400">{text}</p>
            </button>
          ))}
        </div>
      </section>

      <section className="legal-library-card overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="grid md:grid-cols-[0.95fr_1.05fr]">
          <div className="relative min-h-[250px] overflow-hidden bg-slate-950"><img src={legalLibraryStillLife} alt="" className="h-full w-full object-cover object-right" /><div className="absolute inset-0 bg-gradient-to-r from-slate-950/10 to-transparent" /></div>
          <div className="p-5 sm:p-7">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="font-bold text-slate-900 dark:text-white">{t.homeTopics}</h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{t.homeTopicHint}</p>
          </div>
          <button onClick={() => onNavigate('knowledge')} className="inline-flex items-center gap-1 text-sm font-semibold text-teal-700 hover:text-teal-800 dark:text-teal-300"><BookOpen className="h-4 w-4" />{t.homeExplore}</button>
        </div>
        <div className="mt-4 flex flex-wrap gap-2">
          {topics.map(({ label, prompt }) => (
            <button key={label} onClick={() => onStartChatWithPrompt(prompt)} className="rounded-full border border-slate-200 bg-slate-50 px-4 py-2 text-sm font-medium text-slate-700 transition hover:border-teal-300 hover:bg-teal-50 hover:text-teal-800 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200 dark:hover:border-teal-700 dark:hover:bg-teal-950/40">
              {label}
            </button>
          ))}
        </div>
        <div className="mt-5 flex items-center gap-2 rounded-xl bg-slate-50 px-4 py-3 text-xs text-slate-600 dark:bg-slate-800/70 dark:text-slate-300"><Mic className="h-4 w-4 text-teal-600" />{t.homeVoice}: {t.voiceReady}</div>
          </div>
        </div>
      </section>

      <div className="flex items-center justify-center gap-2 text-xs text-slate-500 dark:text-slate-400"><Scale className="h-4 w-4 text-teal-600" />{t.disclaimerTitle}</div>
    </div>
  );
}

function LegalMark({ icon: Icon, label }) {
  return <div className="legal-mark flex items-center justify-center gap-2 px-3 text-[11px] font-semibold text-slate-100"><Icon className="h-4 w-4 text-amber-300" /><span className="truncate">{label}</span></div>;
}
