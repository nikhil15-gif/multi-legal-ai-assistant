import React from 'react';
import { Scale, MessageSquare, BookOpen, FileText, UserCheck, Info, Settings, Globe, Moon, Sun, ShieldCheck, ChevronDown } from 'lucide-react';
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

  const shortLabels = {
    en: { home: 'Home', chat: 'Chat', knowledge: 'Laws', document: 'Documents', lawyers: 'Lawyers', about: 'About', settings: 'Settings' },
    hi: { home: 'होम', chat: 'चैट', knowledge: 'कानून', document: 'दस्तावेज़', lawyers: 'वकील', about: 'जानकारी', settings: 'सेटिंग्स' },
    kn: { home: 'ಮುಖಪುಟ', chat: 'ಚಾಟ್', knowledge: 'ಕಾನೂನು', document: 'ದಾಖಲೆ', lawyers: 'ವಕೀಲರು', about: 'ವಿವರ', settings: 'ಸೆಟ್ಟಿಂಗ್ಸ್' },
    ta: { home: 'முகப்பு', chat: 'அரட்டை', knowledge: 'சட்டங்கள்', document: 'ஆவணங்கள்', lawyers: 'வழக்கறிஞர்கள்', about: 'பற்றி', settings: 'அமைப்புகள்' },
    te: { home: 'హోమ్', chat: 'చాట్', knowledge: 'చట్టాలు', document: 'పత్రాలు', lawyers: 'న్యాయవాదులు', about: 'గురించి', settings: 'సెట్టింగ్‌లు' },
    bn: { home: 'হোম', chat: 'চ্যাট', knowledge: 'আইন', document: 'নথি', lawyers: 'আইনজীবী', about: 'সম্পর্কে', settings: 'সেটিংস' },
    mr: { home: 'मुख्यपृष्ठ', chat: 'चॅट', knowledge: 'कायदे', document: 'दस्तऐवज', lawyers: 'वकील', about: 'माहिती', settings: 'सेटिंग्ज' },
  };

  const getLabel = (id) => {
    const lang = shortLabels[currentLang] || shortLabels.en;
    return lang[id] || t[`nav${id.charAt(0).toUpperCase() + id.slice(1)}`] || id;
  };

  const navItems = [
    { id: 'home', icon: Scale },
    { id: 'chat', icon: MessageSquare },
    { id: 'knowledge', icon: BookOpen },
    { id: 'document', icon: FileText },
    { id: 'lawyers', icon: UserCheck },
    { id: 'about', icon: Info },
    { id: 'settings', icon: Settings },
  ];

  return (
    <header className="sticky top-0 z-40 border-b border-amber-500/20 bg-slate-950/95 text-white shadow-xl shadow-slate-950/30 backdrop-blur-xl">
      {/* Top Editorial Masthead Strip */}
      <div className="border-b border-amber-500/15 bg-slate-950 px-4 py-1 text-[10px] tracking-widest text-amber-200/80 hidden sm:block">
        <div className="max-w-7xl mx-auto flex items-center justify-between font-mono">
          <div className="flex items-center space-x-2 truncate min-w-0 mr-4">
            <span className="font-bold text-amber-400 shrink-0">VOL. XXIV</span>
            <span>·</span>
            <span className="uppercase truncate">The Citizen Legal Gazette & Jurisprudence Digest</span>
            <span className="hidden md:inline">·</span>
            <span className="text-emerald-400/90 font-sans font-semibold hidden md:inline shrink-0">BHARAT CODEX 2024</span>
          </div>
          <div className="flex items-center space-x-3 shrink-0">
            <span>NALSA: <strong className="text-white">15100</strong> · EMERGENCY: <strong className="text-red-400">112</strong></span>
            <span className="hidden md:inline">·</span>
            <span className="text-amber-300 hidden md:inline">EST. 2024</span>
          </div>
        </div>
      </div>

      <div className="nav-shell max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16 sm:h-20 gap-2">
          {/* Logo & Brand */}
          <div 
            className="flex items-center space-x-2.5 sm:space-x-3.5 cursor-pointer group shrink-0 select-none"
            onClick={() => setCurrentPage('home')}
          >
            <div className="w-10 h-10 sm:w-11 sm:h-11 rounded-xl bg-gradient-to-br from-amber-200 via-amber-400 to-amber-600 flex items-center justify-center text-slate-950 shadow-md shadow-amber-500/20 group-hover:scale-105 transition-all shrink-0">
              <Scale className="w-5 h-5 sm:w-6 sm:h-6" />
            </div>
            <div className="flex flex-col justify-center">
              <div className="flex items-center space-x-2">
                <span className="font-cinzel font-bold text-base sm:text-lg lg:text-xl tracking-wider text-amber-100 uppercase drop-shadow-xs whitespace-nowrap">
                  {t.appName}
                </span>
                <span className="text-[10px] font-mono font-bold bg-amber-950/80 text-amber-300 border border-amber-600/40 px-1.5 py-0.5 rounded tracking-wider shrink-0 hidden xs:inline-block">
                  GAZETTE
                </span>
              </div>
              <p className="font-editorial italic text-xs text-amber-200/70 hidden 2xl:block leading-none mt-1 whitespace-nowrap">
                A Multilingual Journal of Citizen Rights & Statutory Law
              </p>
            </div>
          </div>

          {/* Desktop Navigation Links */}
          <nav className="hidden lg:flex items-center space-x-0.5 xl:space-x-1 shrink-0">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = currentPage === item.id;
              const label = getLabel(item.id);
              return (
                <button
                  key={item.id}
                  onClick={() => setCurrentPage(item.id)}
                  className={`relative flex items-center space-x-1.5 px-2.5 xl:px-3 py-1.5 xl:py-2 rounded-lg text-xs uppercase tracking-wider font-semibold whitespace-nowrap transition-all ${
                    isActive
                  ? 'bg-gradient-to-r from-amber-400 to-amber-500 text-slate-950 shadow-md shadow-amber-500/20 font-bold'
                  : 'text-slate-300 hover:bg-white/10 hover:text-amber-100'
                  }`}
                >
                  <Icon className="w-3.5 h-3.5 shrink-0" />
                  <span>{label}</span>
                </button>
              );
            })}
          </nav>

          {/* Right Action Controls */}
          <div className="flex items-center space-x-2 sm:space-x-3 shrink-0">
            {/* AI Provider Status Indicator */}
            <div className="hidden 2xl:flex items-center h-9 space-x-1.5 px-3 rounded-lg text-xs font-medium bg-slate-900/90 border border-amber-500/20 text-slate-300 shrink-0">
              <span className={`w-2 h-2 rounded-full ${aiStatus?.is_ready ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'}`} />
              <span className="font-mono text-[11px] tracking-wide text-amber-100/90">
                {aiStatus?.is_ready
                  ? `${t.statusReady}: ${String(aiStatus.active_model || 'llama3.1').split(':')[0]}`
                  : aiStatus?.ollama_reachable ? t.statusOffline : t.statusFallback}
              </span>
            </div>

            {/* Language Selector Dropdown */}
            <div className="relative flex items-center h-9 rounded-lg border border-amber-500/30 bg-slate-900/90 hover:border-amber-400/60 shadow-sm transition-all focus-within:border-amber-400 focus-within:ring-1 focus-within:ring-amber-400/30 shrink-0">
              <Globe className="w-4 h-4 text-amber-400 absolute left-2.5 pointer-events-none shrink-0" />
              <select
                value={currentLang}
                onChange={(e) => setCurrentLang(e.target.value)}
                className="appearance-none bg-transparent text-xs font-medium text-amber-100 pl-8 pr-7 h-full focus:outline-none cursor-pointer tracking-wide"
                aria-label={t.languageSelect}
              >
                <option value="auto" className="bg-slate-950 text-amber-300 font-bold">🌐 Auto-Detect</option>
                <option value="en" className="bg-slate-950 text-slate-100">English</option>
                <option value="hi" className="bg-slate-950 text-slate-100">हिन्दी (Hindi)</option>
                <option value="kn" className="bg-slate-950 text-slate-100">ಕನ್ನಡ (Kannada)</option>
                <option value="ta" className="bg-slate-950 text-slate-100">தமிழ் (Tamil)</option>
                <option value="te" className="bg-slate-950 text-slate-100">తెలుగు (Telugu)</option>
                <option value="bn" className="bg-slate-950 text-slate-100">বাংলা (Bengali)</option>
                <option value="mr" className="bg-slate-950 text-slate-100">मराठी (Marathi)</option>
              </select>
              <ChevronDown className="w-3.5 h-3.5 text-amber-400/70 absolute right-2 pointer-events-none" />
            </div>

            {/* Theme Toggle */}
            <button
              onClick={toggleTheme}
              className="h-9 w-9 rounded-lg flex items-center justify-center text-amber-200/80 hover:text-amber-100 bg-slate-900/90 border border-amber-500/30 hover:border-amber-400/60 transition-all focus:outline-none shrink-0"
              title={t.themeToggle}
              aria-label={t.themeToggle}
            >
              {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-300" /> : <Moon className="w-4 h-4 text-amber-200" />}
            </button>
          </div>
        </div>

        {/* Mobile / Tablet Navigation bar */}
        <div className="lg:hidden flex items-center justify-around py-2 border-t border-amber-500/15 bg-slate-950/95 overflow-x-auto text-[11px]">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = currentPage === item.id;
            const label = getLabel(item.id);
            return (
              <button
                key={item.id}
                onClick={() => setCurrentPage(item.id)}
                className={`flex flex-col items-center py-1 px-2.5 rounded-lg whitespace-nowrap transition-colors ${
                  isActive ? 'text-amber-400 font-bold bg-amber-500/10' : 'text-slate-400 hover:text-amber-200'
                }`}
              >
                <Icon className="w-4 h-4 mb-0.5" />
                <span>{label}</span>
              </button>
            );
          })}
        </div>
      </div>
    </header>
  );
}
