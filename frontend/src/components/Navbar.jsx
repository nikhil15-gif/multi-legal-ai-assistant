import React from 'react';
import { Scale, MessageSquare, BookOpen, FileText, UserCheck, Info, Settings, Globe, Moon, Sun, ChevronDown } from 'lucide-react';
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
    gu: { home: 'હોમ', chat: 'ચેટ', knowledge: 'કાયદા', document: 'દસ્તાવેજો', lawyers: 'વકીલો', about: 'વિગત', settings: 'સેટિંગ્સ' },
    ml: { home: 'ഹോം', chat: 'ചാറ്റ്', knowledge: 'നിയമങ്ങൾ', document: 'രേഖകൾ', lawyers: 'വക്കീലന്മാർ', about: 'വിവരം', settings: 'ക്രമീകരണങ്ങൾ' },
    pa: { home: 'ਮੁੱਖ ਪੰਨਾ', chat: 'ਗੱਲਬਾਤ', knowledge: 'ਕਾਨੂੰਨ', document: 'ਦਸਤਾਵੇਜ਼', lawyers: 'ਵਕੀਲ', about: 'ਜਾਣਕਾਰੀ', settings: 'ਸੈਟਿੰਗਾਂ' },
    or: { home: 'ମୂଳପୃଷ୍ଠା', chat: 'ଚାଟ୍', knowledge: 'ନିୟମାବଳୀ', document: 'ଦଲିଲ', lawyers: 'ଓକିଲ', about: 'ବିବରଣୀ', settings: 'ସେଟିଂସ' },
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

      {/* Main Taskbar Header */}
      <div className="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8">
        <div className="flex flex-wrap lg:flex-nowrap items-center justify-between min-h-[4rem] py-2 gap-x-3 gap-y-2">
          {/* 1. Logo & Brand with Properly Aligned Subtitle */}
          <div 
            className="flex items-center gap-2 sm:gap-3 cursor-pointer group shrink-0 select-none mr-1 sm:mr-4 min-w-0"
            onClick={() => setCurrentPage('home')}
          >
            <div className="w-9 h-9 sm:w-10 sm:h-10 rounded-xl bg-gradient-to-br from-amber-200 via-amber-400 to-amber-600 flex items-center justify-center text-slate-950 shadow-md shadow-amber-500/20 group-hover:scale-105 transition-all shrink-0">
              <Scale className="w-4 h-4 sm:w-5 sm:h-5 shrink-0" />
            </div>
            <div className="flex flex-col justify-center shrink-0 min-w-0">
              <div className="flex items-center gap-1.5 sm:gap-2">
                <span className="font-cinzel font-bold text-sm sm:text-lg tracking-wider text-amber-100 uppercase whitespace-nowrap">
                  {t.appName}
                </span>
                <span className="hidden sm:inline-block text-[10px] font-mono font-bold bg-amber-950/90 text-amber-300 border border-amber-600/40 px-1.5 py-0.5 rounded tracking-wider shrink-0">
                  GAZETTE
                </span>
              </div>
              <p className="font-editorial italic text-[11px] xl:text-xs text-amber-200/80 leading-none mt-1 whitespace-nowrap shrink-0 hidden xl:block">
                A Multilingual Journal of Citizen Rights & Statutory Law
              </p>
            </div>
          </div>

          {/* 2. Navigation Task Bar (Fixed in header, wraps cleanly to row 2 on narrow mobile screens) */}
          <nav className="order-3 lg:order-2 w-full lg:w-auto flex items-center space-x-1 sm:space-x-1.5 overflow-x-auto no-scrollbar pt-2 pb-1 lg:py-1 border-t border-amber-500/15 lg:border-t-0">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = currentPage === item.id;
              const label = getLabel(item.id);
              return (
                <button
                  key={item.id}
                  onClick={() => setCurrentPage(item.id)}
                  className={`inline-flex items-center gap-1.5 h-9 px-2.5 sm:px-3 rounded-lg text-xs font-semibold whitespace-nowrap transition-all shrink-0 ${
                    isActive
                      ? 'bg-amber-400 text-slate-950 font-bold shadow-md shadow-amber-500/20'
                      : 'text-slate-300 hover:text-white hover:bg-slate-800/80'
                  }`}
                  title={label}
                >
                  <Icon className="w-4 h-4 shrink-0" />
                  <span>{label}</span>
                </button>
              );
            })}
          </nav>

          {/* 3. Right Action Controls */}
          <div className="order-2 lg:order-3 flex items-center gap-2 shrink-0 ml-auto">
            {/* Language Selector Dropdown */}
            <div className="relative inline-flex items-center h-9 rounded-lg border border-amber-500/30 bg-slate-900/90 hover:border-amber-400/60 shadow-sm transition-all focus-within:border-amber-400 focus-within:ring-1 focus-within:ring-amber-400/30 shrink-0">
              <Globe className="w-4 h-4 text-amber-400 absolute left-2.5 pointer-events-none shrink-0" />
              <select
                value={currentLang}
                onChange={(e) => setCurrentLang(e.target.value)}
                className="appearance-none bg-transparent text-xs font-semibold text-amber-100 pl-7 sm:pl-8 pr-6 sm:pr-7 h-full max-w-[132px] sm:max-w-none truncate focus:outline-none cursor-pointer tracking-wide"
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
                <option value="gu" className="bg-slate-950 text-slate-100">ગુજરાતી (Gujarati)</option>
                <option value="ml" className="bg-slate-950 text-slate-100">മലയാളം (Malayalam)</option>
                <option value="pa" className="bg-slate-950 text-slate-100">ਪੰਜਾਬੀ (Punjabi)</option>
                <option value="or" className="bg-slate-950 text-slate-100">ଓଡ଼ିଆ (Odia)</option>
              </select>
              <ChevronDown className="w-3.5 h-3.5 text-amber-400/70 absolute right-2 pointer-events-none" />
            </div>

            {/* Theme Toggle */}
            <button
              onClick={toggleTheme}
              className="inline-flex items-center justify-center h-9 w-9 rounded-lg text-amber-200/80 hover:text-amber-100 bg-slate-900/90 border border-amber-500/30 hover:border-amber-400/60 transition-all focus:outline-none shrink-0"
              title={t.themeToggle}
              aria-label={t.themeToggle}
            >
              {theme === 'dark' ? <Sun className="w-4 h-4 text-amber-300" /> : <Moon className="w-4 h-4 text-amber-200" />}
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}
