import React from 'react';
import { Scale, MessageSquare, BookOpen, FileText, UserCheck, Info, Settings, Globe, Moon, Sun, ShieldCheck } from 'lucide-react';
import { TRANSLATIONS } from '../services/i18n';

export default function Navbar({
  currentPage,
  setCurrentPage,
  currentLang,
  setCurrentLang,
  theme,
  toggleTheme,
  aiStatus
}) {
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;

  const navItems = [
    { id: 'home', label: t.navHome, icon: Scale },
    { id: 'chat', label: t.navChat, icon: MessageSquare },
    { id: 'knowledge', label: t.navExplorer, icon: BookOpen },
    { id: 'document', label: t.navDocument, icon: FileText },
    { id: 'lawyers', label: t.navLawyers, icon: UserCheck },
    { id: 'about', label: t.navAbout, icon: Info },
    { id: 'settings', label: t.navSettings, icon: Settings },
  ];

  return (
    <header className="sticky top-0 z-40 border-b border-amber-500/20 bg-slate-950/95 text-white shadow-xl shadow-slate-950/30 backdrop-blur-xl">
      {/* Top Editorial Masthead Strip */}
      <div className="border-b border-amber-500/15 bg-slate-950 px-4 py-1 text-[10px] tracking-widest text-amber-200/80 hidden sm:block">
        <div className="max-w-7xl mx-auto flex items-center justify-between font-mono">
          <div className="flex items-center space-x-2">
            <span className="font-bold text-amber-400">VOL. XXIV</span>
            <span>·</span>
            <span className="uppercase">The Citizen Legal Gazette & Jurisprudence Digest</span>
            <span>·</span>
            <span className="text-emerald-400/90 font-sans font-semibold">BHARAT CODEX 2024</span>
          </div>
          <div className="flex items-center space-x-3">
            <span>NALSA: <strong className="text-white">15100</strong> · EMERGENCY: <strong className="text-red-400">112</strong></span>
            <span>·</span>
            <span className="text-amber-300">EST. 2024</span>
          </div>
        </div>
      </div>

      <div className="nav-shell max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16 sm:h-20">
          {/* Logo & Brand */}
          <div 
            className="flex items-center space-x-3.5 cursor-pointer group"
            onClick={() => setCurrentPage('home')}
          >
            <div className="w-11 h-11 rounded-xl bg-gradient-to-br from-amber-200 via-amber-400 to-amber-600 flex items-center justify-center text-slate-950 shadow-md shadow-amber-500/20 group-hover:scale-105 transition-all">
              <Scale className="w-6 h-6" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="font-cinzel font-bold text-lg sm:text-xl tracking-wider text-amber-100 uppercase drop-shadow-xs">
                  {t.appName}
                </span>
                <span className="text-[10px] font-mono font-bold bg-amber-950/80 text-amber-300 border border-amber-600/40 px-1.5 py-0.5 rounded tracking-wider">
                  GAZETTE
                </span>
              </div>
              <p className="font-editorial italic text-xs text-amber-200/70 hidden sm:block leading-none mt-1">
                A Multilingual Journal of Citizen Rights & Statutory Law
              </p>
            </div>
          </div>

          {/* Desktop Navigation Links */}
          <nav className="hidden md:flex items-center space-x-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = currentPage === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setCurrentPage(item.id)}
                  className={`relative flex items-center space-x-1.5 px-3.5 py-2 rounded-lg text-xs uppercase tracking-wider font-semibold transition-all ${
                    isActive
                  ? 'bg-gradient-to-r from-amber-400 to-amber-500 text-slate-950 shadow-md shadow-amber-500/20'
                  : 'text-slate-300 hover:bg-white/10 hover:text-amber-100'
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>

          {/* Right Action Controls */}
          <div className="flex items-center space-x-3">
            {/* AI Provider Status Indicator */}
            <div className="hidden lg:flex items-center space-x-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-slate-800 border border-slate-700">
              <span className={`w-2 h-2 rounded-full ${aiStatus?.is_ready ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'}`} />
              <span className="text-slate-300">
                {aiStatus?.is_ready
                  ? `${t.statusReady}: ${String(aiStatus.active_model || 'llama3.1').split(':')[0]}`
                  : aiStatus?.ollama_reachable ? t.statusOffline : t.statusFallback}
              </span>
            </div>

            {/* Language Selector Dropdown */}
            <div className="relative flex items-center bg-slate-800 rounded-md border border-slate-700 px-2 py-1">
              <Globe className="w-4 h-4 text-teal-400 mr-1.5" />
              <select
                value={currentLang}
                onChange={(e) => setCurrentLang(e.target.value)}
                className="bg-transparent text-xs font-medium text-slate-200 focus:outline-none cursor-pointer pr-1"
                aria-label={t.languageSelect}
              >
                <option value="auto" className="bg-slate-900 text-amber-300 font-bold">🌐 Auto-Detect (Input Language)</option>
                <option value="en" className="bg-slate-900 text-white">English</option>
                <option value="hi" className="bg-slate-900 text-white">हिन्दी (Hindi)</option>
                <option value="kn" className="bg-slate-900 text-white">ಕನ್ನಡ (Kannada)</option>
                <option value="ta" className="bg-slate-900 text-white">தமிழ் (Tamil)</option>
                <option value="te" className="bg-slate-900 text-white">తెలుగు (Telugu)</option>
                <option value="bn" className="bg-slate-900 text-white">বাংলা (Bengali)</option>
                <option value="mr" className="bg-slate-900 text-white">मराठी (Marathi)</option>
              </select>
            </div>

            {/* Theme Toggle */}
            <button
              onClick={toggleTheme}
              className="p-2 rounded-md text-slate-400 hover:text-white hover:bg-slate-800 focus:outline-none"
              title={t.themeToggle}
              aria-label={t.themeToggle}
            >
              {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-300" /> : <Moon className="w-4 h-4 text-slate-300" />}
            </button>
          </div>
        </div>

        {/* Mobile Navigation bar */}
        <div className="md:hidden flex items-center justify-around py-2 border-t border-slate-800 overflow-x-auto text-xs">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = currentPage === item.id;
            return (
              <button
                key={item.id}
                onClick={() => setCurrentPage(item.id)}
                className={`flex flex-col items-center py-1 px-2 rounded ${
                  isActive ? 'text-teal-400 font-semibold' : 'text-slate-400'
                }`}
              >
                <Icon className="w-4 h-4 mb-0.5" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </div>
      </div>
    </header>
  );
}
