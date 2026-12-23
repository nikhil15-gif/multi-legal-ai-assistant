import React, { useState, useEffect, useCallback, Suspense, lazy } from 'react';
import Navbar from './components/Navbar';
import DisclaimerBanner from './components/DisclaimerBanner';
import HomePage from './pages/HomePage';
import { useTheme } from './hooks/useTheme';
import { fetchAiStatus } from './services/api';
import { Scale, Heart, ShieldAlert, PhoneCall, Loader2 } from 'lucide-react';
import { TRANSLATIONS } from './services/i18n';

const ChatPage = lazy(() => import('./pages/ChatPage'));
const KnowledgePage = lazy(() => import('./pages/KnowledgePage'));
const DocumentPage = lazy(() => import('./pages/DocumentPage'));
const LawyersPage = lazy(() => import('./pages/LawyersPage'));
const AboutPage = lazy(() => import('./pages/AboutPage'));
const SettingsPage = lazy(() => import('./pages/SettingsPage'));

const VALID_PAGES = new Set(['home', 'chat', 'knowledge', 'document', 'lawyers', 'about', 'settings']);

function getInitialPage() {
  if (typeof window === 'undefined') return 'home';
  const hashPage = window.location.hash.replace(/^#/, '').trim();
  return VALID_PAGES.has(hashPage) ? hashPage : 'home';
}

export default function App() {
  const [currentPage, setCurrentPageState] = useState(getInitialPage);
  const [currentLang, setCurrentLang] = useState(() => {
    return localStorage.getItem('legalsaathi_lang') || 'en';
  });
  const [aiStatus, setAiStatus] = useState(null);
  const [chatInitialPrompt, setChatInitialPrompt] = useState(null);
  const { theme, toggleTheme } = useTheme();
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;

  useEffect(() => {
    if (typeof window === 'undefined') return undefined;
    window.history.replaceState({ page: currentPage }, '', `#${currentPage}`);
    const handlePopState = (event) => {
      const next = event.state?.page || getInitialPage();
      if (VALID_PAGES.has(next)) {
        setCurrentPageState(next);
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
    };
    window.addEventListener('popstate', handlePopState);
    return () => window.removeEventListener('popstate', handlePopState);
  }, []);

  const setCurrentPage = useCallback((nextPage) => {
    const safePage = VALID_PAGES.has(nextPage) ? nextPage : 'home';
    setCurrentPageState((prev) => {
      if (prev !== safePage && typeof window !== 'undefined') {
        window.history.pushState({ page: safePage }, '', `#${safePage}`);
        window.scrollTo({ top: 0, behavior: 'smooth' });
      }
      return safePage;
    });
  }, []);

  useEffect(() => {
    localStorage.setItem('legalsaathi_lang', currentLang);
  }, [currentLang]);

  const loadAiStatus = async () => {
    try {
      const status = await fetchAiStatus();
      setAiStatus(status);
    } catch (err) {
      console.warn("Failed to reach AI status endpoint:", err);
      setAiStatus({
        provider: 'ollama',
        ollama_reachable: false,
        target_model_installed: false,
        is_ready: false,
        active_model: 'llama3.1:latest',
        error: 'Backend is starting up or offline'
      });
    }
  };

  useEffect(() => {
    loadAiStatus();
    const statusTimer = window.setInterval(loadAiStatus, 30000);
    return () => window.clearInterval(statusTimer);
  }, []);

  const handleStartChatWithPrompt = (promptText) => {
    setChatInitialPrompt(promptText);
    setCurrentPage('chat');
  };

  return (
    <div className="app-frame min-h-screen flex flex-col bg-slate-50 dark:bg-slate-950 text-slate-800 dark:text-slate-100 transition-colors">
      {/* Top Navbar */}
      <Navbar
        currentPage={currentPage}
        setCurrentPage={setCurrentPage}
        currentLang={currentLang}
        setCurrentLang={setCurrentLang}
        theme={theme}
        toggleTheme={toggleTheme}
        aiStatus={aiStatus}
      />

      {/* Mandatory Statutory Disclaimer Banner */}
      <DisclaimerBanner currentLang={currentLang} />

      {/* Main Page Workspace */}
      <main className="app-main relative flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 pb-10">
        {currentPage === 'home' && (
          <HomePage
            onNavigate={setCurrentPage}
            currentLang={currentLang}
            onStartChatWithPrompt={handleStartChatWithPrompt}
          />
        )}
        <Suspense
          fallback={
            <div className="flex items-center justify-center py-20 text-slate-500 dark:text-slate-400">
              <Loader2 className="h-6 w-6 animate-spin text-amber-500" />
            </div>
          }
        >
          {currentPage === 'chat' && (
            <ChatPage
              currentLang={currentLang}
              setCurrentLang={setCurrentLang}
              initialPrompt={chatInitialPrompt}
              onClearInitialPrompt={() => setChatInitialPrompt(null)}
            />
          )}
          {currentPage === 'knowledge' && (
            <KnowledgePage
              currentLang={currentLang}
              onAskAboutTopic={handleStartChatWithPrompt}
            />
          )}
          {currentPage === 'document' && (
            <DocumentPage currentLang={currentLang} />
          )}
          {currentPage === 'lawyers' && (
            <LawyersPage
              currentLang={currentLang}
              onStartChatWithPrompt={handleStartChatWithPrompt}
            />
          )}
          {currentPage === 'about' && (
            <AboutPage currentLang={currentLang} />
          )}
          {currentPage === 'settings' && (
            <SettingsPage
              currentLang={currentLang}
              setCurrentLang={setCurrentLang}
              theme={theme}
              toggleTheme={toggleTheme}
              aiStatus={aiStatus}
              onRefreshAiStatus={loadAiStatus}
            />
          )}
        </Suspense>
      </main>

      {/* Clean Professional Footer */}
      <footer className="relative overflow-hidden bg-slate-950 border-t border-amber-200/10 text-slate-400 text-xs py-8">
        <div className="footer-glow" />
        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center space-x-2">
            <div className="w-6 h-6 rounded bg-teal-600 flex items-center justify-center text-white">
              <Scale className="w-3.5 h-3.5" />
            </div>
            <span className="font-bold text-white">{t.appName}</span>
            <span>• {t.footerTagline}</span>
          </div>

          <div className="flex items-center space-x-6 text-[11px]">
            <span className="flex items-center space-x-1 text-slate-300">
              <PhoneCall className="w-3 h-3 text-red-400" />
              <span>{t.footerEmergency}: <strong>112</strong></span>
            </span>
            <span className="flex items-center space-x-1 text-slate-300">
              <ShieldAlert className="w-3 h-3 text-teal-400" />
              <span>{t.footerAid} (NALSA): <strong>15100</strong></span>
            </span>
          </div>

          <div className="text-[11px] text-slate-500">
            {t.footerProject}
          </div>
        </div>
      </footer>
    </div>
  );
}
