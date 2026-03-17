import numpy as np
from scipy.io import wavfile
import sys
import os
import subprocess

SAMPLE_RATE = 44100

PRESETS = {
    "theta_6hz":  (100, 106),
    "alpha_10hz": (200, 210),
    "delta_2hz":  (100, 102),
    "theta_4hz":  (100, 104),
    "alpha_8hz":  (200, 208),
    "freq_432hz": (432, 432),
    "freq_528hz": (528, 528),
}

def generate_chunk(freq_left, freq_right, duration_sec=600, volume=0.3):
    t = np.linspace(0, duration_sec, int(SAMPLE_RATE * duration_sec), endpoint=False)
    fade = np.ones(len(t))
    fade_s = min(SAMPLE_RATE * 5, len(t)//4)
    fade[:fade_s] = np.linspace(0, 1, fade_s)
    fade[-fade_s:] = np.linspace(1, 0, fade_s)
    left  = (np.sin(2*np.pi*freq_left *t)*volume*fade).astype(np.float32)
    right = (np.sin(2*np.pi*freq_right*t)*volume*fade).astype(np.float32)
    return np.stack([left, right], axis=1)

def generate_binaural(preset, duration_min=60):
    if preset not in PRESETS:
        print(f"Preset không hợp lệ: {list(PRESETS.keys())}")
        sys.exit(1)

    fl, fr = PRESETS[preset]
    os.makedirs("output", exist_ok=True)
    os.makedirs("output/tmp", exist_ok=True)

    chunk_min = 10
    chunk_sec = chunk_min * 60
    n_chunks = (duration_min + chunk_min - 1) // chunk_min

    chunk_files = []
    for i in range(n_chunks):
        chunk_path = f"output/tmp/{preset}_chunk{i}.wav"
        print(f"  Chunk {i+1}/{n_chunks}...")
        data = generate_chunk(fl, fr, chunk_sec)
        data_int16 = (np.clip(data, -1, 1) * 32767).astype(np.int16)
        wavfile.write(chunk_path, SAMPLE_RATE, data_int16)
        chunk_files.append(chunk_path)

   # Ghép chunks bằng FFmpeg
    base_dir = os.path.abspath(".")
    out = os.path.join(base_dir, "output", f"{preset}_{duration_min}min.wav")
    list_file = os.path.join(base_dir, "output", "tmp", "chunks.txt")
    
    with open(list_file, "w") as f:
        for cf in chunk_files:
            f.write(f"file '{os.path.abspath(cf)}'\n")

    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0",
           "-i", list_file, "-c", "copy", out]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print("FFmpeg error:", result.stderr[-300:])
        return

    for cf in chunk_files:
        os.remove(cf)

    size = os.path.getsize(out) / (1024*1024)
    print(f"Done: {out} ({size:.0f} MB)")


if __name__ == "__main__":
    preset   = sys.argv[1] if len(sys.argv) > 1 else "theta_6hz"
    duration = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    print(f"Tạo binaural {preset} {duration} phút (từng chunk 10 phút)...")
    generate_binaural(preset, duration)
