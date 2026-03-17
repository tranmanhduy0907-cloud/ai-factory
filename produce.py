"""
produce.py — Script master chạy toàn bộ pipeline
Dùng: python3 produce.py <preset> <duration_min>
Ví dụ: python3 produce.py relax 60
"""
import subprocess, sys, os, json
from datetime import datetime

PRESET_MAP = {
    "relax":      ("theta_6hz",  "rain_light"),
    "sleep":      ("delta_2hz",  "ocean"),
    "focus":      ("alpha_10hz", "noise_brown"),
    "meditate":   ("theta_4hz",  "wind_gentle"),
    "morning":    ("alpha_8hz",  "birds_morning"),
    "deep_sleep": ("delta_2hz",  "rain_forest"),
    "campfire":   ("theta_6hz",  "fire"),
    "river_flow": ("alpha_10hz", "river"),
}

THUMB_MAP = {
    "theta_6hz":  "theta_6hz",
    "delta_2hz":  "delta_2hz",
    "alpha_10hz": "alpha_10hz",
    "theta_4hz":  "theta_6hz",
    "alpha_8hz":  "alpha_10hz",
}

def run(cmd, label):
    print(f"\n▶ {label}...")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"❌ Lỗi {label}:\n{result.stderr[-300:]}")
        sys.exit(1)
    print(f"✅ {label} xong")
    return result

def produce(preset, duration_min):
    if preset not in PRESET_MAP:
        print(f"Preset không có. Chọn: {list(PRESET_MAP.keys())}")
        sys.exit(1)

    binaural_key, nature_key = PRESET_MAP[preset]
    thumb_key   = THUMB_MAP.get(binaural_key, "theta_6hz")
    timestamp   = datetime.now().strftime("%Y%m%d_%H%M")

    binaural_file = f"output/{binaural_key}_{duration_min}min.wav"
    nature_file   = f"samples/{nature_key}.wav"
    audio_file    = f"output/mixed_{preset}_{duration_min}min.mp3"
    thumb_file    = f"thumbnails/{thumb_key}.jpg"
    video_file    = f"videos/output/{preset}_{duration_min}min_{timestamp}.mp4"

    os.makedirs("output", exist_ok=True)
    os.makedirs("thumbnails", exist_ok=True)
    os.makedirs("videos/output", exist_ok=True)

    start = datetime.now()
    print(f"\n{'='*50}")
    print(f"🎬 PRODUCE: {preset} | {duration_min} phút | {timestamp}")
    print(f"{'='*50}")

    # Bước 1 — Binaural beats
    if not os.path.exists(binaural_file):
        run(["python3", "binaural.py", binaural_key, str(duration_min)], 
            f"Binaural {binaural_key} {duration_min}min")
    else:
        print(f"✅ Binaural đã có: {binaural_file}")

    # Bước 2 — Nature sounds
    if not os.path.exists(nature_file):
        run(["python3", "nature_sounds.py"], "Nature sounds")
    else:
        print(f"✅ Nature sound đã có: {nature_file}")

    # Bước 3 — Mix audio
    if not os.path.exists(audio_file):
        run(["python3", "mix_audio.py", preset, str(duration_min)], 
            f"Mix audio {preset}")
    else:
        print(f"✅ Audio mix đã có: {audio_file}")

    # Bước 4 — Thumbnail
    if not os.path.exists(thumb_file):
        run(["python3", "make_thumbnail.py", thumb_key], 
            f"Thumbnail {thumb_key}")
    else:
        print(f"✅ Thumbnail đã có: {thumb_file}")

    # Bước 5 — Ghép video
    run([
        "ffmpeg", "-y",
        "-loop", "1", "-i", thumb_file,
        "-i", audio_file,
        "-c:v", "libx264", "-tune", "stillimage",
        "-preset", "ultrafast", "-crf", "28",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-t", str(duration_min * 60),
        video_file
    ], f"Render video MP4")

    elapsed = (datetime.now() - start).seconds
    size_mb = os.path.getsize(video_file) / (1024*1024)

    # Lưu metadata
    meta = {
        "preset": preset,
        "duration_min": duration_min,
        "video_file": video_file,
        "audio_file": audio_file,
        "thumb_file": thumb_file,
        "size_mb": round(size_mb, 1),
        "timestamp": timestamp,
        "elapsed_sec": elapsed
    }
    meta_file = video_file.replace(".mp4", ".json")
    with open(meta_file, "w") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*50}")
    print(f"🎉 HOÀN THÀNH!")
    print(f"   Video : {video_file}")
    print(f"   Size  : {size_mb:.1f} MB")
    print(f"   Thời gian: {elapsed}s")
    print(f"   Meta  : {meta_file}")
    print(f"{'='*50}\n")

    # In JSON để n8n đọc
    print("OUTPUT_JSON:" + json.dumps(meta))
    return meta

if __name__ == "__main__":
    preset   = sys.argv[1] if len(sys.argv) > 1 else "relax"
    duration = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    produce(preset, duration)
