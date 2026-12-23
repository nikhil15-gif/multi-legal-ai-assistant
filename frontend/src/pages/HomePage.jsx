import React from 'react';
import { ArrowRight, BookOpen, FileCheck2, FileText, Gavel, Landmark, MessageSquare, Mic, Scale, ShieldCheck, Sparkles } from 'lucide-react';
import { TRANSLATIONS } from '../services/i18n';
import ladyJusticeHero from '../assets/lady-justice-hero.webp';
import legalLibraryStillLife from '../assets/legal-library-still-life.webp';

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
    <div className="home-page max-w-6xl mx-auto py-4 sm:py-8 space-y-6 sm:space-y-10">
      {/* Editorial Broadside Headline */}
      <div className="border-b-2 border-stone-300/80 dark:border-stone-800 pb-3 flex flex-wrap items-end justify-between gap-3 font-mono text-xs">
        <div>
          <span className="font-bold text-amber-700 dark:text-amber-400 tracking-widest uppercase text-[10px]">
            THE CHRONICLE OF CITIZEN JURISPRUDENCE · EST. 2024
          </span>
          <h2 className="font-serif text-xl sm:text-3xl font-bold tracking-tight text-stone-900 dark:text-stone-100 mt-0.5">
            Sovereign Statutory Rights & Legal Awareness
          </h2>
        </div>
        <div className="text-right text-[11px] text-stone-500 dark:text-stone-400 font-mono hidden sm:block">
          <div>BHARATIYA NYAYA SANHITA CODEX</div>
          <div className="font-bold text-amber-600 dark:text-amber-400">PUBLISHED FOR ALL CITIZENS</div>
        </div>
      </div>

      <section className="hero-prism relative isolate min-h-[340px] sm:min-h-[440px] overflow-hidden rounded-2xl sm:rounded-3xl border border-amber-900/30 bg-slate-950 p-5 text-white shadow-2xl shadow-slate-900/40 sm:p-12">
        <img src={ladyJusticeHero} alt="" decoding="async" className="absolute inset-0 -z-20 h-full w-full object-cover object-center sm:object-right filter contrast-105" />
        <div className="absolute inset-0 -z-10 bg-gradient-to-r from-slate-950 via-slate-950/95 to-slate-950/20" />
        <div className="legal-orbit absolute -left-10 bottom-8 -z-10 h-32 w-32 rounded-full border border-amber-400/20" />
        <div className="absolute bottom-7 right-7 hidden rounded-xl border border-amber-300/30 bg-slate-950/60 px-4 py-2.5 text-xs text-white/90 backdrop-blur-md sm:block font-mono">
          <span className="font-bold text-amber-300">112</span> · {t.footerEmergency}
        </div>
        <div className="home-reveal relative max-w-xl">
          <div className="inline-flex items-center gap-2 rounded-md bg-amber-400/10 px-2.5 py-1 text-[11px] sm:text-xs font-mono font-semibold uppercase tracking-wider text-amber-200 border border-amber-400/30 backdrop-blur-sm">
            <ShieldCheck className="h-3.5 w-3.5 text-amber-400 shrink-0" /> {t.homeEyebrow}
          </div>
          <h1 className="mt-4 sm:mt-5 font-serif text-2xl font-bold leading-[1.15] tracking-tight sm:text-5xl text-stone-100 drop-shadow-sm">
            {t.homeTitle}
          </h1>
          <p className="mt-3 sm:mt-5 max-w-lg font-editorial italic text-sm sm:text-lg leading-relaxed text-stone-200/90">
            "{t.homeSubtitle}"
          </p>
          <div className="mt-6 sm:mt-8 flex flex-wrap gap-2.5 sm:gap-3.5">
            <button onClick={() => onNavigate('chat')} className="hero-cta inline-flex items-center gap-2.5 rounded-lg bg-gradient-to-r from-amber-300 via-amber-400 to-amber-500 px-6 py-3 text-xs uppercase tracking-wider font-bold text-slate-950 shadow-lg shadow-amber-500/20 transition hover:-translate-y-0.5 hover:from-amber-200 hover:to-amber-400 focus:outline-none">
              <MessageSquare className="h-4 w-4" />{t.startChatting}<ArrowRight className="h-3.5 w-3.5" />
            </button>
            <button onClick={() => onNavigate('document')} className="inline-flex items-center gap-2 rounded-lg border border-stone-200/30 bg-white/10 px-5 py-3 text-xs uppercase tracking-wider font-semibold text-white backdrop-blur-md transition hover:bg-white/20 focus:outline-none">
              <FileText className="h-4 w-4 text-amber-300" />{t.uploadDoc}
            </button>
          </div>
        </div>
        <div className="absolute bottom-5 left-7 right-7 hidden grid-cols-4 divide-x divide-white/10 rounded-xl border border-white/15 bg-slate-950/60 px-4 py-2.5 backdrop-blur-md sm:grid">
          <LegalMark icon={Landmark} label={t.navExplorer} />
          <LegalMark icon={Scale} label={t.disclaimerTitle} />
          <LegalMark icon={Gavel} label={t.navChat} />
          <LegalMark icon={FileCheck2} label={t.navDocument} />
        </div>
      </section>

      <section className="relative">
        <div className="flex items-center justify-between border-b border-stone-200 dark:border-stone-800 pb-2 mb-4">
          <div className="flex items-center gap-2">
            <span className="grid h-7 w-7 place-items-center rounded-lg bg-amber-100 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300 font-mono text-xs font-bold">
              §
            </span>
            <h2 className="font-serif text-xl sm:text-2xl font-bold text-stone-900 dark:text-stone-100">
              {t.homeHow}
            </h2>
          </div>
          <span className="font-mono text-[11px] uppercase tracking-wider text-stone-400 hidden sm:block">
            PROCEDURAL WORKFLOW
          </span>
        </div>
        <div className="mt-4 grid gap-4 sm:grid-cols-3">
          {steps.map(({ icon: Icon, title, text, action }, idx) => (
            <button key={title} onClick={action} className="editorial-card group rounded-xl border border-stone-200/80 bg-white p-5 text-left shadow-sm transition hover:-translate-y-1 hover:border-amber-400/60 dark:border-stone-800 dark:bg-slate-900/90 focus:outline-none">
              <div className="flex items-center justify-between">
                <span className="flex h-10 w-10 items-center justify-center rounded-lg bg-stone-100 text-stone-800 dark:bg-stone-800 dark:text-amber-300 border border-stone-200 dark:border-stone-700">
                  <Icon className="h-5 w-5" />
                </span>
                <span className="font-mono text-[10px] text-amber-600 dark:text-amber-400 font-bold tracking-widest uppercase">
                  DISPATCH 0{idx + 1}
                </span>
              </div>
              <h3 className="mt-4 font-serif text-base font-bold text-stone-900 dark:text-stone-100 group-hover:text-amber-700 dark:group-hover:text-amber-300 transition-colors">
                {title}
              </h3>
              <p className="mt-1.5 text-xs leading-relaxed text-stone-600 dark:text-stone-400 font-sans">
                {text}
              </p>
            </button>
          ))}
        </div>
      </section>

      <section className="editorial-card overflow-hidden rounded-2xl border border-stone-200/80 bg-white shadow-sm dark:border-stone-800 dark:bg-slate-900/90">
        <div className="grid md:grid-cols-[0.9fr_1.1fr]">
          <div className="relative min-h-[240px] overflow-hidden bg-slate-950">
            <img src={legalLibraryStillLife} alt="" loading="lazy" decoding="async" className="h-full w-full object-cover object-right filter brightness-95" />
            <div className="absolute inset-0 bg-gradient-to-r from-slate-950/20 to-transparent" />
          </div>
          <div className="p-6 sm:p-8 flex flex-col justify-between">
            <div>
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-stone-100 dark:border-stone-800 pb-3">
                <div>
                  <span className="font-mono text-[10px] text-amber-600 dark:text-amber-400 font-bold uppercase tracking-widest block">
                    STATUTORY INDEX
                  </span>
                  <h2 className="font-serif text-xl font-bold text-stone-900 dark:text-stone-100">
                    {t.homeTopics}
                  </h2>
                </div>
                <button onClick={() => onNavigate('knowledge')} className="inline-flex items-center gap-1.5 text-xs font-mono uppercase tracking-wider font-bold text-amber-700 hover:text-amber-800 dark:text-amber-300">
                  <BookOpen className="h-3.5 w-3.5" />{t.homeExplore}
                </button>
              </div>
              <div className="mt-4 flex flex-wrap gap-2">
                {topics.map(({ label, prompt }) => (
                  <button key={label} onClick={() => onStartChatWithPrompt(prompt)} className="rounded-md border border-stone-200 bg-stone-50/80 px-3.5 py-1.5 text-xs font-medium text-stone-700 transition hover:border-amber-400 hover:bg-amber-50/60 hover:text-amber-900 dark:border-stone-700 dark:bg-stone-800/80 dark:text-stone-300 dark:hover:border-amber-500">
                    {label}
                  </button>
                ))}
              </div>
            </div>
            <div className="mt-5 flex items-center gap-2 rounded-lg bg-stone-50 dark:bg-stone-800/60 px-3.5 py-2.5 text-xs text-stone-600 dark:text-stone-300 border border-stone-200/60 dark:border-stone-700/60 font-mono text-[11px]">
              <Mic className="h-3.5 w-3.5 text-amber-600 dark:text-amber-400" />
              <span>{t.homeVoice}: <strong>{t.voiceReady}</strong></span>
            </div>
          </div>
        </div>
      </section>

      <div className="border-t border-stone-200 dark:border-stone-800 pt-4 flex items-center justify-between text-[11px] text-stone-500 dark:text-stone-400 font-mono">
        <div className="flex items-center gap-1.5">
          <Scale className="h-3.5 w-3.5 text-amber-600 dark:text-amber-400" />
          <span>{t.disclaimerTitle} · BHARATIYA NYAYA SANHITA 2023 REFORM</span>
        </div>
        <span className="hidden sm:inline">CITIZEN LEGAL ASSISTANT v1.0</span>
      </div>
    </div>
  );
}

function LegalMark({ icon: Icon, label }) {
  return <div className="legal-mark flex items-center justify-center gap-2 px-3 text-[11px] font-semibold text-slate-100"><Icon className="h-4 w-4 text-amber-300" /><span className="truncate">{label}</span></div>;
}
