#!/usr/bin/env python3
"""
語言練習即時反饋工具
同時錄製麥克風（你）和 BlackHole（學長的 Discord 聲音）
偵測停頓後自動轉文字並請 Claude 給語言建議
"""

import sounddevice as sd
import numpy as np
import threading
import time
import tempfile
import wave
import os
import sys
import subprocess
from faster_whisper import WhisperModel

SAMPLE_RATE = 16000
BLOCK_SIZE = 1024
SILENCE_THRESHOLD = 0.02   # 調高避免背景噪音誤判
SILENCE_GAP = 2.5          # 幾秒沒聲音就觸發分析
MIN_DURATION = 5.0         # 至少要有幾秒的語音才分析
CLAUDE_PATH = "/Applications/cmux.app/Contents/Resources/bin/claude"


def find_device(keyword, kind="input"):
    for i, d in enumerate(sd.query_devices()):
        ch = d["max_input_channels"] if kind == "input" else d["max_output_channels"]
        if keyword.lower() in d["name"].lower() and ch > 0:
            return i
    return None


def rms(audio):
    return np.sqrt(np.mean(audio.astype(float) ** 2))


def save_wav(audio_array, path):
    data = (np.clip(audio_array, -1.0, 1.0) * 32767).astype(np.int16)
    with wave.open(path, "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SAMPLE_RATE)
        f.writeframes(data.tobytes())


def get_feedback(text, lang_name):
    prompt = f"""我正在練習{lang_name}口說，以下是剛才對話的逐字稿。請：
1. 指出語法錯誤或不自然的說法（如果有的話）
2. 給出更道地的替代說法
3. 整體簡短評語

逐字稿：
{text}

請用繁體中文回覆，條列式，簡潔就好。"""

    try:
        result = subprocess.run(
            [CLAUDE_PATH, "-p", prompt],
            capture_output=True, text=True, timeout=30
        )
        return result.stdout.strip() or "（Claude 沒有回應）"
    except subprocess.TimeoutExpired:
        return "（Claude 回應逾時）"
    except Exception as e:
        return f"（錯誤：{e}）"


def process_audio(mic_data, bh_data, model):
    print("\n🔄 分析中...")

    max_len = max(len(mic_data), len(bh_data))
    if len(mic_data) < max_len:
        mic_data = np.pad(mic_data, (0, max_len - len(mic_data)))
    if len(bh_data) < max_len:
        bh_data = np.pad(bh_data, (0, max_len - len(bh_data)))

    mixed = np.clip((mic_data + bh_data) / 2, -1.0, 1.0)

    tmp_path = tempfile.mktemp(suffix=".wav")
    try:
        save_wav(mixed, tmp_path)
        segments, info = model.transcribe(tmp_path, beam_size=5)
        text = " ".join(s.text.strip() for s in segments).strip()

        if not text:
            print("（沒有偵測到語音，略過）")
            return

        lang_map = {"en": "英文", "es": "西班牙文", "zh": "中文"}
        lang_name = lang_map.get(info.language, info.language)

        print(f"\n📝 [{lang_name}] {text}")
        print("\n💡 建議：")
        print(get_feedback(text, lang_name))
        print("\n" + "─" * 50)
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)


def main():
    print("⏳ 載入語音辨識模型（第一次約需 1 分鐘下載）...")
    model = WhisperModel("base", device="cpu", compute_type="int8")
    print("✅ 模型就緒！\n")

    mic_idx = find_device("修蛋幾勒") or find_device("MacBook Air的麥克風")
    bh_idx = find_device("BlackHole 2ch")

    if mic_idx is None:
        print("❌ 找不到麥克風，請檢查音訊設定")
        sys.exit(1)
    if bh_idx is None:
        print("❌ 找不到 BlackHole 2ch，請確認已安裝並重開機")
        sys.exit(1)

    print(f"🎤 你的麥克風：{sd.query_devices(mic_idx)['name']}")
    print(f"🔊 Discord 音訊：BlackHole 2ch")
    print(f"\n開始錄製中，停頓 {SILENCE_GAP} 秒會自動分析...")
    print("按 Ctrl+C 停止\n")
    print("─" * 50)

    mic_buffer = []
    bh_buffer = []
    last_sound_time = [time.time()]
    lock = threading.Lock()
    processing = threading.Event()

    def mic_cb(indata, frames, t, status):
        data = indata[:, 0].copy()
        with lock:
            mic_buffer.append(data)
        if rms(data) > SILENCE_THRESHOLD:
            last_sound_time[0] = time.time()

    def bh_cb(indata, frames, t, status):
        data = indata[:, 0].copy()
        with lock:
            bh_buffer.append(data)
        if rms(data) > SILENCE_THRESHOLD:
            last_sound_time[0] = time.time()

    def watch_loop():
        while True:
            time.sleep(0.5)
            silence = time.time() - last_sound_time[0]
            with lock:
                duration = len(mic_buffer) * BLOCK_SIZE / SAMPLE_RATE

            if silence >= SILENCE_GAP and duration >= MIN_DURATION and not processing.is_set():
                processing.set()
                with lock:
                    mic_data = np.concatenate(mic_buffer) if mic_buffer else np.array([])
                    bh_data = np.concatenate(bh_buffer) if bh_buffer else np.array([])
                    mic_buffer.clear()
                    bh_buffer.clear()
                last_sound_time[0] = time.time()
                threading.Thread(
                    target=lambda: (process_audio(mic_data, bh_data, model), processing.clear()),
                    daemon=True
                ).start()

    threading.Thread(target=watch_loop, daemon=True).start()

    try:
        with sd.InputStream(device=mic_idx, samplerate=SAMPLE_RATE, channels=1,
                            blocksize=BLOCK_SIZE, callback=mic_cb), \
             sd.InputStream(device=bh_idx, samplerate=SAMPLE_RATE, channels=1,
                            blocksize=BLOCK_SIZE, callback=bh_cb):
            while True:
                time.sleep(0.1)
    except KeyboardInterrupt:
        print("\n\n👋 停止錄製。")


if __name__ == "__main__":
    main()
