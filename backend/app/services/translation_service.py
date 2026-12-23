"""
Translation and Language Detection Service for LegalSaathi AI.
Supports English, Hindi, Kannada, and 8 other Indian languages with statutory terminology preservation.
"""

import os
import re
import unicodedata
from typing import Tuple, List, Optional
from dotenv import load_dotenv
import requests

load_dotenv()
from app.utils.logger import logger

# Check for deep_translator availability
try:
    from deep_translator import GoogleTranslator
    DEEP_TRANSLATOR_AVAILABLE = True
except ImportError:
    DEEP_TRANSLATOR_AVAILABLE = False
    logger.info("deep-translator not installed; heuristic and record-grounded localization enabled.")

SUPPORTED_LANGUAGES = {
    "en": {"name": "English", "native_name": "English"},
    "hi": {"name": "Hindi", "native_name": "हिन्दी"},
    "kn": {"name": "Kannada", "native_name": "ಕನ್ನಡ"},
    "ta": {"name": "Tamil", "native_name": "தமிழ்"},
    "te": {"name": "Telugu", "native_name": "తెలుగు"},
    "bn": {"name": "Bengali", "native_name": "বাংলা"},
    "mr": {"name": "Marathi", "native_name": "मराठी"},
    "gu": {"name": "Gujarati", "native_name": "ગુજરાતી"},
    "ml": {"name": "Malayalam", "native_name": "മലയാളം"},
    "pa": {"name": "Punjabi", "native_name": "ਪੰਜਾਬੀ"},
    "or": {"name": "Odia", "native_name": "ଓଡ଼ିଆ"}
}

# Protected legal regexes that should be preserved during translation
PRESERVE_PATTERNS = [
    r"Section\s+\d+(\([a-zA-Z0-9]+\))*",
    r"Article\s+\d+(\([a-zA-Z0-9]+\))*",
    r"https?://[^\s]+",
    r"\b(BNSS|BNS|BSA|IPC|CrPC|PWDVA|POSH|RTI|NALSA|DCDRC|CCPA)\b",
    r"\b(2023|2024|2019|2005|1987|1972|1964|1950|1860|1872|1882)\b"
]

FOLLOW_UP_TEMPLATES = {
    "en": [
        "What specific documents are required to file this complaint?",
        "What are the expected timelines or limitation periods for this procedure?",
        "Can I get free legal representation from NALSA for this matter?"
    ],
    "hi": [
        "इस शिकायत को दर्ज करने के लिए कौन से दस्तावेजों की आवश्यकता होगी?",
        "इस कानूनी प्रक्रिया में कितना समय लगता है?",
        "क्या मुझे इस मामले में नालसा (NALSA) से मुफ्त सरकारी वकील मिल सकता है?"
    ],
    "kn": [
        "ಈ ದೂರು ದಾಖಲಿಸಲು ಯಾವ ನಿರ್ದಿಷ್ಟ ದಾಖಲೆಗಳು ಬೇಕಾಗುತ್ತವೆ?",
        "ಈ ಕಾನೂನು ಪ್ರಕ್ರಿಯೆಗೆ ಎಷ್ಟು ಸಮಯ ಹಿಡಿಯಬಹುದು?",
        "ಈ ಪ್ರಕರಣದಲ್ಲಿ ನನಗೆ ನಾಲ್ಸಾ (NALSA) ವತಿಯಿಂದ ಉಚಿತ ವಕೀಲರ ನೆರವು ಸಿಗುತ್ತದೆಯೇ?"
    ],
    "ta": [
        "இந்த புகாரை பதிவு செய்ய என்ன குறிப்பிட்ட ஆவணங்கள் தேவை?",
        "இந்த சட்ட நடைமுறைக்கு எவ்வளவு காலம் ஆகும்?",
        "இந்த விஷயத்தில் நல்சா (NALSA) மூலம் எனக்கு இலவச சட்ட உதவி கிடைக்குமா?"
    ],
    "te": [
        "ఈ ఫిర్యాదు దాఖలు చేయడానికి ఏ నిర్దిష్ట పత్రాలు అవసరం?",
        "ఈ చట్టపరమైన ప్రక్రియకు ఎంత సమయం పడుతుంది?",
        "ఈ విషయంలో నాకు నల్సా (NALSA) నుండి ఉచిత న్యాయ సహాయం లభిస్తుందా?"
    ],
    "bn": [
        "এই অভিযোগ দায়ের করতে কী কী নির্দিষ্ট নথি প্রয়োজন?",
        "এই আইনি প্রক্রিয়ার জন্য আনুমানিক কত সময় লাগতে পারে?",
        "আমি কি এই বিষয়ে নালসা (NALSA) থেকে বিনামূল্যে আইনি সহায়তা পেতে পারি?"
    ],
    "mr": [
        "ही तक्रार दाखल करण्यासाठी कोणती विशिष्ट कागदपत्रे आवश्यक आहेत?",
        "या कायदेशीर प्रक्रियेसाठी किती वेळ लागू शकतो?",
        "मला या प्रकरणात नालसा (NALSA) कडून मोफत कायदेशीर मदत मिळू शकते का?"
    ],
    "gu": [
        "આ ફરિયાદ નોંધાવવા માટે કયા ચોક્કસ દસ્તાવેજોની જરૂર પડશે?",
        "આ કાયદાકીય પ્રક્રિયામાં કેટલો સમય લાગી શકે છે?",
        "શું મને આ બાબતમાં નાલસા (NALSA) તરફથી મફત કાનૂની સહાય મળી શકે છે?"
    ],
    "ml": [
        "ഈ പരാതി ഫയൽ ചെയ്യാൻ ഏതൊക്കെ നിർദ്ദിഷ്ട രേഖകൾ ആവശ്യമാണ്?",
        "ഈ നിയമപരമായ നടപടിക്രമങ്ങൾക്ക് എത്ര സമയമെടുക്കും?",
        "ഈ വിഷയത്തിൽ നൽസയിൽ (NALSA) നിന്ന് എനിക്ക് സൗജന്യ നിയമസഹായം ലഭിക്കുമോ?"
    ],
    "pa": [
        "ਇਸ ਸ਼ਿਕਾਇਤ ਨੂੰ ਦਰਜ ਕਰਨ ਲਈ ਕਿਹੜੇ ਖਾਸ ਦਸਤਾਵੇਜ਼ਾਂ ਦੀ ਲੋੜ ਹੈ?",
        "ਇਸ ਕਾਨੂੰਨੀ ਪ੍ਰਕਿਰਿਆ ਵਿੱਚ ਕਿੰਨਾ ਸਮਾਂ ਲੱਗ ਸਕਦਾ ਹੈ?",
        "ਕੀ ਮੈਨੂੰ ਇਸ ਮਾਮਲੇ ਵਿੱਚ ਨਾਲਸਾ (NALSA) ਵੱਲੋਂ ਮੁਫ਼ਤ ਕਾਨੂੰਨੀ ਸਹਾਇਤਾ ਮਿਲ ਸਕਦੀ ਹੈ?"
    ],
    "or": [
        "ଏହି ଅଭିଯୋଗ ଦାଖଲ କରିବା ପାଇଁ କେଉଁ ନିର୍ଦ୍ଦିଷ୍ଟ ଦଲିଲ ଆବଶ୍ୟକ?",
        "ଏହି ଆଇନଗତ ପ୍ରକ୍ରିୟା ପାଇଁ କେତେ ସମୟ ଲାଗିପାରେ?",
        "ମୋତେ ଏହି ବିଷୟରେ ନାଲସା (NALSA) ଠାରୁ ମାଗଣା ଆଇନଗତ ସହାୟତା ମିଳିପାରିବ କି?"
    ]
}

class TranslationService:
    @staticmethod
    def _looks_like_romanized_kannada(text: str) -> bool:
        """Recognize common Kannada words when a speech engine returns Latin text."""
        normalized = re.sub(r"[^a-z\s]", " ", (text or "").lower())
        words = set(normalized.split())
        kannada_roots = {
            "nanu", "nanage", "nanna", "nimma", "nimage", "enu", "yenu", "enumada",
            "yaava", "yava", "yav", "yaaro", "yaro", "beku", "bekaa", "bekagide", "beko", "bek",
            "maadu", "madid", "maadid", "nodi", "nod", "hege", "hakku", "kanunu", "kanoonu",
            "duru", "dayavittu", "illa", "ide", "iddare", "yaavyaavu", "sahaya", "yaake",
            "ellide", "elli", "maadi", "madabeku", "madbeku", "maadbeku", "madodu", "enmadbeku",
            "agide", "avaru", "nange", "kodabeku", "kodbeku", "sambala", "vetana",
            "sigalilla", "sigilla", "ishtu", "dina", "dinagala", "aaga", "aadaga", "aga", "aag", "aage", "aagi",
            "kaddaya", "kadday", "kadhi", "kaara", "sallu", "salla", "sallisu",
            "yavaga", "yavag", "barutte", "baruttade", "agutte", "aagutte",
            "bekalla", "madalla", "helid", "helbeku", "tumba", "illaandre",
            "varadakshine", "varadakshina", "kirukula", "mele", "swatta", "swatha",
            "aasti", "asti", "bhoomi", "jaga", "jagha", "hothori", "nuggidare",
            "manidhari", "manthidare", "badige", "mane", "hola", "gadde", "akrama",
            "dourjanya", "anyaya", "nyaya"
        }
        matches = sum(
            1
            for word in words
            if any(word == root or (len(root) >= 4 and word.startswith(root)) for root in kannada_roots)
        )
        # Match if at least 2 Kannada roots or high-confidence key root combination
        if matches >= 2:
            return True
        if "nanna" in words and any(w in words for w in {"mele", "swatta", "property", "aasti", "jaga", "beko", "beku", "yaaro", "yaro"}):
            return True
        return False

    @staticmethod
    def _looks_like_romanized_hindi(text: str) -> bool:
        """Recognize common Hindi transliteration returned by speech-to-text."""
        normalized = re.sub(r"[^a-z\s]", " ", (text or "").lower())
        words = set(normalized.split())
        hindi_roots = {
            "kya", "kyaa", "kyun", "kyon", "kyu", "kaise", "kaisa", "kaisi",
            "kab", "kahan", "kahaan", "kaha", "kaun", "kis", "kise", "kisko",
            "mujhe", "mujhko", "mujhse", "mera", "meri", "mere", "aap", "aapko",
            "apna", "apne", "tum", "tumhara", "tumhari", "hum", "ham", "hamara",
            "hain", "hai", "hoon", "tha", "the", "thi", "nahi", "nahin", "nhi",
            "nahee", "chahiye", "chaiye", "chahie", "adhikar", "adhikaar", "haq",
            "kanun", "kanoon", "kanooni", "madad", "sahayata", "paisa", "paise",
            "karu", "karun", "karein", "karen", "karo", "karna", "kijiye", "kiya",
            "agar", "toh", "zameen", "jameen", "ghar", "kiraya", "mazdoori", "tankhwa",
            "naukri", "kaam", "vetan", "thana", "police", "shikayat", "darj", "milega",
            "kabza", "zamin", "makan", "khali", "dukan", "dhokhadhadi"
        }
        distinctive_roots = {
            "kya", "kyaa", "kyun", "kyon", "kyu", "kaise", "kaisa", "kaisi", "kab",
            "kahan", "kahaan", "kaha", "kaun", "kis", "kise", "kisko", "mujhe",
            "mujhko", "mujhse", "mera", "meri", "mere", "aap", "aapko", "nahi",
            "nahin", "nhi", "nahee", "chahiye", "chaiye", "chahie", "agar", "hain",
            "hoon", "kijiye", "kabza", "zameen"
        }
        matches = {
            word
            for word in words
            if any(word == root or (len(root) >= 4 and word.startswith(root)) for root in hindi_roots)
        }
        return len(matches) >= 2 and bool(matches & distinctive_roots)

    def detect_language(self, text: str) -> str:
        """
        Detects whether text is in Tamil ('ta'), Telugu ('te'), Bengali ('bn'),
        Kannada ('kn'), Marathi ('mr'), Hindi ('hi'), Gujarati ('gu'),
        Malayalam ('ml'), Punjabi ('pa'), Odia ('or'), or English ('en').
        Uses exact Unicode block scanning with romanized transliteration detection.
        """
        if not text:
            return "en"

        tamil_chars = len(re.findall(r"[\u0B80-\u0BFF]", text))
        telugu_chars = len(re.findall(r"[\u0C00-\u0C7F]", text))
        bengali_chars = len(re.findall(r"[\u0980-\u09FF]", text))
        kannada_chars = len(re.findall(r"[\u0C80-\u0CFF]", text))
        devanagari_chars = len(re.findall(r"[\u0900-\u097F]", text))
        gujarati_chars = len(re.findall(r"[\u0A80-\u0AFF]", text))
        malayalam_chars = len(re.findall(r"[\u0D00-\u0D7F]", text))
        gurmukhi_chars = len(re.findall(r"[\u0A00-\u0A7F]", text))
        odia_chars = len(re.findall(r"[\u0B00-\u0B7F]", text))

        counts = {
            "ta": tamil_chars,
            "te": telugu_chars,
            "bn": bengali_chars,
            "kn": kannada_chars,
            "hi": devanagari_chars,
            "gu": gujarati_chars,
            "ml": malayalam_chars,
            "pa": gurmukhi_chars,
            "or": odia_chars,
        }
        max_lang, max_count = max(counts.items(), key=lambda item: item[1])
        if max_count > 0:
            if max_lang == "hi":
                # Check for distinctive Marathi words
                marathi_markers = {
                    "आहे", "नाही", "काय", "कसे", "कशी", "कसा", "झाले", "करावे", "करावी",
                    "पोलीस", "तक्रार", "हक्क", "मिळेल", "माझे", "माझी", "माझ्या", "सांगा",
                    "आहेत", "असेल", "शकतो", "शकते", "पाहिजे", "दिले", "केले"
                }
                words = set(text.split())
                if words.intersection(marathi_markers):
                    return "mr"
            return max_lang

        if self._looks_like_romanized_kannada(text):
            return "kn"
        elif self._looks_like_romanized_hindi(text):
            return "hi"
        return "en"

    @staticmethod
    def answer_matches_language(text: str, language: str) -> bool:
        """Check that a generated answer substantially uses the requested script."""
        script_patterns = {
            "hi": r"[\u0900-\u097F]",
            "mr": r"[\u0900-\u097F]",
            "kn": r"[\u0C80-\u0CFF]",
            "ta": r"[\u0B80-\u0BFF]",
            "te": r"[\u0C00-\u0C7F]",
            "bn": r"[\u0980-\u09FF]",
            "gu": r"[\u0A80-\u0AFF]",
            "ml": r"[\u0D00-\u0D7F]",
            "pa": r"[\u0A00-\u0A7F]",
            "or": r"[\u0B00-\u0B7F]"
        }
        if language not in script_patterns:
            return True

        pattern = script_patterns[language]
        target_chars = len(re.findall(pattern, text or ""))
        latin_chars = len(re.findall(r"[a-zA-Z]", text or ""))
        return target_chars >= 3 and target_chars / max(target_chars + latin_chars, 1) >= 0.25

    @staticmethod
    def has_native_script(text: str, language: str) -> bool:
        """Return whether Indic text is actually written in its script."""
        script_patterns = {
            "hi": r"[\u0900-\u097F]",
            "mr": r"[\u0900-\u097F]",
            "kn": r"[\u0C80-\u0CFF]",
            "ta": r"[\u0B80-\u0BFF]",
            "te": r"[\u0C00-\u0C7F]",
            "bn": r"[\u0980-\u09FF]",
            "gu": r"[\u0A80-\u0AFF]",
            "ml": r"[\u0D00-\u0D7F]",
            "pa": r"[\u0A00-\u0A7F]",
            "or": r"[\u0B00-\u0B7F]"
        }
        if language not in script_patterns:
            return True

        pattern = script_patterns[language]
        target_chars = len(re.findall(pattern, text or ""))
        latin_chars = len(re.findall(r"[a-zA-Z]", text or ""))
        return target_chars >= 2 and target_chars / max(target_chars + latin_chars, 1) >= 0.25

    @staticmethod
    def contains_unsupported_script(text: str) -> bool:
        """Detect alphabetic scripts outside this app's supported languages."""
        supported_script_names = (
            "LATIN", "DEVANAGARI", "KANNADA", "TAMIL", "TELUGU",
            "BENGALI", "GUJARATI", "MALAYALAM", "GURMUKHI", "ORIYA"
        )
        return any(
            character.isalpha()
            and not any(script_name in unicodedata.name(character, "") for script_name in supported_script_names)
            for character in (text or "")
        )

    def resolve_language(self, user_language_pref: Optional[str], text: str) -> Tuple[str, str]:
        """
        Returns (target_language, detected_language).
        - If user explicitly requested 'auto' or provided no pref, matches the detected language.
        - If query text is written in an Indic script or matches Romanized Hindi/Kannada,
          automatically outputs in the detected language even if interface default was 'en'.
        - If user explicitly picked a specific language (e.g. 'hi', 'kn', 'ta'), honors it.
        """
        detected = self.detect_language(text)
        if not user_language_pref or user_language_pref.lower() in ("auto", "none"):
            target = detected
        elif user_language_pref.lower() == "en" and detected != "en":
            # The query is distinctly in an Indic language; reply in the user's input language!
            target = detected
        elif user_language_pref in SUPPORTED_LANGUAGES:
            target = user_language_pref
        else:
            target = detected
        return target, detected

    def _translate_with_gemini(self, text: str, target_lang: str, source_lang: str = "auto") -> Optional[str]:
        """Translate text with Google Gemini Flash for superior multilingual and Romanized comprehension."""
        api_key = os.getenv("GEMINI_API_KEY", "").strip()
        if not api_key:
            return None

        lang_names = {
            "en": "English", "hi": "Hindi", "kn": "Kannada", "ta": "Tamil",
            "te": "Telugu", "bn": "Bengali", "mr": "Marathi", "gu": "Gujarati",
            "ml": "Malayalam", "pa": "Punjabi", "or": "Odia"
        }
        target_name = lang_names.get(target_lang, target_lang)

        prompt = (
            f"You are a professional legal translation engine for Indian citizens. "
            f"Translate the following legal query/statement into clear, natural {target_name}. "
            "If the input is written in Romanized transliteration (e.g. Romanized Kannada, Hindi, Tamil, Telugu), "
            "faithfully decipher the meaning and translate it accurately. "
            "Preserve exact section numbers, statutory acts, legal provisions, names, and phone numbers. "
            "Output ONLY the final translated text, with no introductory remarks, quotes, or markdown wrappers.\n\n"
            f"Input text: {text}"
        )
        unhealthy = getattr(self, "_unhealthy_gemini_models", set())
        self._unhealthy_gemini_models = unhealthy
        models_to_try = []
        for candidate in (
            os.getenv("GEMINI_FALLBACK_MODEL", "gemini-3.1-flash-lite-preview").strip(),
            "gemini-3-flash-preview",
            "gemini-3.5-flash-lite",
            "gemini-3.6-flash",
            os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip(),
        ):
            if candidate and candidate not in models_to_try and candidate not in unhealthy:
                models_to_try.append(candidate)
        if not models_to_try:
            models_to_try = ["gemini-3.1-flash-lite-preview", "gemini-3-flash-preview", "gemini-3.5-flash-lite"]

        for mod in models_to_try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{mod}:generateContent?key={api_key}"
            try:
                resp = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=8)
                if resp.ok:
                    data = resp.json()
                    candidates = data.get("candidates", [])
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts", [])
                        out = " ".join(p.get("text", "").strip() for p in parts if p.get("text")).strip()
                        if out:
                            return out
                else:
                    if resp.status_code in {400, 404}:
                        unhealthy.add(mod)
                    logger.warning("Gemini translation model %s returned status %s: %s", mod, resp.status_code, resp.text[:120])
            except Exception as exc:
                unhealthy.add(mod)
                logger.warning("Gemini translation exception on %s: %s", mod, exc)
        return None

    def translate_text(self, text: str, target_lang: str, source_lang: str = "auto") -> str:
        """
        Translates text to target language ('en', 'hi', 'kn', 'ta', 'te', 'bn', 'mr', 'gu', 'ml', 'pa', 'or').
        Preserves legal section numbers, act names, and URLs.
        """
        if not text or target_lang == source_lang:
            return text

        # 1. High-fidelity Gemini translation (best for Romanized text & legal phrasing)
        gemini_result = self._translate_with_gemini(text, target_lang, source_lang)
        if gemini_result:
            return gemini_result

        # 2. Deep-translator fallback
        if DEEP_TRANSLATOR_AVAILABLE:
            try:
                lang_code = target_lang if target_lang in SUPPORTED_LANGUAGES else "en"
                translator = GoogleTranslator(source=source_lang, target=lang_code)
                translated = translator.translate(text)
                if translated:
                    return translated
            except Exception as e:
                logger.warning(f"Translation service fallback error: {e}. Falling back to original text.")

        return text

    def translate_to_english(self, text: str) -> str:
        """Translates any Indic script or Romanized Indic query into clear English for statutory RAG search."""
        if not text or not text.strip():
            return ""
        detected = self.detect_language(text)
        if detected == "en":
            # Even if detected as 'en', check if it contains Romanized Indic terms
            if self._looks_like_romanized_kannada(text) or self._looks_like_romanized_hindi(text):
                return self.translate_text(text, target_lang="en", source_lang="auto")
            return text
        return self.translate_text(text, target_lang="en", source_lang=detected)

    def get_follow_up_questions(self, target_lang: str) -> List[str]:
        """Returns standard follow-up suggestions in the target language."""
        return FOLLOW_UP_TEMPLATES.get(target_lang, FOLLOW_UP_TEMPLATES["en"])

translation_service = TranslationService()
