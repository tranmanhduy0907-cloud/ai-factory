import subprocess, os, sys, json

def make_video(preset="relax", duration_min=60, output_path=None):
    """
    Ghép thumbnail + audio mix → video MP4 hoàn chỉnh
    """
    # Map preset audio → thumbnail
    PRESET_MAP = {
        "relax":      ("theta_6hz",  "rain"),
        "sleep":      ("delta_2hz",  "ocean"),
        "focus":      ("alpha_10hz", "noise_brown"),
        "meditate":   ("theta_4hz",  "wind_gentle"),
        "morning":    ("alpha_8hz",  "birds_morning"),
        "deep_sleep": ("delta_2hz",  "rain_forest"),
        "campfire":   ("theta_6hz",  "fire"),
        "river_flow": ("alpha_10hz", "river"),
    }

    THUMB_PRESET_MAP = {
        "theta_6hz":  "theta_6hz",
        "delta_2hz":  "delta_2hz",
        "alpha_10hz": "alpha_10hz",
        "theta_4hz":  "theta_6hz",
        "alpha_8hz":  "alpha_10hz",
    }

    if preset not in PRESET_MAP:
        print(f"Preset không có. Chọn: {list(PRESET_MAP.keys())}")
        return None

    binaural_key, nature_key = PRESET_MAP[preset]
    audio_file = f"output/mixed_{preset}_{duration_min}min.mp3"
    thumb_key  = THUMB_PRESET_MAP.get(binaural_key, "theta_6hz")
    thumb_file = f"thumbnails/{thumb_key}.jpg"

    if output_path is None:
        os.makedirs("videos/output", exist_ok=True)
        output_path = f"videos/output/{preset}_{duration_min}min.mp4"

    # Kiểm tra file đầu vào
    if not os.path.exists(audio_file):
        print(f"Chưa có audio: {audio_file}")
        print(f"Chạy: python3 mix_audio.py {preset} {duration_min}")
        return None

    if not os.path.exists(thumb_file):
        print(f"Chưa có thumbnail: {thumb_file}")
        print(f"Chạy: python3 make_thumbnail.py {thumb_key}")
        return None

    print(f"Ghép video: {preset} {duration_min} phút")
    print(f"  Audio    : {audio_file}")
    print(f"  Thumbnail: {thumb_file}")
    print(f"  Output   : {output_path}")

    # FFmpeg: ảnh tĩnh loop + audio → MP4
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1",
        "-i", thumb_file,
        "-i", audio_file,
        "-c:v", "libx264",
        "-tune", "stillimage",
        "-preset", "ultrafast",
        "-crf", "28",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-t", str(duration_min * 60),
        output_path
    ]

    print("Đang render (vài phút)...")
    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"FFmpeg lỗi: {result.stderr[-400:]}")
        return None

    size_mb = os.path.getsize(output_path) / (1024*1024)
    print(f"✅ Xong! {output_path} ({size_mb:.1f} MB)")
    return output_path


if __name__ == "__main__":
    preset   = sys.argv[1] if len(sys.argv) > 1 else "relax"
    duration = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    make_video(preset, duration)
