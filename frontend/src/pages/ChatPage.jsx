import React, { useEffect, useRef, useState } from 'react';
import { AlertCircle, Eraser, Send, Sparkles, MapPin, Calendar, SlidersHorizontal, ChevronDown, ChevronUp } from 'lucide-react';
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

export default function ChatPage({ currentLang, initialPrompt, onClearInitialPrompt }) {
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
        retrievalMode
      );
      const reply = {
        role: 'assistant',
        content: result.answer,
        language: result.language,
        modelUsed: result.model_used,
        sources: result.sources || [],
        claimCitations: result.claim_citations || [],
        followUpQuestions: result.follow_up_questions || [],
        emergencyContact: result.emergency_contact || null,
        knowledgeCovered: result.knowledge_covered,
        temporalWarning: result.temporal_warning,
        retrievalModeUsed: result.retrieval_mode_used,
        timestamp: t.justNow
      };
      setMessages((previous) => [...previous, reply]);
      if (result.emergency_contact?.is_emergency) setEmergency(result.emergency_contact);
    } catch (requestError) {
      setError(requestError?.message || t.chatError);
    } finally {
      setSending(false);
    }
  };

  const voiceStatus = speech.isListening
    ? `${t.listening} (${speech.provider === 'fast-browser' ? '⚡ Fast Live' : speech.provider === 'groq' ? '🚀 Groq' : speech.provider === 'gemini' ? '☁️ Gemini' : '🖥️ Local'})`
    : speech.isTranscribing
    ? t.transcribing
    : t.voiceReady;

  return (
    <div className="page-enter mx-auto flex max-w-4xl flex-col py-6">
      <header className="flex flex-wrap items-start justify-between gap-3 border-b border-slate-200 pb-5 dark:border-slate-800">
        <div>
          <h1 className="text-2xl font-extrabold text-slate-900 dark:text-white">{t.chatTitle}</h1>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{t.chatSubtitle}</p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setShowFilters(!showFilters)}
            className={`inline-flex items-center gap-1.5 rounded-xl border px-3 py-2 text-xs font-semibold transition ${
              showFilters || incidentDate || jurisdictionState !== 'National'
                ? 'bg-teal-50 border-teal-300 text-teal-800 dark:bg-teal-950/60 dark:border-teal-700 dark:text-teal-200'
                : 'border-slate-200 text-slate-600 dark:border-slate-700 dark:text-slate-300'
            }`}
          >
            <SlidersHorizontal className="h-3.5 w-3.5" />
            <span>Case Context</span>
            {showFilters ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
          </button>
          <button
            onClick={clearChat}
            className="inline-flex items-center gap-2 rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-600 transition hover:border-red-200 hover:bg-red-50 hover:text-red-700 dark:border-slate-700 dark:text-slate-300 dark:hover:border-red-900 dark:hover:bg-red-950/30"
          >
            <Eraser className="h-3.5 w-3.5" />
            {t.clearChat}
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

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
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
          </div>
        </div>
      )}

      <div className="min-h-[360px] space-y-1 py-6">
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

      <div className="sticky bottom-3 rounded-2xl border border-teal-200 bg-white p-2 shadow-lg dark:border-teal-900 dark:bg-slate-900">
        <div className="flex items-center justify-between px-2 pb-1.5 mb-1 border-b border-slate-100 dark:border-slate-800 text-xs">
          <div className="flex items-center gap-1.5 overflow-x-auto py-0.5">
            <span className="text-[11px] font-semibold text-slate-400 dark:text-slate-500 whitespace-nowrap">Voice Mode:</span>
            {[
              { id: 'fast-browser', label: '⚡ Fast Live', title: 'Ultra-fast browser live dictation (~50ms latency, zero server delay)' },
              { id: 'gemini', label: '☁️ Gemini', title: 'Google Gemini multimodal cloud audio STT' },
              { id: 'local-whisper', label: '🖥️ Local Whisper', title: 'Offline local faster-whisper neural model' },
              { id: 'groq', label: '🚀 Groq Fast', title: 'Groq Cloud Whisper Large V3' }
            ].map((p) => (
              <button
                key={p.id}
                type="button"
                onClick={() => speech.setProvider(p.id)}
                title={p.title}
                className={`px-2 py-0.5 rounded-md text-[11px] font-semibold whitespace-nowrap transition ${
                  speech.provider === p.id
                    ? 'bg-teal-600 text-white shadow-xs'
                    : 'text-slate-500 hover:text-slate-800 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800'
                }`}
              >
                {p.label}
              </button>
            ))}
          </div>
          <span className="text-[10px] text-teal-600 dark:text-teal-400 font-medium hidden sm:inline">
            {speech.provider === 'fast-browser' ? '⚡ Real-time live dictation' : speech.provider === 'groq' ? '🚀 ~300ms cloud audio' : speech.provider === 'gemini' ? '☁️ Multimodal cloud AI' : '🖥️ Offline local neural model'}
          </span>
        </div>
        <div className="flex items-end gap-2">
          <VoiceInputButton
            isStarting={speech.isStarting}
            isListening={speech.isListening}
            isTranscribing={speech.isTranscribing}
            isSupported={speech.isSupported}
            onToggle={speech.isListening ? speech.stopListening : speech.startListening}
            language={currentLang}
            t={t}
            provider={speech.provider}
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
