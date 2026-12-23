import { Capacitor, registerPlugin } from '@capacitor/core';

const NativeSpeech = registerPlugin('NativeSpeech');

let activeListener = null;

export function isNativeAndroidSpeechAvailable() {
  if (typeof window === 'undefined') return false;
  return Boolean(
    Capacitor.isNativePlatform?.()
    && Capacitor.getPlatform?.() === 'android'
    && Capacitor.isPluginAvailable('NativeSpeech')
  );
}

export async function listenWithNativeAndroid(language = 'auto') {
  return NativeSpeech.listen({ language });
}

export async function speakWithNativeAndroid(text, language = 'en', { onStart, onDone, onError } = {}) {
  if (activeListener) {
    try {
      await activeListener.remove();
    } catch {
      // ignore
    }
    activeListener = null;
  }

  let currentId = null;
  let cleaned = false;
  const cleanup = async () => {
    if (cleaned) return;
    cleaned = true;
    if (activeListener) {
      try {
        await activeListener.remove();
      } catch {
        // ignore
      }
      activeListener = null;
    }
  };

  activeListener = await NativeSpeech.addListener('ttsState', (event) => {
    if (!event) return;
    if (currentId && event.id && event.id !== currentId) return;
    if (event.status === 'start') {
      onStart?.();
    } else if (event.status === 'done') {
      void cleanup();
      onDone?.();
    } else if (event.status === 'error') {
      void cleanup();
      onError?.();
    }
  });

  try {
    const res = await NativeSpeech.speak({ text, language });
    currentId = res?.id || null;
    return res;
  } catch (err) {
    await cleanup();
    throw err;
  }
}

export async function stopNativeAndroidSpeech() {
  if (activeListener) {
    try {
      await activeListener.remove();
    } catch {
      // ignore
    }
    activeListener = null;
  }
  if (!isNativeAndroidSpeechAvailable()) return;
  try {
    await NativeSpeech.stopSpeaking();
  } catch {
    // ignore
  }
}
