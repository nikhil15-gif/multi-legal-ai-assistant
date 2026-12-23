"""Local speech-to-text service for short multilingual voice queries."""

import os
import re
import tempfile
from pathlib import Path
from threading import Lock
from typing import Optional, Tuple

from app.utils.logger import logger

from app.services.translation_service import SUPPORTED_LANGUAGES as CHAT_LANGUAGES, translation_service


MAX_AUDIO_BYTES = 20 * 1024 * 1024
SUPPORTED_LANGUAGES = {"en", "hi", "kn", "ta", "te", "bn", "mr", "gu", "ml", "pa", "or"}


class LocalSpeechService:
    _CODE_SWITCH_PROMPT = (
        "Transcribe every spoken word as it is spoken. The speaker may switch between "
        "English, Hindi, Kannada, Tamil, Telugu, Bengali, Marathi, Gujarati, Malayalam, Punjabi, and Odia. Write English words in Latin script, "
        "and Indian languages in their respective native scripts. Do not translate or omit words."
    )
    _SCRIPT_PROMPTS = {
        "en": _CODE_SWITCH_PROMPT,
        "hi": "The speaker may switch between Hindi and English. Transcribe Hindi in Devanagari and English in Latin script.",
        "kn": "The speaker may switch between Kannada and English. Transcribe Kannada in Kannada script and English in Latin script.",
        "ta": "The speaker may switch between Tamil and English. Transcribe Tamil in Tamil script and English in Latin script.",
        "te": "The speaker may switch between Telugu and English. Transcribe Telugu in Telugu script and English in Latin script.",
        "bn": "The speaker may switch between Bengali and English. Transcribe Bengali in Bengali script and English in Latin script.",
        "mr": "The speaker may switch between Marathi and English. Transcribe Marathi in Devanagari script and English in Latin script.",
        "gu": "The speaker may switch between Gujarati and English. Transcribe Gujarati in Gujarati script and English in Latin script.",
        "ml": "The speaker may switch between Malayalam and English. Transcribe Malayalam in Malayalam script and English in Latin script.",
        "pa": "The speaker may switch between Punjabi and English. Transcribe Punjabi in Gurmukhi script and English in Latin script.",
        "or": "The speaker may switch between Odia and English. Transcribe Odia in Odia script and English in Latin script.",
    }

    def __init__(self):
        self._model = None
        self._model_lock = Lock()

    @staticmethod
    def _read_transcript(segments):
        """Collect text and reject Whisper output with very weak decoding signals."""
        segments = [segment for segment in segments if getattr(segment, "text", "").strip()]
        text = " ".join(segment.text.strip() for segment in segments).strip()
        if not segments:
            return text, False

        average_log_probability = sum(
            getattr(segment, "avg_logprob", 0.0) for segment in segments
        ) / len(segments)
        max_compression_ratio = max(
            (getattr(segment, "compression_ratio", 0.0) for segment in segments),
            default=0.0,
        )
        mostly_silence = all(
            getattr(segment, "no_speech_prob", 0.0) >= 0.8 for segment in segments
        )
        confident = average_log_probability >= -1.0 and max_compression_ratio <= 2.8 and not mostly_silence
        return text, confident

    @staticmethod
    def _has_transcript_script(text: str, language: str) -> bool:
        """Accept native-script Indic words alongside English in a mixed transcript."""
        if language not in {"hi", "kn"}:
            return True

        script_pattern = r"[\u0900-\u097F]" if language == "hi" else r"[\u0C80-\u0CFF]"
        native_chars = len(re.findall(script_pattern, text or ""))
        latin_chars = len(re.findall(r"[a-zA-Z]", text or ""))
        if native_chars >= 2 and latin_chars > 0:
            return True
        return translation_service.has_native_script(text, language)

    def _get_model(self):
        if self._model is not None:
            return self._model

        with self._model_lock:
            if self._model is not None:
                return self._model

            try:
                from faster_whisper import WhisperModel
            except ImportError as exc:
                raise RuntimeError(
                    "Local voice recognition is not installed. Install backend requirements and restart the server."
                ) from exc

            backend_dir = Path(__file__).resolve().parents[2]
            model_dir = Path(os.getenv("WHISPER_MODEL_DIR", str(backend_dir / "models" / "whisper")))
            model_dir.mkdir(parents=True, exist_ok=True)
            model_name = os.getenv("WHISPER_MODEL", "small")
            logger.info("Loading local speech model '%s'; first use may download model files.", model_name)
            try:
                self._model = WhisperModel(
                    model_name,
                    device="cpu",
                    compute_type="int8",
                    download_root=str(model_dir),
                )
            except Exception:
                if model_name == "base":
                    raise
                logger.exception("Could not load speech model '%s'; falling back to Whisper base.", model_name)
                self._model = WhisperModel(
                    "base",
                    device="cpu",
                    compute_type="int8",
                    download_root=str(model_dir),
                )
            logger.info("Local speech model '%s' is ready.", model_name)
        return self._model

    def transcribe(self, audio: bytes, language: str, content_type: Optional[str] = None) -> Tuple[str, str]:
        if language != "auto" and language not in SUPPORTED_LANGUAGES:
            raise ValueError(f"Language must be auto or one of: {', '.join(sorted(SUPPORTED_LANGUAGES))}")
        if not audio:
            raise ValueError("No audio was received. Please record your question and try again.")
        if len(audio) > MAX_AUDIO_BYTES:
            raise ValueError("Audio recording is too large. Please keep it under 20 MB.")

        mime_type = (content_type or "").lower()
        if "mp4" in mime_type or "m4a" in mime_type:
            suffix = ".mp4"
        elif "wav" in mime_type or "wave" in mime_type:
            suffix = ".wav"
        elif "ogg" in mime_type:
            suffix = ".ogg"
        elif "flac" in mime_type:
            suffix = ".flac"
        else:
            suffix = ".webm"
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as temp_audio:
                temp_audio.write(audio)
                temp_path = temp_audio.name

            model = self._get_model()
            segments, transcription_info = model.transcribe(
                temp_path,
                language=None if language == "auto" else language,
                beam_size=5,
                vad_filter=True,
                initial_prompt=self._CODE_SWITCH_PROMPT if language == "auto" else self._SCRIPT_PROMPTS.get(language),
                multilingual=True,
            )
            text, transcript_confident = self._read_transcript(segments)
            detected_from_audio = transcription_info.language
            detected_from_text = translation_service.detect_language(text)
            detected_probability = getattr(transcription_info, "language_probability", 0.0)

            logger.info(
                "Voice language detection: audio=%s (%.2f), transcript=%s, confidence=%s.",
                detected_from_audio,
                detected_probability,
                detected_from_text,
                transcript_confident,
            )

            # The detected script is strongest when the recognizer wrote Hindi
            # or Kannada natively. Romanized Hindi/Kannada detection is useful
            # for choosing a retry, but that Latin text must never be shown as
            # the final transcript for those languages.
            if language != "auto":
                detected_language = language
                retry_language = language
            elif detected_from_text in {"hi", "kn"}:
                detected_language = detected_from_text
                retry_language = detected_from_text
            elif detected_from_audio in CHAT_LANGUAGES:
                detected_language = detected_from_audio
                retry_language = detected_from_audio
            else:
                detected_language = detected_from_text
                retry_language = None

            has_wrong_script = translation_service.contains_unsupported_script(text)
            needs_native_script_retry = (
                retry_language in {"hi", "kn"}
                and not self._has_transcript_script(text, retry_language)
            )
            needs_quality_retry = not transcript_confident

            # Retry with an explicit language and a native-script cue whenever
            # Hindi/Kannada was recognized but rendered in Latin letters. This
            # also repairs transcripts returned in an unrelated script.
            if has_wrong_script or needs_native_script_retry or needs_quality_retry:
                if retry_language not in CHAT_LANGUAGES:
                    raise ValueError(
                        "Voice input could not be confidently transcribed. "
                        "Speak slowly near the microphone, or type your question."
                    )

                retry_segments, retry_info = model.transcribe(
                    temp_path,
                    language=retry_language,
                    beam_size=8,
                    vad_filter=True,
                    initial_prompt=self._SCRIPT_PROMPTS.get(retry_language),
                    # A forced-language retry must keep the selected tokenizer.
                    # multilingual=True re-detects and can override Kannada
                    # with English on every segment, defeating this retry.
                    multilingual=False,
                )
                retry_text, retry_confident = self._read_transcript(retry_segments)
                retry_is_native = (
                    retry_language not in {"hi", "kn"}
                    or self._has_transcript_script(retry_text, retry_language)
                )
                if (
                    not retry_text
                    or not retry_confident
                    or translation_service.contains_unsupported_script(retry_text)
                    or not retry_is_native
                ):
                    language_name = {
                        "en": "English", "hi": "Hindi", "kn": "Kannada", "ta": "Tamil",
                        "te": "Telugu", "bn": "Bengali", "mr": "Marathi", "gu": "Gujarati",
                        "ml": "Malayalam", "pa": "Punjabi", "or": "Odia",
                    }.get(retry_language, retry_language)
                    raise ValueError(
                        f"Could not confidently transcribe this recording in {language_name}. "
                        "Please speak slowly and clearly near the microphone, then try again or type your question."
                    )

                logger.info(
                    "Voice transcript script mismatch recovered with a forced '%s' transcription.",
                    retry_info.language,
                )
                return retry_text, retry_language

            if not transcript_confident:
                raise ValueError(
                    "The recording was too unclear to transcribe reliably. "
                    "Speak slowly near the microphone and try again, or type your question."
                )
            return text, detected_language
        finally:
            if temp_path and os.path.exists(temp_path):
                os.unlink(temp_path)


speech_service = LocalSpeechService()
