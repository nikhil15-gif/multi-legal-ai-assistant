import React, { useEffect, useRef, useState } from 'react';
import { AlertCircle, Eraser, Send, Sparkles, MapPin, Calendar, SlidersHorizontal, ChevronDown, ChevronUp, Globe } from 'lucide-react';
import ChatMessage from '../components/ChatMessage';
import EmergencyModal from '../components/EmergencyModal';
import VoiceInputButton from '../components/VoiceInputButton';
import { useSpeechRecognition } from '../hooks/useSpeechRecognition';
import { sendChatMessage } from '../services/api';
import { TRANSLATIONS } from '../services/i18n';

const INDIAN_STATES = [
  'National',
  'Karnataka',
  'Maharashtra',
  'Delhi',
  'Tamil Nadu',
  'Uttar Pradesh',
  'Telangana',
  'Kerala',
  'West Bengal',
  'Gujarat',
  'Rajasthan',
  'Madhya Pradesh',
  'Punjab',
  'Haryana',
  'Bihar',
  'Odisha',
  'Andhra Pradesh',
  'Assam'
];

const welcomeMessage = (t) => ({
  role: 'assistant',
  content: `**${t.welcome}**\n\n${t.welcomeHint}\n\n*💡 Tip: Use the **Case Jurisdiction & Incident Date** bar below to specify your state and incident date. This ensures the assistant accurately identifies whether older laws (IPC/CrPC) or modern codes (BNS/BNSS) apply.*`,
  language: null,
  timestamp: t.justNow
});

export default function ChatPage({ currentLang, setCurrentLang, initialPrompt, onClearInitialPrompt }) {
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;
  const [messages, setMessages] = useState(() => [welcomeMessage(TRANSLATIONS[localStorage.getItem('legalsaathi_lang')] || TRANSLATIONS.en)]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');
  const [emergency, setEmergency] = useState(null);

  // Jurisdiction & Temporal controls
  const [jurisdictionState, setJurisdictionState] = useState('National');
  const [incidentDate, setIncidentDate] = useState('');
  const [retrievalMode, setRetrievalMode] = useState('hybrid');
  const [aiProvider, setAiProvider] = useState('auto');
  const [showFilters, setShowFilters] = useState(false);

  const endRef = useRef(null);
  const speech = useSpeechRecognition(currentLang);

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: 'smooth', block: 'end' }); }, [messages, sending]);
  useEffect(() => {
    if (!initialPrompt) return;
    setInput(initialPrompt);
    onClearInitialPrompt?.();
  }, [initialPrompt, onClearInitialPrompt]);
  useEffect(() => {
    if (speech.transcript) setInput(speech.transcript);
  }, [speech.transcript]);
  useEffect(() => {
    if (messages.length === 1 && messages[0].role === 'assistant') setMessages([welcomeMessage(t)]);
  }, [currentLang]);

  const clearChat = () => {
    if (window.confirm(t.clearConfirm)) {
      setMessages([welcomeMessage(t)]);
      setError('');
      setEmergency(null);
    }
  };

  const submit = async (question = input) => {
    const query = question.trim();
    if (!query || sending) {
      if (!query) setError(t.emptyQuestion);
      return;
    }
    const userMessage = {
      role: 'user',
      content: query,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      jurisdictionState,
      incidentDate
    };
    const priorHistory = messages.filter((message) => message.role === 'user' || message.content).slice(-8).map(({ role, content }) => ({ role, content }));
    setMessages((previous) => [...previous, userMessage]);
    setInput('');
    setSending(true);
    setError('');
    try {
      const result = await sendChatMessage(
        query,
        currentLang,
        priorHistory,
        jurisdictionState,
        incidentDate || null,
        retrievalMode,
        aiProvider
      );
      const reply = {
        role: 'assistant',
        content: result.answer,
        language: result.language,
        modelUsed: result.model_used,
        aiProvider: result.ai_provider,
        latencySeconds: result.latency_seconds,
        cached: result.cached,
        cacheHitType: result.cache_hit_type,
        sources: result.sources || [],
        claimCitations: result.claim_citations || [],
        followUpQuestions: result.follow_up_questions || [],
        emergencyContact: result.emergency_contact || null,
        knowledgeCovered: result.knowledge_covered,
        temporalWarning: result.temporal_warning,
        retrievalModeUsed: result.retrieval_mode_used,
        timestamp: t.justNow
      };
      setMessages((previous) => {
        const updated = [...previous];
        if (result.native_script_query && result.native_script_query.trim() !== query.trim()) {
          const userIdx = updated.findIndex((m) => m === userMessage);
          if (userIdx !== -1) {
            updated[userIdx] = {
              ...updated[userIdx],
              content: result.native_script_query,
              originalRomanized: query
            };
          }
        }
        return [...updated, reply];
      });
      if (result.emergency_contact?.is_emergency) setEmergency(result.emergency_contact);
    } catch (requestError) {
      setError(requestError?.message || t.chatError);
    } finally {
      setSending(false);
    }
  };

  const voiceStatus = speech.isListening ? t.listening : speech.isTranscribing ? t.transcribing : t.voiceReady;

  return (
    <div className="page-enter mx-auto flex max-w-4xl flex-col py-3 sm:py-6">
      <header className="flex flex-col sm:flex-row sm:items-end justify-between gap-3 sm:gap-4 border-b border-stone-200 dark:border-stone-800 pb-4 sm:pb-5">
        <div>
          <span className="font-mono text-[10px] text-amber-600 dark:text-amber-400 font-bold tracking-widest uppercase block">
            STATUTORY INQUIRY DISPATCH · CITIZEN COUNSEL
          </span>
          <h1 className="text-2xl sm:text-3xl font-serif font-bold text-stone-900 dark:text-stone-100 mt-0.5">
            {t.chatTitle}
          </h1>
          <p className="mt-1 font-editorial italic text-sm text-stone-500 dark:text-stone-400">
            {t.chatSubtitle}
          </p>
        </div>
        <div className="flex items-center gap-2 flex-wrap sm:flex-nowrap shrink-0">
          {/* Quick Language Selector */}
          <div className="relative inline-flex items-center h-9 rounded-xl border border-stone-300 dark:border-stone-700 bg-stone-50 dark:bg-stone-850 shadow-2xs hover:border-amber-500/50 transition-all focus-within:ring-1 focus-within:ring-amber-500/30">
            <Globe className="h-3.5 w-3.5 text-amber-600 dark:text-amber-400 absolute left-2.5 pointer-events-none shrink-0" />
            <select
              value={currentLang}
              onChange={(e) => setCurrentLang?.(e.target.value)}
              className="appearance-none bg-transparent text-xs font-semibold text-stone-700 dark:text-stone-200 pl-8 pr-7 h-full focus:outline-none cursor-pointer tracking-wide"
              aria-label="Language"
            >
              <option value="auto" className="bg-slate-900 text-amber-300 font-bold">🌐 Auto-Detect</option>
              <option value="en" className="bg-slate-900 text-white">English</option>
              <option value="hi" className="bg-slate-900 text-white">हिन्दी</option>
              <option value="kn" className="bg-slate-900 text-white">ಕನ್ನಡ</option>
              <option value="ta" className="bg-slate-900 text-white">தமிழ்</option>
              <option value="te" className="bg-slate-900 text-white">తెలుగు</option>
              <option value="bn" className="bg-slate-900 text-white">বাংলা</option>
              <option value="mr" className="bg-slate-900 text-white">मराठी</option>
              <option value="gu" className="bg-slate-900 text-white">ગુજરાતી</option>
              <option value="ml" className="bg-slate-900 text-white">മലയാളം</option>
              <option value="pa" className="bg-slate-900 text-white">ਪੰਜਾਬੀ</option>
              <option value="or" className="bg-slate-900 text-white">ଓଡ଼ିଆ</option>
            </select>
            <ChevronDown className="h-3.5 w-3.5 text-stone-400 absolute right-2 pointer-events-none" />
          </div>
          <button
            onClick={() => setShowFilters(!showFilters)}
            className={`inline-flex items-center h-9 gap-1.5 rounded-xl border px-3 text-xs font-semibold transition ${
              showFilters || incidentDate || jurisdictionState !== 'National'
                ? 'bg-amber-50 border-amber-300 text-amber-800 dark:bg-amber-950/60 dark:border-amber-700 dark:text-amber-200'
                : 'border-stone-300 text-stone-700 hover:bg-stone-100 dark:border-stone-700 dark:text-stone-300 dark:hover:bg-stone-800'
            }`}
          >
            <SlidersHorizontal className="h-3.5 w-3.5" />
            <span>Case Context</span>
            {showFilters ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
          </button>
          <button
            onClick={clearChat}
            className="inline-flex items-center h-9 gap-1.5 rounded-xl border border-stone-300 px-3 text-xs font-semibold text-stone-700 transition hover:border-red-300 hover:bg-red-50 hover:text-red-700 dark:border-stone-700 dark:text-stone-300 dark:hover:border-red-900 dark:hover:bg-red-950/30"
          >
            <Eraser className="h-3.5 w-3.5" />
            <span>{t.clearChat}</span>
          </button>
        </div>
      </header>

      {/* Case Context Panel: Jurisdiction, Incident Date, and Retrieval Engine */}
      {showFilters && (
        <div className="mt-3 bg-slate-50 dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700 rounded-xl p-3.5 space-y-3 animate-fade-in text-xs">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 dark:border-slate-700 pb-2">
            <span className="font-bold text-slate-800 dark:text-slate-200 flex items-center gap-1.5">
              <MapPin className="w-3.5 h-3.5 text-teal-600 dark:text-teal-400" />
              Jurisdiction & Date Tracking Controls
            </span>
            <span className="text-[11px] text-slate-500">Determines applicable State laws & IPC vs BNS transition</span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            {/* State Selection */}
            <div>
              <label className="block text-[11px] font-semibold text-slate-700 dark:text-slate-300 mb-1">
                State / Union Territory:
              </label>
              <select
                value={jurisdictionState}
                onChange={(e) => setJurisdictionState(e.target.value)}
                className="w-full bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-600 rounded-lg px-2.5 py-1.5 text-slate-800 dark:text-slate-200 outline-none focus:border-teal-500"
              >
                {INDIAN_STATES.map((s) => (
                  <option key={s} value={s}>{s === 'National' ? 'National (All India)' : s}</option>
                ))}
              </select>
            </div>

            {/* Incident Date Picker */}
            <div>
              <label className="block text-[11px] font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Date of Incident:
              </label>
              <div className="relative">
                <input
                  type="date"
                  value={incidentDate}
                  onChange={(e) => setIncidentDate(e.target.value)}
                  className="w-full bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-600 rounded-lg px-2.5 py-1.5 text-slate-800 dark:text-slate-200 outline-none focus:border-teal-500"
                />
              </div>
              <span className="text-[10px] text-slate-500 mt-0.5 block">
                {incidentDate
                  ? (incidentDate < '2024-07-01' ? '⚠️ Pre-July 2024: Governed by IPC/CrPC' : '✅ Post-July 2024: Governed by BNS/BNSS')
                  : 'Optional (e.g. for IPC vs BNS distinction)'}
              </span>
            </div>

            {/* Retrieval Mode */}
            <div>
              <label className="block text-[11px] font-semibold text-slate-700 dark:text-slate-300 mb-1">
                Retrieval Engine:
              </label>
              <select
                value={retrievalMode}
                onChange={(e) => setRetrievalMode(e.target.value)}
                className="w-full bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-600 rounded-lg px-2.5 py-1.5 text-slate-800 dark:text-slate-200 outline-none focus:border-teal-500"
              >
                <option value="hybrid">Hybrid (Dense + TF-IDF + Reranker)</option>
                <option value="tfidf">Baseline TF-IDF Keyword Only</option>
                <option value="semantic">Dense Multilingual Semantic Only</option>
              </select>
            </div>

            {/* AI Provider */}
            <div>
              <label className="block text-[11px] font-semibold text-slate-700 dark:text-slate-300 mb-1">
                AI Provider:
              </label>
              <select
                value={aiProvider}
                onChange={(e) => setAiProvider(e.target.value)}
                className="w-full bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-600 rounded-lg px-2.5 py-1.5 text-slate-800 dark:text-slate-200 outline-none focus:border-teal-500"
              >
                <option value="auto">⚖️ Dual Equal (Fast Gemini + Local Fallback)</option>
                <option value="gemini">⚡ Google Gemini Flash (Ultra-Fast Cloud)</option>
                <option value="ollama">🦙 Ollama LLaMA 3.1 (100% Local & Private)</option>
              </select>
            </div>
          </div>
        </div>
      )}

      <div className="min-h-[220px] sm:min-h-[360px] space-y-1 py-4 sm:py-6">
        {messages.map((message, index) => (
          <ChatMessage
            key={`${message.role}-${index}-${message.content.slice(0, 18)}`}
            message={message}
            currentLang={currentLang}
            onSelectFollowUp={(question) => submit(question)}
          />
        ))}
        {sending && (
          <div className="flex items-center gap-2 pl-11 text-sm text-teal-700 dark:text-teal-300">
            <Sparkles className="h-4 w-4 animate-pulse" />
            {t.sending}
          </div>
        )}
        <div ref={endRef} />
      </div>

      {(error || speech.error) && (
        <div role="alert" className="mb-3 flex items-start justify-between gap-3 rounded-xl border border-amber-200 bg-amber-50 p-3 text-sm text-amber-900 dark:border-amber-900 dark:bg-amber-950/40 dark:text-amber-100">
          <span className="flex gap-2">
            <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
            {error || speech.error}
          </span>
          <button onClick={() => { setError(''); speech.clearError(); }} aria-label={t.close} className="font-bold">×</button>
        </div>
      )}

      <div className="sticky bottom-1.5 sm:bottom-3 rounded-2xl border border-teal-200 bg-white p-2 shadow-lg dark:border-teal-900 dark:bg-slate-900">
        <div className="flex items-end gap-2">
          <VoiceInputButton
            isStarting={speech.isStarting}
            isListening={speech.isListening}
            isTranscribing={speech.isTranscribing}
            isSupported={speech.isSupported}
            onToggle={speech.isListening ? speech.stopListening : speech.startListening}
            language={currentLang}
            t={t}
          />
          <textarea
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === 'Enter' && !event.shiftKey) {
                event.preventDefault();
                submit();
              }
            }}
            rows={2}
            disabled={sending}
            placeholder={t.chatPlaceholder}
            className="min-h-[48px] flex-1 resize-none bg-transparent px-2 py-2 text-sm text-slate-800 outline-none placeholder:text-slate-400 disabled:opacity-60 dark:text-slate-100"
          />
          <button
            onClick={() => submit()}
            disabled={sending || !input.trim()}
            aria-label={t.send}
            className="rounded-xl bg-teal-600 p-3 text-white transition hover:bg-teal-700 disabled:cursor-not-allowed disabled:opacity-45"
          >
            <Send className="h-5 w-5" />
          </button>
        </div>
        <p className="px-1 pt-1 text-center text-[11px] text-slate-500 dark:text-slate-400">
          {voiceStatus} {speech.isListening || speech.isTranscribing ? '' : `· ${t.voiceTip}`}
        </p>
      </div>
      <EmergencyModal emergencyData={emergency} onClose={() => setEmergency(null)} currentLang={currentLang} />
    </div>
  );
}
