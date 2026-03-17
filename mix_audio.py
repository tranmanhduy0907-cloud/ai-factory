import subprocess
import os
import sys

PRESETS_BINAURAL = {
    "theta_6hz":  "theta_6hz",
    "alpha_10hz": "alpha_10hz", 
    "delta_2hz":  "delta_2hz",
    "theta_4hz":  "theta_4hz",
    "alpha_8hz":  "alpha_8hz",
}

PRESETS_NATURE = {
    "rain_light":   "rain_light",
    "rain_heavy":   "rain_heavy",
    "rain_forest":  "rain_forest",
    "river":        "river",
    "ocean":        "ocean",
    "wind_gentle":  "wind_gentle",
    "wind_strong":  "wind_strong",
    "fire":         "fire",
    "noise_white":  "noise_white",
    "noise_pink":   "noise_pink",
    "noise_brown":  "noise_brown",
    "birds_morning":"birds_morning",
}

# Gợi ý kết hợp hay nhất
RECOMMENDED = {
    "relax":      ("theta_6hz",  "rain_light"),
    "sleep":      ("delta_2hz",  "ocean"),
    "focus":      ("alpha_10hz", "noise_brown"),
    "meditate":   ("theta_4hz",  "wind_gentle"),
    "morning":    ("alpha_8hz",  "birds_morning"),
    "deep_sleep": ("delta_2hz",  "rain_forest"),
    "campfire":   ("theta_6hz",  "fire"),
    "river_flow": ("alpha_10hz", "river"),
}

def mix_audio(binaural_file, nature_file, output_file, 
              binaural_vol=0.6, nature_vol=0.4, duration_min=60):
    os.makedirs("output", exist_ok=True)
    
    # FFmpeg mix 2 file, loop nature sound nếu ngắn hơn duration
    cmd = [
        "ffmpeg", "-y",
        "-stream_loop", "-1", "-i", nature_file,
        "-i", binaural_file,
        "-filter_complex",
        f"[0:a]volume={nature_vol}[nat];"
        f"[1:a]volume={binaural_vol}[bin];"
        f"[nat][bin]amix=inputs=2:duration=shortest[out]",
        "-map", "[out]",
        "-t", str(duration_min * 60),
        "-ar", "44100",
        "-ac", "2",
        "-codec:a", "libmp3lame",
        "-b:a", "192k",
        output_file
    ]
    
    print(f"Mixing: {os.path.basename(binaural_file)} + {os.path.basename(nature_file)}")
    print(f"Output: {output_file}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        size = os.path.getsize(output_file) / (1024*1024)
        print(f"OK! File size: {size:.1f} MB")
    else:
        print(f"Loi: {result.stderr[-200:]}")

def mix_preset(preset_name, duration_min=60):
    if preset_name not in RECOMMENDED:
        print(f"Preset không có. Chọn: {list(RECOMMENDED.keys())}")
        return
    
    binaural_key, nature_key = RECOMMENDED[preset_name]
    binaural_file = f"output/{binaural_key}_60min.wav"
    nature_file   = f"samples/{nature_key}.wav"
    output_file   = f"output/mixed_{preset_name}_{duration_min}min.mp3"
    
    if not os.path.exists(binaural_file):
        print(f"Chưa có file binaural: {binaural_file}")
        print(f"Chạy: python3 binaural.py {binaural_key} {duration_min}")
        return
    
    if not os.path.exists(nature_file):
        print(f"Chưa có file nature: {nature_file}")
        print("Chạy: python3 nature_sounds.py")
        return
    
    mix_audio(binaural_file, nature_file, output_file, duration_min=duration_min)

if __name__ == "__main__":
    preset = sys.argv[1] if len(sys.argv) > 1 else "relax"
    duration = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    mix_preset(preset, duration)
