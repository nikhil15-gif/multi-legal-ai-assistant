package com.legalsaathi.app;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.os.Handler;
import android.os.Looper;
import android.speech.RecognizerIntent;
import android.speech.tts.TextToSpeech;
import android.speech.tts.UtteranceProgressListener;
import androidx.activity.result.ActivityResult;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.ActivityCallback;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;

@CapacitorPlugin(name = "NativeSpeech")
public class NativeSpeechPlugin extends Plugin {

    private static final Map<String, String> LOCALE_MAP = new HashMap<>();

    static {
        LOCALE_MAP.put("en", "en-IN");
        LOCALE_MAP.put("hi", "hi-IN");
        LOCALE_MAP.put("kn", "kn-IN");
        LOCALE_MAP.put("ta", "ta-IN");
        LOCALE_MAP.put("te", "te-IN");
        LOCALE_MAP.put("bn", "bn-IN");
        LOCALE_MAP.put("mr", "mr-IN");
        LOCALE_MAP.put("gu", "gu-IN");
        LOCALE_MAP.put("ml", "ml-IN");
        LOCALE_MAP.put("pa", "pa-IN");
        LOCALE_MAP.put("or", "or-IN");
    }

    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private TextToSpeech tts;
    private boolean ttsReady = false;
    private PluginCall pendingTtsCall;
    private String pendingTtsText;
    private String pendingTtsLang;

    @PluginMethod
    public void isAvailable(PluginCall call) {
        Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
        boolean speechAvailable = intent.resolveActivity(getContext().getPackageManager()) != null;
        JSObject ret = new JSObject();
        ret.put("speechAvailable", speechAvailable);
        ret.put("ttsSupported", true);
        call.resolve(ret);
    }

    @PluginMethod
    public void listen(PluginCall call) {
        String lang = call.getString("language", "auto");
        Intent intent = new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
        intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
        intent.putExtra(RecognizerIntent.EXTRA_MAX_RESULTS, 3);
        intent.putExtra(RecognizerIntent.EXTRA_PROMPT, "Speak your legal question...");

        String localeTag = LOCALE_MAP.get(lang);
        if (localeTag != null) {
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE, localeTag);
            intent.putExtra(RecognizerIntent.EXTRA_LANGUAGE_PREFERENCE, localeTag);
        }

        if (intent.resolveActivity(getContext().getPackageManager()) == null) {
            call.reject("UNAVAILABLE", "Android speech recognizer app is not installed on this device.");
            return;
        }

        try {
            startActivityForResult(call, intent, "handleSpeechResult");
        } catch (ActivityNotFoundException ex) {
            call.reject("UNAVAILABLE", "Android speech recognizer could not be launched.");
        }
    }

    @ActivityCallback
    private void handleSpeechResult(PluginCall call, ActivityResult result) {
        if (call == null) {
            return;
        }
        int resultCode = result.getResultCode();
        if (resultCode == Activity.RESULT_OK && result.getData() != null) {
            ArrayList<String> matches = result.getData().getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS);
            if (matches != null && !matches.isEmpty() && matches.get(0) != null && !matches.get(0).trim().isEmpty()) {
                JSObject ret = new JSObject();
                ret.put("text", matches.get(0).trim());
                ret.put("language", call.getString("language", "auto"));
                call.resolve(ret);
                return;
            }
            call.reject("NO_SPEECH", "No speech was recognized. Please speak clearly and try again.");
            return;
        }

        if (resultCode == Activity.RESULT_CANCELED) {
            call.reject("CANCELED", "Voice input canceled.");
            return;
        }

        call.reject("SPEECH_ERROR", "Voice recognition did not complete.");
    }

    @PluginMethod
    public void speak(PluginCall call) {
        String rawText = call.getString("text", "");
        String text = rawText == null ? "" : rawText.trim();
        if (text.isEmpty()) {
            call.reject("EMPTY_TEXT", "There is no text to read aloud.");
            return;
        }
        if (text.length() > 3800) {
            text = text.substring(0, 3800);
        }
        String lang = call.getString("language", "en");

        if (tts == null) {
            pendingTtsCall = call;
            pendingTtsText = text;
            pendingTtsLang = lang;
            initTts();
            return;
        }

        if (!ttsReady) {
            pendingTtsCall = call;
            pendingTtsText = text;
            pendingTtsLang = lang;
            return;
        }

        runTtsSpeak(call, text, lang);
    }

    @PluginMethod
    public void stopSpeaking(PluginCall call) {
        pendingTtsCall = null;
        pendingTtsText = null;
        pendingTtsLang = null;
        if (tts != null) {
            tts.stop();
        }
        call.resolve();
    }

    private void initTts() {
        tts = new TextToSpeech(getContext().getApplicationContext(), (status) -> {
            mainHandler.post(() -> {
                if (status == TextToSpeech.SUCCESS && tts != null) {
                    ttsReady = true;
                    tts.setOnUtteranceProgressListener(new UtteranceProgressListener() {
                        @Override
                        public void onStart(String utteranceId) {
                            emitTtsEvent("start", utteranceId);
                        }

                        @Override
                        public void onDone(String utteranceId) {
                            emitTtsEvent("done", utteranceId);
                        }

                        @Override
                        public void onError(String utteranceId) {
                            emitTtsEvent("error", utteranceId);
                        }
                    });
                    if (pendingTtsCall != null && pendingTtsText != null) {
                        PluginCall callToRun = pendingTtsCall;
                        String textToRun = pendingTtsText;
                        String langToRun = pendingTtsLang;
                        pendingTtsCall = null;
                        pendingTtsText = null;
                        pendingTtsLang = null;
                        runTtsSpeak(callToRun, textToRun, langToRun);
                    }
                } else {
                    ttsReady = false;
                    if (tts != null) {
                        try {
                            tts.shutdown();
                        } catch (Exception ignored) {
                            // ignore
                        }
                        tts = null;
                    }
                    if (pendingTtsCall != null) {
                        pendingTtsCall.reject("TTS_INIT_FAILED", "Android Text-to-Speech could not initialize.");
                        pendingTtsCall = null;
                    }
                    pendingTtsText = null;
                    pendingTtsLang = null;
                }
            });
        });
    }

    private void runTtsSpeak(PluginCall call, String text, String lang) {
        if (tts == null || !ttsReady) {
            call.reject("TTS_UNAVAILABLE", "Android Text-to-Speech is unavailable.");
            return;
        }
        String localeTag = LOCALE_MAP.getOrDefault(lang, "en-IN");
        Locale targetLocale = Locale.forLanguageTag(localeTag);
        int availability = tts.isLanguageAvailable(targetLocale);
        if (availability == TextToSpeech.LANG_MISSING_DATA || availability == TextToSpeech.LANG_NOT_SUPPORTED) {
            tts.setLanguage(Locale.forLanguageTag("en-IN"));
        } else {
            tts.setLanguage(targetLocale);
        }
        tts.setSpeechRate(0.95f);
        String utteranceId = UUID.randomUUID().toString();
        int queued = tts.speak(text, TextToSpeech.QUEUE_FLUSH, null, utteranceId);
        if (queued == TextToSpeech.ERROR) {
            call.reject("TTS_ERROR", "Could not start Android speech playback.");
            return;
        }
        JSObject ret = new JSObject();
        ret.put("id", utteranceId);
        call.resolve(ret);
    }

    private void emitTtsEvent(String status, String utteranceId) {
        mainHandler.post(() -> {
            JSObject payload = new JSObject();
            payload.put("status", status);
            payload.put("id", utteranceId);
            notifyListeners("ttsState", payload);
        });
    }

    @Override
    protected void handleOnDestroy() {
        if (tts != null) {
            tts.stop();
            tts.shutdown();
            tts = null;
            ttsReady = false;
        }
        super.handleOnDestroy();
    }
}
