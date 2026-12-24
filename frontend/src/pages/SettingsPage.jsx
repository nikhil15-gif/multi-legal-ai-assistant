import React, { useState, useEffect } from 'react';
import {
  CheckCircle2, Globe2, Moon, RefreshCw, Settings2, Sun, Volume2, Wifi, XCircle,
  Star, MessageSquare, Send, ThumbsUp, Filter, User, Calendar, MessageCircle,
  Database, Zap, Trash2, Cpu, Server, Smartphone
} from 'lucide-react';
import { TRANSLATIONS } from '../services/i18n';
import {
  submitFeedback,
  fetchFeedbackList,
  fetchFeedbackCategories,
  fetchCacheStats,
  clearCacheMemory,
  getStoredBackendUrl,
  setStoredBackendUrl,
  getApiBaseUrl,
  testBackendUrl,
  isNativeMobileApp,
  getStoredGeminiKey,
  setStoredGeminiKey,
  testDirectGeminiKey
} from '../services/api';

export default function SettingsPage({ currentLang, setCurrentLang, theme, toggleTheme, aiStatus, onRefreshAiStatus }) {
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;
  const [checking, setChecking] = useState(false);
  const [notice, setNotice] = useState(null);

  // Feedback Form State
  const [rating, setRating] = useState(5);
  const [hoverRating, setHoverRating] = useState(0);
  const [category, setCategory] = useState('General Feedback');
  const [comment, setComment] = useState('');
  const [userName, setUserName] = useState('');
  const [userEmail, setUserEmail] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [submitSuccess, setSubmitSuccess] = useState(false);
  const [submitError, setSubmitError] = useState(null);

  // Reviews Database State
  const [reviews, setReviews] = useState([]);
  const [stats, setStats] = useState(null);
  const [loadingReviews, setLoadingReviews] = useState(true);
  const [selectedFilter, setSelectedFilter] = useState('All');
  const [categories, setCategories] = useState([
    'General Feedback',
    'Legal Accuracy',
    'Speed & Latency',
    'Language Translation',
    'UI & Design',
    'Document Analysis'
  ]);

  // Cache Memory State
  const [cacheStats, setCacheStats] = useState(null);
  const [loadingCache, setLoadingCache] = useState(false);
  const [clearingCache, setClearingCache] = useState(false);
  const [cacheNotice, setCacheNotice] = useState(null);

  // Configurable Backend API Server URL (Local PC / Emulator / Cloud)
  const [serverUrlInput, setServerUrlInput] = useState(() => getStoredBackendUrl());
  const [activeApiBase, setActiveApiBase] = useState(() => getApiBaseUrl() || 'Standalone (On-Device)');
  const [testingServer, setTestingServer] = useState(false);
  const [serverStatusMsg, setServerStatusMsg] = useState(null);

  useEffect(() => {
    setActiveApiBase(getApiBaseUrl() || 'Standalone (On-Device)');
  }, [aiStatus]);

  // Optional Direct Mobile-Data Gemini API Key (Zero PC Needed)
  const [geminiKeyInput, setGeminiKeyInput] = useState(() => getStoredGeminiKey());
  const [testingGeminiKey, setTestingGeminiKey] = useState(false);
  const [geminiKeyStatusMsg, setGeminiKeyStatusMsg] = useState(null);

  const handleSaveGeminiKey = async (keyOverride = null) => {
    const rawKey = keyOverride !== null ? keyOverride : geminiKeyInput;
    if (keyOverride !== null) setGeminiKeyInput(keyOverride);
    setGeminiKeyStatusMsg(null);
    setTestingGeminiKey(true);
    try {
      const result = await testDirectGeminiKey(rawKey);
      if (result.cleared) {
        setGeminiKeyStatusMsg({ type: 'info', text: 'Cleared Gemini API Key (using On-Device / Backend mode).' });
      } else {
        setGeminiKeyStatusMsg({ type: 'success', text: `Verified! Direct mobile-data Gemini AI (${result.model}) is active.` });
      }
      await onRefreshAiStatus?.();
    } catch (err) {
      setGeminiKeyStatusMsg({ type: 'error', text: err.message });
    } finally {
      setTestingGeminiKey(false);
    }
  };

  const handleSaveServerUrl = async (urlOverride = null, shouldTest = true) => {
    const rawValue = urlOverride !== null ? urlOverride : serverUrlInput;
    if (urlOverride !== null) {
      setServerUrlInput(urlOverride);
    }
    setServerStatusMsg(null);

    if (shouldTest) {
      setTestingServer(true);
      try {
        const probe = await testBackendUrl(rawValue);
        setStoredBackendUrl(probe.cleanedOrigin);
        setServerUrlInput(probe.cleanedOrigin);
        setActiveApiBase(getApiBaseUrl() || 'Standalone (On-Device)');
        setServerStatusMsg({
          type: 'success',
          text: `Connected cleanly to ${probe.apiBase} (${probe.data?.knowledge_base_records ?? 0} statutes ready)`
        });
        await onRefreshAiStatus?.();
      } catch (err) {
        setServerStatusMsg({
          type: 'error',
          text: err.message
        });
      } finally {
        setTestingServer(false);
      }
    } else {
      const saved = setStoredBackendUrl(rawValue);
      setServerUrlInput(saved);
      setActiveApiBase(getApiBaseUrl() || 'Standalone (On-Device)');
      setServerStatusMsg({
        type: 'info',
        text: `Saved endpoint: ${getApiBaseUrl() || 'Standalone (On-Device)'}`
      });
      onRefreshAiStatus?.();
    }
  };

  const loadCacheStats = async () => {
    setLoadingCache(true);
    try {
      const data = await fetchCacheStats();
      setCacheStats(data);
    } catch (err) {
      console.warn('Could not load cache statistics:', err);
    } finally {
      setLoadingCache(false);
    }
  };

  const handleClearCache = async () => {
    if (!window.confirm('Are you sure you want to clear all cache memory (RAM + SQLite)?')) return;
    setClearingCache(true);
    try {
      await clearCacheMemory();
      setCacheNotice('Cache memory successfully purged.');
      await loadCacheStats();
      setTimeout(() => setCacheNotice(null), 3500);
    } catch (err) {
      setCacheNotice('Failed to clear cache: ' + err.message);
    } finally {
      setClearingCache(false);
    }
  };

  const refresh = async () => {
    setChecking(true);
    setNotice(null);
    try {
      await onRefreshAiStatus();
      setNotice('success');
    } catch {
      setNotice('error');
    } finally {
      setChecking(false);
    }
  };

  const isReady = Boolean(aiStatus?.is_ready);
  const isStandaloneMode = !getApiBaseUrl();
  const isOnDeviceEngine = aiStatus?.provider === 'on-device';

  // Load reviews and categories from backend SQLite database
  const loadReviews = async (filterCategory = selectedFilter) => {
    setLoadingReviews(true);
    try {
      const data = await fetchFeedbackList(25, 0, filterCategory === 'All' ? null : filterCategory);
      setReviews(data.items || []);
      setStats(data.stats || null);
    } catch (err) {
      console.warn('Could not load reviews database:', err);
    } finally {
      setLoadingReviews(false);
    }
  };

  useEffect(() => {
    if (!getApiBaseUrl()) {
      setLoadingReviews(false);
      return;
    }
    loadReviews(selectedFilter);
    loadCacheStats();
    fetchFeedbackCategories()
      .then(res => {
        if (res.categories && res.categories.length) {
          setCategories(res.categories);
        }
      })
      .catch(() => {});
  }, []);

  const handleFilterChange = (cat) => {
    setSelectedFilter(cat);
    loadReviews(cat);
  };

  const handleFeedbackSubmit = async (e) => {
    e.preventDefault();
    if (!comment.trim()) return;

    setSubmitting(true);
    setSubmitError(null);
    setSubmitSuccess(false);

    try {
      const payload = {
        rating: Number(rating),
        category,
        comment: comment.trim(),
        user_name: userName.trim() || null,
        user_email: userEmail.trim() || null,
        language: currentLang,
        provider_used: aiStatus?.active_provider || 'Dual Engine (Gemini / Ollama)'
      };

      await submitFeedback(payload);
      setSubmitSuccess(true);
      setComment('');
      setRating(5);
      // Reload reviews database to immediately display new entry
      loadReviews(selectedFilter);

      setTimeout(() => {
        setSubmitSuccess(false);
      }, 5000);
    } catch (err) {
      setSubmitError(err.message || t.feedbackError);
    } finally {
      setSubmitting(false);
    }
  };

  const renderStars = (count, interactive = false) => {
    return (
      <div className="flex items-center gap-1">
        {[1, 2, 3, 4, 5].map((star) => {
          const filled = interactive
            ? star <= (hoverRating || rating)
            : star <= count;
          return (
            <button
              key={star}
              type={interactive ? 'button' : undefined}
              disabled={!interactive}
              onClick={interactive ? () => setRating(star) : undefined}
              onMouseEnter={interactive ? () => setHoverRating(star) : undefined}
              onMouseLeave={interactive ? () => setHoverRating(0) : undefined}
              className={`${interactive ? 'cursor-pointer p-1 transition-transform hover:scale-110 focus:outline-none' : 'cursor-default'}`}
              aria-label={`${star} star`}
            >
              <Star
                className={`h-5 w-5 ${
                  filled
                    ? 'fill-amber-400 text-amber-400'
                    : 'text-slate-300 dark:text-slate-600'
                }`}
              />
            </button>
          );
        })}
      </div>
    );
  };

  return (
    <div className="page-enter mx-auto max-w-3xl space-y-5 py-7">
      <header>
        <h1 className="flex items-center gap-2 text-2xl font-extrabold text-slate-900 dark:text-white">
          <Settings2 className="h-6 w-6 text-teal-600" />
          {t.settingsTitle}
        </h1>
        <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{t.settingsSubtitle}</p>
      </header>

      {/* Language Selection */}
      <section className="rounded-2xl border border-stone-200 bg-white p-5 shadow-sm dark:border-stone-800 dark:bg-stone-900">
        <h2 className="flex items-center gap-2 font-bold text-stone-900 dark:text-white">
          <Globe2 className="h-5 w-5 text-amber-600 dark:text-amber-400" />
          {t.settingsLanguage}
        </h2>
        <div className="mt-4 grid grid-cols-2 sm:grid-cols-4 gap-2.5">
          {[
            ['auto', '🌐 Auto-Detect'],
            ['en', 'English'],
            ['hi', 'हिन्दी (Hindi)'],
            ['kn', 'ಕನ್ನಡ (Kannada)'],
            ['ta', 'தமிழ் (Tamil)'],
            ['te', 'తెలుగు (Telugu)'],
            ['bn', 'বাংলা (Bengali)'],
            ['mr', 'मराठी (Marathi)'],
            ['gu', 'ગુજરાતી (Gujarati)'],
            ['ml', 'മലയാളം (Malayalam)'],
            ['pa', 'ਪੰਜਾਬੀ (Punjabi)'],
            ['or', 'ଓଡ଼ିଆ (Odia)']
          ].map(([code, label]) => (
            <button
              key={code}
              onClick={() => setCurrentLang(code)}
              className={`rounded-xl border px-3.5 py-3 text-xs sm:text-sm font-semibold transition flex items-center justify-center text-center ${
                currentLang === code
                  ? 'border-amber-500 bg-amber-50 text-amber-900 dark:bg-amber-950/60 dark:text-amber-200 dark:border-amber-500 shadow-xs'
                  : 'border-stone-200 text-stone-700 hover:border-amber-300 dark:border-stone-800 dark:text-stone-300 dark:hover:border-stone-700 bg-stone-50/50 dark:bg-stone-900/50'
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </section>

      {/* Appearance / Theme */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2 className="font-bold text-slate-900 dark:text-white">{t.settingsTheme}</h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{t.settingsThemeText}</p>
          </div>
          <button
            onClick={toggleTheme}
            aria-label={t.themeToggle}
            className="rounded-xl bg-slate-100 p-3 text-slate-700 transition hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-200 dark:hover:bg-slate-700"
          >
            {theme === 'dark' ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
          </button>
        </div>
      </section>

      {/* Configurable Backend Server URL (Mobile & Cloud Switcher) */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white">
              <Server className="h-5 w-5 text-teal-600" />
              Backend API Endpoint (Mobile / Cloud Switcher)
            </h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
              Switch between your local PC over Wi-Fi, Android Emulator loopback, or a deployed Cloud FastAPI URL anytime.
            </p>
          </div>
          <span className="inline-flex items-center gap-1 rounded-lg bg-slate-100 px-2.5 py-1 text-xs font-mono text-slate-700 dark:bg-slate-800 dark:text-slate-300 break-all max-w-full">
            <Smartphone className="h-3.5 w-3.5 text-teal-600 shrink-0" />
            {activeApiBase}
          </span>
        </div>

        <div className="mt-4 flex flex-col sm:flex-row gap-2">
          <input
            type="text"
            value={serverUrlInput}
            onChange={(e) => setServerUrlInput(e.target.value)}
            placeholder={isNativeMobileApp() ? 'http://192.168.1.10:8000 or https://your-api.onrender.com' : 'Leave blank for /api proxy, or enter https://your-api.onrender.com'}
            className="min-w-0 flex-1 rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm font-mono text-slate-900 focus:border-teal-500 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-white"
          />
          <button
            type="button"
            onClick={() => handleSaveServerUrl(null, true)}
            disabled={testingServer}
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-teal-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-teal-700 disabled:opacity-60"
          >
            <RefreshCw className={`h-4 w-4 ${testingServer ? 'animate-spin' : ''}`} />
            {testingServer ? 'Testing...' : 'Test & Save'}
          </button>
          <button
            type="button"
            onClick={() => handleSaveServerUrl(null, false)}
            className="rounded-xl border border-slate-200 bg-white px-3.5 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
          >
            Save
          </button>
        </div>

        <div className="mt-3 flex flex-wrap items-center gap-2">
          <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">Quick Presets:</span>
          {!isNativeMobileApp() && (
            <button
              type="button"
              onClick={() => handleSaveServerUrl('', true)}
              className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300"
            >
              Web Proxy (/api)
            </button>
          )}
          <button
            type="button"
            onClick={() => handleSaveServerUrl('http://10.0.2.2:8000', false)}
            className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300"
          >
            Android Emulator (10.0.2.2:8000)
          </button>
          <button
            type="button"
            onClick={() => handleSaveServerUrl('http://10.71.142.225:8000', true)}
            className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-100 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300"
          >
            Local Wi-Fi PC (10.71.142.225:8000)
          </button>
          <button
            type="button"
            onClick={() => handleSaveServerUrl('', false)}
            className="rounded-xl border border-amber-200 bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-800 hover:bg-amber-100 dark:border-amber-900/50 dark:bg-amber-950/30 dark:text-amber-300"
          >
            Standalone (On-Device)
          </button>
        </div>

        {serverStatusMsg && (
          <div className={`mt-3 rounded-xl px-3.5 py-2 text-xs font-medium break-words ${
            serverStatusMsg.type === 'success'
              ? 'bg-emerald-50 text-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-200'
              : serverStatusMsg.type === 'error'
                ? 'bg-rose-50 text-rose-800 dark:bg-rose-950/40 dark:text-rose-200'
                : 'bg-sky-50 text-sky-800 dark:bg-sky-950/40 dark:text-sky-200'
          }`}>
            {serverStatusMsg.text}
          </div>
        )}
      </section>

      {/* Optional Direct Mobile-Data Gemini Key (Runs Cloud AI Over 4G/5G Without Any PC) */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-wrap items-start justify-between gap-2">
          <div>
            <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white">
              <Zap className="h-5 w-5 text-amber-500" />
              Direct Phone-Data AI Key (Optional Gemini Key)
            </h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
              For full 11-language Cloud AI, audio transcription, and PDF/image OCR directly over mobile data without a PC server. Stored only on your phone.
            </p>
          </div>
        </div>
        <div className="mt-4 flex flex-col sm:flex-row gap-2">
          <input
            type="password"
            value={geminiKeyInput}
            onChange={(e) => setGeminiKeyInput(e.target.value)}
            placeholder="Paste Gemini API key (AIza...)"
            className="min-w-0 flex-1 rounded-xl border border-slate-200 bg-slate-50 px-3.5 py-2.5 text-sm font-mono text-slate-900 focus:border-teal-500 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-white"
          />
          <button
            type="button"
            onClick={() => handleSaveGeminiKey(null)}
            disabled={testingGeminiKey}
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-amber-500 px-4 py-2.5 text-sm font-bold text-slate-950 transition hover:bg-amber-400 disabled:opacity-60"
          >
            <RefreshCw className={`h-4 w-4 ${testingGeminiKey ? 'animate-spin' : ''}`} />
            {testingGeminiKey ? 'Verifying...' : 'Verify & Save Key'}
          </button>
          {geminiKeyInput && (
            <button
              type="button"
              onClick={() => handleSaveGeminiKey('')}
              className="rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm font-semibold text-rose-700 dark:border-rose-900/50 dark:bg-rose-950/30 dark:text-rose-300"
            >
              Clear
            </button>
          )}
        </div>
        {geminiKeyStatusMsg && (
          <div className={`mt-3 rounded-xl px-3.5 py-2 text-xs font-medium break-words ${
            geminiKeyStatusMsg.type === 'success'
              ? 'bg-emerald-50 text-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-200'
              : geminiKeyStatusMsg.type === 'error'
                ? 'bg-rose-50 text-rose-800 dark:bg-rose-950/40 dark:text-rose-200'
                : 'bg-sky-50 text-sky-800 dark:bg-sky-950/40 dark:text-sky-200'
          }`}>
            {geminiKeyStatusMsg.text}
          </div>
        )}
      </section>

      {/* Connection Status: Dual AI Engines */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white">
              <Wifi className="h-5 w-5 text-teal-600" />
              {t.settingsStatus}
            </h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
              {isStandaloneMode
                ? 'Running on your phone (On-Device Laws, Android Voice & Optional Gemini Key)'
                : 'Coexisting Dual Engines: Google Gemini Flash (Cloud) & Local Ollama (Offline)'}
            </p>
          </div>
          <button
            onClick={refresh}
            disabled={checking}
            className="inline-flex items-center gap-2 rounded-xl border border-teal-200 bg-teal-50 px-3 py-2 text-sm font-semibold text-teal-800 transition hover:bg-teal-100 disabled:opacity-60 dark:border-teal-900 dark:bg-teal-950/40 dark:text-teal-200"
          >
            <RefreshCw className={`h-4 w-4 ${checking ? 'animate-spin' : ''}`} />
            {checking ? t.checking : t.settingsRefresh}
          </button>
        </div>

        {/* Dual AI Providers Status Cards */}
        <div className="mt-4 grid grid-cols-1 sm:grid-cols-2 gap-3">
          {/* Google Gemini Card */}
          <div className="rounded-xl border border-sky-200 bg-sky-50/50 p-4 dark:border-sky-900/60 dark:bg-sky-950/20">
            <div className="flex items-center justify-between gap-2">
              <span className="font-bold text-sky-900 dark:text-sky-200 flex items-center gap-1.5 text-sm">
                <span>⚡</span> Google Gemini Flash
              </span>
              <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full shrink-0 ${
                aiStatus?.gemini_reachable
                  ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300'
                  : isStandaloneMode
                    ? 'bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-300'
                    : 'bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300'
              }`}>
                {aiStatus?.gemini_reachable ? 'Active (Ready)' : (isStandaloneMode ? 'Optional Key' : 'Unavailable')}
              </span>
            </div>
            {isStandaloneMode && !aiStatus?.gemini_reachable ? (
              <p className="mt-2 text-xs text-slate-600 dark:text-slate-400">
                Add a free Gemini key above if you want 11-language Cloud AI &amp; PDF/photo OCR over mobile data.
              </p>
            ) : (
              <>
                <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">
                  Model: <span className="font-mono">{aiStatus?.gemini_model || 'gemini-3-flash-preview'}</span>
                </p>
                <div className="mt-2 text-[11px] text-sky-800 dark:text-sky-300 flex items-center gap-2">
                  <span>Latency: <strong>{aiStatus?.gemini_latency_ms ? `${aiStatus.gemini_latency_ms} ms` : 'Cloud'}</strong></span>
                  <span>·</span>
                  <span>Ultra-Fast Cloud Inference</span>
                </div>
              </>
            )}
          </div>

          {/* Local On-Device / Ollama Card */}
          <div className="rounded-xl border border-purple-200 bg-purple-50/50 p-4 dark:border-purple-900/60 dark:bg-purple-950/20">
            <div className="flex items-center justify-between gap-2">
              <span className="font-bold text-purple-900 dark:text-purple-200 flex items-center gap-1.5 text-sm">
                <span>{isOnDeviceEngine ? '⚖️' : '🦙'}</span> {isOnDeviceEngine ? 'On-Device Engine' : 'Local Ollama'}
              </span>
              <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full shrink-0 ${
                (isOnDeviceEngine || aiStatus?.ollama_reachable)
                  ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300'
                  : 'bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300'
              }`}>
                {(isOnDeviceEngine || aiStatus?.ollama_reachable) ? 'Active (Ready)' : 'Offline'}
              </span>
            </div>
            <p className="mt-1 text-xs text-slate-600 dark:text-slate-400">
              Model: <span className="font-mono">{aiStatus?.active_model || 'On-Device Legal Engine'}</span>
            </p>
            <div className="mt-2 text-[11px] text-purple-800 dark:text-purple-300 flex items-center gap-2">
              <span>{isOnDeviceEngine ? 'Mode: Bundled KB' : 'Port: 11434'}</span>
              <span>·</span>
              <span>{isOnDeviceEngine ? '19 Statutes · 20 Advocates' : '100% On-Device Privacy'}</span>
            </div>
          </div>
        </div>

        <div className={`mt-4 flex items-center gap-2.5 rounded-xl px-3.5 py-2.5 text-sm ${isReady ? 'bg-emerald-50 text-emerald-800 dark:bg-emerald-950/35 dark:text-emerald-200' : 'bg-amber-50 text-amber-900 dark:bg-amber-950/35 dark:text-amber-200'}`}>
          {isReady ? <CheckCircle2 className="h-4 w-4 shrink-0" /> : <XCircle className="h-4 w-4 shrink-0" />}
          <span>{isReady ? t.online : t.offline} · {aiStatus?.message || t.statusOffline}</span>
        </div>
        {notice === 'error' && <p className="mt-2 text-xs text-red-600 dark:text-red-300">{t.statusOffline}</p>}
      </section>

      {/* Cache Memory & Semantic Acceleration (visible when connected to a backend server) */}
      {!isStandaloneMode && (
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white">
              <Database className="h-5 w-5 text-teal-600" />
              Cache Memory & Semantic Acceleration
            </h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
              Dual-layer cache (In-Memory RAM + Persistent SQLite) with semantic similarity matching for instant ~1ms response recall.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={loadCacheStats}
              disabled={loadingCache}
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-semibold text-slate-700 transition hover:bg-slate-100 disabled:opacity-60 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${loadingCache ? 'animate-spin' : ''}`} />
              Refresh
            </button>
            <button
              onClick={handleClearCache}
              disabled={clearingCache}
              className="inline-flex items-center gap-1.5 rounded-xl border border-rose-200 bg-rose-50 px-3 py-2 text-xs font-semibold text-rose-700 transition hover:bg-rose-100 disabled:opacity-60 dark:border-rose-900/60 dark:bg-rose-950/40 dark:text-rose-300"
            >
              <Trash2 className="h-3.5 w-3.5" />
              {clearingCache ? 'Purging...' : 'Clear Cache'}
            </button>
          </div>
        </div>

        {cacheNotice && (
          <div className="mt-3 rounded-xl bg-teal-50 border border-teal-200 px-3 py-2 text-xs font-medium text-teal-800 dark:bg-teal-950/40 dark:border-teal-800 dark:text-teal-200">
            {cacheNotice}
          </div>
        )}

        {/* Stats Grid */}
        <div className="mt-4 grid grid-cols-2 sm:grid-cols-4 gap-3">
          <div className="rounded-xl border border-slate-200 bg-slate-50/60 p-3.5 dark:border-slate-800 dark:bg-slate-800/40">
            <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400 block">Total Cached</span>
            <div className="mt-1 flex items-baseline gap-1.5">
              <span className="text-xl font-extrabold text-slate-900 dark:text-white">
                {cacheStats?.total_cached_entries ?? 0}
              </span>
              <span className="text-[10px] text-slate-400">queries</span>
            </div>
            <span className="text-[10px] text-teal-600 dark:text-teal-400 font-medium">
              RAM: {cacheStats?.memory_cache_size ?? 0} active
            </span>
          </div>

          <div className="rounded-xl border border-emerald-200 bg-emerald-50/50 p-3.5 dark:border-emerald-900/50 dark:bg-emerald-950/20">
            <span className="text-[11px] font-medium text-emerald-800 dark:text-emerald-300 block">Total Cache Hits</span>
            <div className="mt-1 flex items-baseline gap-1.5">
              <span className="text-xl font-extrabold text-emerald-700 dark:text-emerald-300">
                {cacheStats?.total_hits ?? 0}
              </span>
              <span className="text-[10px] text-emerald-600 dark:text-emerald-400">
                ({cacheStats?.hit_ratio_percent ?? 0}%)
              </span>
            </div>
            <span className="text-[10px] text-emerald-700 dark:text-emerald-400 font-medium">
              ⚡ Exact: {cacheStats?.exact_hits ?? 0} | 🧠 Semantic: {cacheStats?.semantic_hits ?? 0}
            </span>
          </div>

          <div className="rounded-xl border border-amber-200 bg-amber-50/50 p-3.5 dark:border-amber-900/50 dark:bg-amber-950/20">
            <span className="text-[11px] font-medium text-amber-800 dark:text-amber-300 block">Cache Misses</span>
            <div className="mt-1 flex items-baseline gap-1.5">
              <span className="text-xl font-extrabold text-amber-700 dark:text-amber-300">
                {cacheStats?.misses ?? 0}
              </span>
              <span className="text-[10px] text-amber-600 dark:text-amber-400">queries</span>
            </div>
            <span className="text-[10px] text-amber-700 dark:text-amber-400 font-medium">
              Triggered AI inference
            </span>
          </div>

          <div className="rounded-xl border border-sky-200 bg-sky-50/50 p-3.5 dark:border-sky-900/50 dark:bg-sky-950/20">
            <span className="text-[11px] font-medium text-sky-800 dark:text-sky-300 block">Saved Latency</span>
            <div className="mt-1 flex items-baseline gap-1.5">
              <span className="text-xl font-extrabold text-sky-700 dark:text-sky-300">
                {cacheStats?.saved_latency_seconds ?? 0}s
              </span>
              <span className="text-[10px] text-sky-600 dark:text-sky-400">computed</span>
            </div>
            <span className="text-[10px] text-sky-700 dark:text-sky-400 font-medium">
              ~1ms cache response
            </span>
          </div>
        </div>

        <div className="mt-3 flex items-center justify-between text-xs text-slate-500 dark:text-slate-400 pt-2 border-t border-slate-100 dark:border-slate-800">
          <div className="flex items-center gap-1.5">
            <Zap className="h-3.5 w-3.5 text-amber-500" />
            <span>Semantic Similarity Threshold: <strong>≥ 82%</strong> (Token Jaccard + SequenceMatcher)</span>
          </div>
          <span className="font-mono text-[10px] opacity-75">SQLite: response_cache.db</span>
        </div>
      </section>
      )}

      {/* Voice Transcription Status */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white">
          <Volume2 className="h-5 w-5 text-teal-600" />
          {t.speech}
        </h2>
        <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
          {aiStatus?.speech_message || (aiStatus?.speech_ready ? t.speechReady : t.speechNeedsKey)}
        </p>
      </section>

      {/* Submit Feedback & Review Section (visible when connected to backend DB) */}
      {!isStandaloneMode && (
      <>
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex items-start justify-between gap-4">
          <div>
            <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white">
              <MessageSquare className="h-5 w-5 text-teal-600" />
              {t.feedbackTitle}
            </h2>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">
              {t.feedbackSubtitle}
            </p>
          </div>
          <span className="rounded-lg bg-teal-50 px-2.5 py-1 text-xs font-semibold text-teal-700 dark:bg-teal-950/60 dark:text-teal-300">
            Stored in SQLite DB
          </span>
        </div>

        <form onSubmit={handleFeedbackSubmit} className="mt-5 space-y-4">
          {/* Rating & Category in 2 columns */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                {t.feedbackRating} *
              </label>
              <div className="mt-2 flex items-center gap-3">
                {renderStars(rating, true)}
                <span className="text-xs font-medium text-slate-500 dark:text-slate-400">
                  {rating === 5 ? '5/5 Excellent' : `${rating}/5 Stars`}
                </span>
              </div>
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                {t.feedbackCategory}
              </label>
              <select
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                className="mt-2 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm focus:border-teal-500 focus:outline-none focus:ring-1 focus:ring-teal-500 dark:border-slate-700 dark:bg-slate-800 dark:text-white"
              >
                {categories.map((cat) => (
                  <option key={cat} value={cat}>
                    {cat}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Comment Textarea */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
              {t.feedbackComment} *
            </label>
            <textarea
              rows={3}
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              required
              placeholder={t.feedbackCommentPlaceholder}
              className="mt-2 w-full rounded-xl border border-slate-200 bg-white p-3 text-sm text-slate-900 shadow-sm focus:border-teal-500 focus:outline-none focus:ring-1 focus:ring-teal-500 dark:border-slate-700 dark:bg-slate-800 dark:text-white"
            />
          </div>

          {/* Optional Name & Email */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                {t.feedbackName}
              </label>
              <input
                type="text"
                value={userName}
                onChange={(e) => setUserName(e.target.value)}
                placeholder="e.g. Ramesh Kumar"
                className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm focus:border-teal-500 focus:outline-none focus:ring-1 focus:ring-teal-500 dark:border-slate-700 dark:bg-slate-800 dark:text-white"
              />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                {t.feedbackEmail}
              </label>
              <input
                type="email"
                value={userEmail}
                onChange={(e) => setUserEmail(e.target.value)}
                placeholder="e.g. citizen@example.in"
                className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-900 shadow-sm focus:border-teal-500 focus:outline-none focus:ring-1 focus:ring-teal-500 dark:border-slate-700 dark:bg-slate-800 dark:text-white"
              />
            </div>
          </div>

          {/* Success / Error Message alerts */}
          {submitSuccess && (
            <div className="flex items-center gap-2 rounded-xl bg-emerald-50 px-3.5 py-2.5 text-sm text-emerald-800 dark:bg-emerald-950/40 dark:text-emerald-200">
              <CheckCircle2 className="h-4 w-4 shrink-0 text-emerald-600" />
              <span>{t.feedbackSuccess}</span>
            </div>
          )}
          {submitError && (
            <div className="flex items-center gap-2 rounded-xl bg-red-50 px-3.5 py-2.5 text-sm text-red-800 dark:bg-red-950/40 dark:text-red-200">
              <XCircle className="h-4 w-4 shrink-0 text-red-600" />
              <span>{submitError}</span>
            </div>
          )}

          {/* Submit button */}
          <div className="flex justify-end pt-1">
            <button
              type="submit"
              disabled={submitting || !comment.trim()}
              className="inline-flex items-center gap-2 rounded-xl bg-teal-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-teal-700 disabled:opacity-50 dark:bg-teal-500 dark:hover:bg-teal-600"
            >
              {submitting ? (
                <>
                  <RefreshCw className="h-4 w-4 animate-spin" />
                  {t.feedbackSubmitting}
                </>
              ) : (
                <>
                  <Send className="h-4 w-4" />
                  {t.feedbackSubmit}
                </>
              )}
            </button>
          </div>
        </form>
      </section>

      {/* Community Reviews & Database Display Section */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4 dark:border-slate-800">
          <div>
            <h2 className="flex items-center gap-2 font-bold text-slate-900 dark:text-white">
              <ThumbsUp className="h-5 w-5 text-amber-500" />
              {t.feedbackStatsTitle}
            </h2>
            <p className="mt-0.5 text-xs text-slate-500 dark:text-slate-400">
              Persistent feedback stored in <code className="font-mono text-slate-700 dark:text-slate-300">backend/data/feedback.db</code>
            </p>
          </div>

          {stats && (
            <div className="flex items-center gap-4">
              <div className="text-right">
                <div className="flex items-center gap-1.5 font-extrabold text-lg text-slate-900 dark:text-white">
                  <Star className="h-5 w-5 fill-amber-400 text-amber-400" />
                  <span>{stats.avg_rating ? stats.avg_rating.toFixed(1) : '5.0'}</span>
                  <span className="text-xs font-normal text-slate-400">/ 5.0</span>
                </div>
                <div className="text-[11px] text-slate-500 dark:text-slate-400">
                  {stats.total_reviews} {t.feedbackTotalReviews}
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Category Filters */}
        <div className="mt-4 flex flex-wrap items-center gap-2">
          <span className="flex items-center gap-1 text-xs font-semibold text-slate-500 dark:text-slate-400">
            <Filter className="h-3.5 w-3.5" />
          </span>
          <button
            onClick={() => handleFilterChange('All')}
            className={`rounded-lg px-2.5 py-1 text-xs font-medium transition ${
              selectedFilter === 'All'
                ? 'bg-teal-600 text-white'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300'
            }`}
          >
            {t.feedbackFilterAll}
          </button>
          {categories.map((cat) => (
            <button
              key={cat}
              onClick={() => handleFilterChange(cat)}
              className={`rounded-lg px-2.5 py-1 text-xs font-medium transition ${
                selectedFilter === cat
                  ? 'bg-teal-600 text-white'
                  : 'bg-slate-100 text-slate-600 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        {/* Reviews List */}
        <div className="mt-4 space-y-3">
          {loadingReviews ? (
            <div className="py-6 text-center text-sm text-slate-400 flex items-center justify-center gap-2">
              <RefreshCw className="h-4 w-4 animate-spin text-teal-600" />
              <span>Loading reviews...</span>
            </div>
          ) : reviews.length === 0 ? (
            <div className="py-8 text-center text-sm text-slate-400">
              <MessageCircle className="mx-auto mb-2 h-8 w-8 text-slate-300 dark:text-slate-700" />
              <p>{t.feedbackNoReviews}</p>
            </div>
          ) : (
            reviews.map((rev) => (
              <div
                key={rev.id}
                className="rounded-xl border border-slate-100 bg-slate-50/70 p-4 transition dark:border-slate-800/80 dark:bg-slate-800/40"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <div className="flex h-7 w-7 items-center justify-center rounded-full bg-teal-100 text-xs font-bold text-teal-800 dark:bg-teal-900/60 dark:text-teal-200">
                      {rev.user_name ? rev.user_name.charAt(0).toUpperCase() : <User className="h-3.5 w-3.5" />}
                    </div>
                    <div>
                      <div className="text-sm font-semibold text-slate-900 dark:text-white">
                        {rev.user_name || 'Anonymous Citizen'}
                      </div>
                      <div className="text-[11px] text-slate-400">
                        {rev.created_at ? new Date(rev.created_at).toLocaleDateString(undefined, { year: 'numeric', month: 'short', day: 'numeric' }) : 'Recently'}
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    {renderStars(rev.rating)}
                    <span className="rounded-md bg-teal-100/70 px-2 py-0.5 text-[11px] font-semibold text-teal-800 dark:bg-teal-950 dark:text-teal-300">
                      {rev.category}
                    </span>
                    {rev.language && (
                      <span className="rounded-md bg-slate-200/70 px-1.5 py-0.5 text-[10px] font-mono uppercase text-slate-600 dark:bg-slate-700 dark:text-slate-300">
                        {rev.language}
                      </span>
                    )}
                  </div>
                </div>

                <p className="mt-2.5 text-sm text-slate-700 dark:text-slate-300 leading-relaxed">
                  {rev.comment}
                </p>

                {rev.provider_used && (
                  <div className="mt-2 text-[10px] text-slate-400">
                    Engine: <span className="font-mono text-slate-500 dark:text-slate-400">{rev.provider_used}</span>
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      </section>
      </>
      )}
    </div>
  );
}
