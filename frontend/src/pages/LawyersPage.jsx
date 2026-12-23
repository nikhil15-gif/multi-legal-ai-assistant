import React, { useState, useEffect, useMemo } from 'react';
import {
  UserCheck, Search, Filter, Phone, Mail, MapPin, Star, Award, ShieldCheck,
  Calendar, Clock, CheckCircle2, X, PhoneCall, AlertTriangle, ExternalLink,
  Briefcase, MessageSquare, ChevronRight, Sparkles
} from 'lucide-react';
import { TRANSLATIONS } from '../services/i18n';
import { fetchLawyers, bookConsultation } from '../services/api';
import { getOfflineLawyers } from '../services/offlineLegalFallback';

export default function LawyersPage({ currentLang, onStartChatWithPrompt }) {
  const t = TRANSLATIONS[currentLang] || TRANSLATIONS.en;
  const initialDirectory = useMemo(() => getOfflineLawyers(), []);

  const [lawyers, setLawyers] = useState(initialDirectory.lawyers || []);
  const [loading, setLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedSpecialization, setSelectedSpecialization] = useState('All');
  const [selectedCity, setSelectedCity] = useState('All');
  const [selectedLanguage, setSelectedLanguage] = useState('All');
  const [legalAidOnly, setLegalAidOnly] = useState(false);
  const [availableCities, setAvailableCities] = useState(initialDirectory.available_cities || []);
  const [availableSpecializations, setAvailableSpecializations] = useState(initialDirectory.available_specializations || []);
  const [availableLanguages, setAvailableLanguages] = useState(initialDirectory.available_languages || []);

  // Modal State
  const [bookingLawyer, setBookingLawyer] = useState(null);
  const [bookingForm, setBookingForm] = useState({
    citizen_name: '',
    citizen_phone: '',
    citizen_email: '',
    preferred_date: new Date(Date.now() + 86400000).toISOString().split('T')[0],
    preferred_mode: 'Phone Call',
    case_summary: '',
    urgency: 'Normal'
  });
  const [bookingSubmitting, setBookingSubmitting] = useState(false);
  const [bookingResult, setBookingResult] = useState(null);
  const [bookingError, setBookingError] = useState(null);

  const loadLawyersData = async () => {
    const filterArgs = {
      query: searchQuery,
      specialization: selectedSpecialization,
      city: selectedCity,
      language: selectedLanguage,
      legalAid: legalAidOnly
    };
    const instant = getOfflineLawyers(filterArgs);
    setLawyers(instant.lawyers || []);
    try {
      const data = await fetchLawyers(filterArgs);
      setLawyers(data.lawyers || []);
      if (data.available_cities) setAvailableCities(data.available_cities);
      if (data.available_specializations) setAvailableSpecializations(data.available_specializations);
      if (data.available_languages) setAvailableLanguages(data.available_languages);
    } catch (err) {
      console.warn('Failed to load lawyers:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadLawyersData();
  }, [searchQuery, selectedSpecialization, selectedCity, selectedLanguage, legalAidOnly]);

  const handleOpenBooking = (lawyer) => {
    setBookingLawyer(lawyer);
    setBookingResult(null);
    setBookingError(null);
    setBookingForm({
      citizen_name: '',
      citizen_phone: '',
      citizen_email: '',
      preferred_date: new Date(Date.now() + 86400000).toISOString().split('T')[0],
      preferred_mode: lawyer.consultation_modes?.[0] || 'Phone Call',
      case_summary: '',
      urgency: 'Normal'
    });
  };

  const handleCloseBooking = () => {
    setBookingLawyer(null);
    setBookingResult(null);
    setBookingError(null);
  };

  const handleBookingSubmit = async (e) => {
    e.preventDefault();
    if (!bookingForm.citizen_name || !bookingForm.citizen_phone || !bookingForm.case_summary) {
      setBookingError('Please fill in your name, phone number, and brief legal issue.');
      return;
    }

    setBookingSubmitting(true);
    setBookingError(null);
    try {
      const res = await bookConsultation({
        lawyer_id: bookingLawyer.id,
        lawyer_name: bookingLawyer.name,
        ...bookingForm
      });
      setBookingResult(res);
    } catch (err) {
      setBookingError(err.message || 'Failed to submit consultation request');
    } finally {
      setBookingSubmitting(false);
    }
  };

  const popularSpecializations = [
    'All',
    'Criminal Defense',
    'Land & Property Disputes',
    'Consumer Protection',
    "Women's Rights",
    'Cyber Crime & IT Act',
    'Labor & Industrial Disputes'
  ];

  return (
    <div className="page-enter mx-auto max-w-6xl space-y-6 py-7">
      {/* Header */}
      <header className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-stone-200 dark:border-stone-800 pb-5">
        <div>
          <span className="font-mono text-[10px] text-amber-600 dark:text-amber-400 font-bold tracking-widest uppercase block">
            DIRECTORY OF ADVOCATES & LEGAL AID COUNSEL
          </span>
          <h1 className="flex items-center gap-2.5 text-2xl sm:text-3xl font-serif font-bold text-stone-900 dark:text-stone-100 mt-0.5">
            <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-amber-400/20 text-amber-600 dark:bg-amber-400/10">
              <UserCheck className="h-5 w-5" />
            </span>
            {t.lawyersTitle}
          </h1>
          <p className="mt-1 font-editorial italic text-sm text-stone-500 dark:text-stone-400 max-w-2xl">
            {t.lawyersSubtitle}
          </p>
        </div>

        {/* NALSA Helpline Quick Pill */}
        <div className="flex items-center gap-3 shrink-0">
          <a
            href="tel:15100"
            className="inline-flex items-center gap-2 rounded-xl bg-teal-50 border border-teal-200 px-3.5 py-2 text-xs font-bold text-teal-800 transition hover:bg-teal-100 dark:border-teal-800 dark:bg-teal-950/60 dark:text-teal-200"
          >
            <PhoneCall className="h-4 w-4 text-teal-600 dark:text-teal-400 animate-pulse" />
            <span>NALSA Free Legal Aid: <strong>15100</strong></span>
          </a>
        </div>
      </header>

      {/* Emergency Assistance Notice Banner */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-amber-200 bg-amber-50/80 p-4 text-xs text-amber-950 dark:border-amber-900/50 dark:bg-amber-950/20 dark:text-amber-200">
        <div className="flex items-center gap-2.5">
          <ShieldCheck className="h-5 w-5 shrink-0 text-amber-600 dark:text-amber-400" />
          <span>{t.lawyersEmergencyAidBanner}</span>
        </div>
        <div className="flex items-center gap-2 font-semibold">
          <a href="tel:112" className="underline hover:text-amber-800">Police / SOS: 112</a>
          <span>·</span>
          <a href="tel:15100" className="underline hover:text-amber-800">Legal Aid: 15100</a>
        </div>
      </div>

      {/* Search and Filters Bar */}
      <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-800 dark:bg-slate-900 space-y-4">
        <div className="flex flex-col sm:flex-row gap-3">
          {/* Search Input */}
          <div className="relative flex-1">
            <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder={t.lawyersSearchPlaceholder}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/60 pl-10 pr-9 py-2.5 text-sm text-slate-900 shadow-sm focus:border-teal-500 focus:bg-white focus:outline-none focus:ring-1 focus:ring-teal-500 dark:border-slate-700 dark:bg-slate-800 dark:text-white dark:focus:bg-slate-900"
            />
            {searchQuery && (
              <button
                onClick={() => setSearchQuery('')}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200"
              >
                <X className="h-4 w-4" />
              </button>
            )}
          </div>

          {/* City Selector */}
          <div className="w-full sm:w-44 shrink-0">
            <select
              value={selectedCity}
              onChange={(e) => setSelectedCity(e.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/60 px-3 py-2.5 text-sm text-slate-900 shadow-sm focus:border-teal-500 focus:bg-white focus:outline-none focus:ring-1 focus:ring-teal-500 dark:border-slate-700 dark:bg-slate-800 dark:text-white dark:focus:bg-slate-900"
            >
              <option value="All">{t.lawyersFilterAllCities}</option>
              {availableCities.map((city) => (
                <option key={city} value={city}>{city}</option>
              ))}
            </select>
          </div>

          {/* Language Selector */}
          <div className="w-full sm:w-44 shrink-0">
            <select
              value={selectedLanguage}
              onChange={(e) => setSelectedLanguage(e.target.value)}
              className="w-full rounded-xl border border-slate-200 bg-slate-50/60 px-3 py-2.5 text-sm text-slate-900 shadow-sm focus:border-teal-500 focus:bg-white focus:outline-none focus:ring-1 focus:ring-teal-500 dark:border-slate-700 dark:bg-slate-800 dark:text-white dark:focus:bg-slate-900"
            >
              <option value="All">{t.lawyersFilterAllLanguages || 'All Languages'}</option>
              {availableLanguages.map((lang) => (
                <option key={lang} value={lang}>{lang}</option>
              ))}
            </select>
          </div>

          {/* Free Legal Aid Toggle */}
          <button
            onClick={() => setLegalAidOnly(!legalAidOnly)}
            className={`inline-flex items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold transition shrink-0 ${
              legalAidOnly
                ? 'bg-teal-600 text-white shadow-md shadow-teal-600/20'
                : 'border border-slate-200 bg-white text-slate-700 hover:border-teal-300 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300'
            }`}
          >
            <ShieldCheck className="h-4 w-4" />
            <span>{t.lawyersFilterLegalAidOnly}</span>
          </button>
        </div>

        {/* Specialization Filter Pills */}
        <div className="flex flex-wrap items-center gap-2 pt-1 border-t border-slate-100 dark:border-slate-800">
          <span className="flex items-center gap-1 text-xs font-semibold text-slate-400 mr-1">
            <Filter className="h-3.5 w-3.5" />
            {t.lawyersFilterSpecialization}:
          </span>
          {popularSpecializations.map((spec) => (
            <button
              key={spec}
              onClick={() => setSelectedSpecialization(spec)}
              className={`rounded-lg px-2.5 py-1 text-xs font-medium transition ${
                selectedSpecialization === spec
                  ? 'bg-slate-900 text-white dark:bg-amber-400 dark:text-slate-950 font-semibold'
                  : 'bg-slate-100 text-slate-600 hover:bg-slate-200 dark:bg-slate-800 dark:text-slate-300'
              }`}
            >
              {spec === 'All' ? t.lawyersAll : spec}
            </button>
          ))}
        </div>
      </section>

      {/* Lawyers Directory Grid */}
      {loading ? (
        <div className="py-16 text-center text-sm text-slate-400 flex items-center justify-center gap-2">
          <Clock className="h-5 w-5 animate-spin text-teal-600" />
          <span>Searching verified advocate registry...</span>
        </div>
      ) : lawyers.length === 0 ? (
        <div className="rounded-2xl border border-slate-200 bg-white py-12 px-6 text-center shadow-sm dark:border-slate-800 dark:bg-slate-900">
          <UserCheck className="mx-auto h-12 w-12 text-slate-300 dark:text-slate-700 mb-3" />
          <h3 className="text-base font-bold text-slate-900 dark:text-white">
            {t.lawyersNoResults}
          </h3>
          <p className="mt-1 text-xs text-slate-500 dark:text-slate-400">
            Try clearing filters or searching for another city, specialty, or advocate name.
          </p>
          <button
            onClick={() => {
              setSearchQuery('');
              setSelectedSpecialization('All');
              setSelectedCity('All');
              setSelectedLanguage('All');
              setLegalAidOnly(false);
            }}
            className="mt-4 inline-flex items-center gap-1.5 rounded-xl bg-teal-600 px-4 py-2 text-xs font-semibold text-white shadow-sm hover:bg-teal-700"
          >
            Reset All Filters
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {lawyers.map((adv) => (
            <article
              key={adv.id}
              className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition-all hover:shadow-md hover:border-amber-300 dark:border-slate-800 dark:bg-slate-900 dark:hover:border-amber-400/50"
            >
              <div className="space-y-3.5">
                {/* Top Row: Avatar, Name, Title, Badges */}
                <div className="flex items-start justify-between gap-3">
                  <div className="flex items-start gap-3">
                    <div className="relative flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-amber-400 to-amber-600 text-base font-black text-slate-950 shadow-sm">
                      {adv.name.replace('Adv. ', '').split(' ').map(n => n[0]).slice(0, 2).join('')}
                      <span className="absolute -bottom-0.5 -right-0.5 h-3.5 w-3.5 rounded-full border-2 border-white bg-emerald-500 dark:border-slate-900" title={adv.availability} />
                    </div>
                    <div>
                      <div className="flex items-center gap-1.5">
                        <h2 className="text-base font-bold text-slate-900 dark:text-white leading-tight">
                          {adv.name}
                        </h2>
                        <ShieldCheck className="h-4 w-4 text-teal-600 dark:text-teal-400" title="Bar Council Verified" />
                      </div>
                      <p className="text-xs font-medium text-amber-600 dark:text-amber-400">
                        {adv.title}
                      </p>
                      <p className="text-[11px] text-slate-500 dark:text-slate-400 flex items-center gap-1 mt-0.5">
                        <MapPin className="h-3 w-3 shrink-0" />
                        <span>{adv.court_of_practice} ({adv.city})</span>
                      </p>
                    </div>
                  </div>

                  {/* Rating Badge */}
                  <div className="text-right shrink-0">
                    <div className="inline-flex items-center gap-1 rounded-lg bg-amber-50 px-2 py-0.5 text-xs font-bold text-amber-800 dark:bg-amber-950/60 dark:text-amber-300">
                      <Star className="h-3.5 w-3.5 fill-amber-400 text-amber-400" />
                      <span>{adv.rating.toFixed(1)}</span>
                    </div>
                    <div className="text-[10px] text-slate-400 mt-0.5">
                      {adv.cases_handled}+ cases
                    </div>
                  </div>
                </div>

                {/* Enrollment ID & Experience */}
                <div className="flex flex-wrap items-center gap-2 text-[11px]">
                  <span className="rounded-md bg-slate-100 px-2 py-0.5 font-mono text-slate-700 dark:bg-slate-800 dark:text-slate-300">
                    {adv.bar_council_id}
                  </span>
                  <span className="text-slate-400">•</span>
                  <span className="font-medium text-slate-600 dark:text-slate-300">
                    {adv.experience_years} {t.lawyersYears} {t.lawyersExp}
                  </span>
                  <span className="text-slate-400">•</span>
                  <div className="flex flex-wrap items-center gap-1">
                    {adv.languages.map((l) => (
                      <button
                        key={l}
                        type="button"
                        onClick={() => setSelectedLanguage(l)}
                        className={`rounded px-1.5 py-0.5 text-[10px] font-medium transition ${
                          selectedLanguage === l
                            ? 'bg-teal-600 text-white shadow-xs'
                            : 'bg-slate-100 text-slate-600 hover:bg-teal-50 hover:text-teal-700 dark:bg-slate-800 dark:text-slate-300 dark:hover:text-teal-300'
                        }`}
                        title={`Filter advocates speaking ${l}`}
                      >
                        {l}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Bio snippet */}
                <p className="text-xs text-slate-600 dark:text-slate-300 leading-relaxed line-clamp-2">
                  {adv.bio}
                </p>

                {/* Specializations Tags */}
                <div className="flex flex-wrap gap-1.5 pt-0.5">
                  {adv.specializations.map((spec) => (
                    <span
                      key={spec}
                      className="rounded-md bg-slate-100/90 px-2 py-0.5 text-[10px] font-semibold text-slate-700 dark:bg-slate-800 dark:text-slate-300"
                    >
                      {spec}
                    </span>
                  ))}
                </div>

                {/* Consultation Fee / Legal Aid Status */}
                <div className="rounded-xl border border-slate-100 bg-slate-50/80 p-2.5 text-xs dark:border-slate-800/80 dark:bg-slate-800/40">
                  <div className="flex items-center justify-between">
                    <span className="text-slate-500 dark:text-slate-400 text-[11px]">
                      {t.lawyersFee}:
                    </span>
                    <span className={`font-semibold text-[11px] ${adv.is_legal_aid ? 'text-teal-700 dark:text-teal-300' : 'text-slate-900 dark:text-white'}`}>
                      {adv.consultation_fee}
                    </span>
                  </div>
                  <div className="mt-1 text-[10px] text-slate-400 flex items-center justify-between">
                    <span>{adv.availability}</span>
                    <span>Modes: {adv.consultation_modes.join(', ')}</span>
                  </div>
                </div>
              </div>

              {/* Bottom Actions: Call, Email, Book Consultation */}
              <div className="mt-4 pt-3.5 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between gap-2">
                <div className="flex items-center gap-1.5">
                  <a
                    href={`tel:${adv.phone.replace(/[^0-9+]/g, '')}`}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-50 hover:text-teal-600 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300 dark:hover:text-teal-400"
                    title={adv.phone}
                  >
                    <Phone className="h-3.5 w-3.5" />
                    <span className="hidden sm:inline">{t.lawyersCallAdvocate}</span>
                  </a>
                  <a
                    href={`mailto:${adv.email}`}
                    className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 transition hover:bg-slate-50 hover:text-teal-600 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-300 dark:hover:text-teal-400"
                    title={adv.email}
                  >
                    <Mail className="h-3.5 w-3.5" />
                    <span className="hidden sm:inline">{t.lawyersEmailAdvocate}</span>
                  </a>
                </div>

                <button
                  onClick={() => handleOpenBooking(adv)}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-amber-400 px-3.5 py-1.5 text-xs font-bold text-slate-950 shadow-sm transition hover:bg-amber-300 focus:outline-none focus:ring-2 focus:ring-amber-400/50"
                >
                  <Calendar className="h-3.5 w-3.5" />
                  <span>{t.lawyersBookConsultation}</span>
                </button>
              </div>
            </article>
          ))}
        </div>
      )}

      {/* Consultation Booking Modal */}
      {bookingLawyer && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/70 backdrop-blur-sm">
          <div className="relative w-full max-w-lg rounded-3xl border border-slate-200 bg-white p-6 shadow-2xl dark:border-slate-800 dark:bg-slate-900">
            {/* Close Button */}
            <button
              onClick={handleCloseBooking}
              className="absolute right-4 top-4 rounded-xl p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-600 dark:hover:bg-slate-800 dark:hover:text-slate-200"
            >
              <X className="h-5 w-5" />
            </button>

            {bookingResult ? (
              /* Success Confirmation View */
              <div className="space-y-4 text-center py-4">
                <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-emerald-100 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-400">
                  <CheckCircle2 className="h-8 w-8" />
                </div>
                <h3 className="text-xl font-extrabold text-slate-900 dark:text-white">
                  Consultation Request Confirmed
                </h3>
                <p className="text-xs text-slate-600 dark:text-slate-300 max-w-sm mx-auto">
                  {bookingResult.message}
                </p>
                <div className="rounded-2xl border border-slate-100 bg-slate-50 p-4 text-left space-y-2 dark:border-slate-800 dark:bg-slate-800/40">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-slate-500">Reference ID:</span>
                    <span className="font-mono font-bold text-teal-700 dark:text-teal-400">{bookingResult.reference_id}</span>
                  </div>
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-slate-500">Advocate:</span>
                    <span className="font-semibold text-slate-800 dark:text-slate-200">{bookingResult.appointment_details?.lawyer_name}</span>
                  </div>
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-slate-500">Preferred Date:</span>
                    <span className="text-slate-800 dark:text-slate-200">{bookingResult.appointment_details?.preferred_date}</span>
                  </div>
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-slate-500">Mode:</span>
                    <span className="text-slate-800 dark:text-slate-200">{bookingResult.appointment_details?.preferred_mode}</span>
                  </div>
                </div>
                <button
                  onClick={handleCloseBooking}
                  className="w-full rounded-xl bg-teal-600 py-2.5 text-sm font-semibold text-white transition hover:bg-teal-700"
                >
                  Done
                </button>
              </div>
            ) : (
              /* Consultation Form View */
              <form onSubmit={handleBookingSubmit} className="space-y-4">
                <div>
                  <h2 className="text-lg font-bold text-slate-900 dark:text-white">
                    {t.lawyersConsultationTitle}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Schedule with <strong className="text-slate-700 dark:text-slate-200">{bookingLawyer.name}</strong> ({bookingLawyer.court_of_practice})
                  </p>
                </div>

                {bookingError && (
                  <div className="rounded-xl bg-red-50 p-3 text-xs text-red-700 dark:bg-red-950/40 dark:text-red-300">
                    {bookingError}
                  </div>
                )}

                {/* Name & Phone */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                      {t.lawyersYourName} *
                    </label>
                    <input
                      type="text"
                      required
                      value={bookingForm.citizen_name}
                      onChange={(e) => setBookingForm({ ...bookingForm, citizen_name: e.target.value })}
                      placeholder="e.g. Ramesh Kumar"
                      className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs text-slate-900 shadow-sm focus:border-teal-500 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                      {t.lawyersYourPhone} *
                    </label>
                    <input
                      type="tel"
                      required
                      value={bookingForm.citizen_phone}
                      onChange={(e) => setBookingForm({ ...bookingForm, citizen_phone: e.target.value })}
                      placeholder="+91 98765 43210"
                      className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs text-slate-900 shadow-sm focus:border-teal-500 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-white"
                    />
                  </div>
                </div>

                {/* Email & Date */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                      {t.lawyersYourEmail}
                    </label>
                    <input
                      type="email"
                      value={bookingForm.citizen_email}
                      onChange={(e) => setBookingForm({ ...bookingForm, citizen_email: e.target.value })}
                      placeholder="citizen@example.in"
                      className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs text-slate-900 shadow-sm focus:border-teal-500 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-white"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                      {t.lawyersPreferredDate} *
                    </label>
                    <input
                      type="date"
                      required
                      value={bookingForm.preferred_date}
                      onChange={(e) => setBookingForm({ ...bookingForm, preferred_date: e.target.value })}
                      className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs text-slate-900 shadow-sm focus:border-teal-500 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-white"
                    />
                  </div>
                </div>

                {/* Preferred Mode & Urgency */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                      {t.lawyersPreferredMode}
                    </label>
                    <select
                      value={bookingForm.preferred_mode}
                      onChange={(e) => setBookingForm({ ...bookingForm, preferred_mode: e.target.value })}
                      className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs text-slate-900 shadow-sm focus:border-teal-500 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-white"
                    >
                      {bookingLawyer.consultation_modes.map((m) => (
                        <option key={m} value={m}>{m}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                      {t.lawyersUrgency}
                    </label>
                    <select
                      value={bookingForm.urgency}
                      onChange={(e) => setBookingForm({ ...bookingForm, urgency: e.target.value })}
                      className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs text-slate-900 shadow-sm focus:border-teal-500 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-white"
                    >
                      <option value="Normal">Normal (Within 2-3 Days)</option>
                      <option value="Urgent">Urgent (Within 24 Hours)</option>
                      <option value="Emergency">Emergency (Immediate / Bail)</option>
                    </select>
                  </div>
                </div>

                {/* Case Summary */}
                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300">
                    {t.lawyersCaseSummary} *
                  </label>
                  <textarea
                    rows={3}
                    required
                    value={bookingForm.case_summary}
                    onChange={(e) => setBookingForm({ ...bookingForm, case_summary: e.target.value })}
                    placeholder="Briefly state your dispute or question (e.g. Land registration issue in Bengaluru, need advice on khata transfer)..."
                    className="mt-1 w-full rounded-xl border border-slate-200 bg-white p-2.5 text-xs text-slate-900 shadow-sm focus:border-teal-500 focus:outline-none dark:border-slate-700 dark:bg-slate-800 dark:text-white"
                  />
                </div>

                <div className="flex items-center justify-end gap-2 pt-2">
                  <button
                    type="button"
                    onClick={handleCloseBooking}
                    className="rounded-xl border border-slate-200 px-4 py-2 text-xs font-medium text-slate-600 hover:bg-slate-100 dark:border-slate-700 dark:text-slate-300"
                  >
                    Cancel
                  </button>
                  <button
                    type="submit"
                    disabled={bookingSubmitting}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-teal-600 px-5 py-2 text-xs font-semibold text-white shadow-sm hover:bg-teal-700 disabled:opacity-50"
                  >
                    {bookingSubmitting ? (
                      <>
                        <Clock className="h-3.5 w-3.5 animate-spin" />
                        <span>Submitting...</span>
                      </>
                    ) : (
                      <span>{t.lawyersSubmitRequest}</span>
                    )}
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
