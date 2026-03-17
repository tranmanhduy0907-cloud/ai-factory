import numpy as np
from scipy.io import wavfile
from scipy import signal
import os

SAMPLE_RATE = 44100

def save_wav(data, filename, sample_rate=SAMPLE_RATE):
    os.makedirs("samples", exist_ok=True)
    data = np.clip(data, -1, 1)
    wavfile.write(f"samples/{filename}", sample_rate, (data * 32767).astype(np.int16))
    print(f"OK: samples/{filename}")

def make_rain(duration_sec=300, intensity="light"):
    t = np.linspace(0, duration_sec, int(SAMPLE_RATE * duration_sec))
    noise = np.random.normal(0, 1, len(t))
    if intensity == "light":
        b, a = signal.butter(4, [200/22050, 8000/22050], btype='band')
        rain = signal.lfilter(b, a, noise) * 0.35
    elif intensity == "heavy":
        b, a = signal.butter(4, [100/22050, 12000/22050], btype='band')
        rain = signal.lfilter(b, a, noise) * 0.6
    else:  # forest rain
        b, a = signal.butter(4, [150/22050, 6000/22050], btype='band')
        lfo = 0.85 + 0.15 * np.sin(2 * np.pi * 0.05 * t)
        rain = signal.lfilter(b, a, noise) * 0.4 * lfo
    stereo = np.stack([rain, rain * 0.95 + np.random.normal(0, 0.01, len(t))], axis=1)
    return stereo

def make_river(duration_sec=300):
    t = np.linspace(0, duration_sec, int(SAMPLE_RATE * duration_sec))
    noise = np.random.normal(0, 1, len(t))
    b, a = signal.butter(4, [300/22050, 4000/22050], btype='band')
    base = signal.lfilter(b, a, noise)
    lfo1 = 0.7 + 0.3 * np.sin(2 * np.pi * 0.15 * t)
    lfo2 = 0.8 + 0.2 * np.sin(2 * np.pi * 0.23 * t + 1.2)
    left  = base * lfo1 * 0.45
    right = base * lfo2 * 0.45
    return np.stack([left, right], axis=1)

def make_ocean(duration_sec=300):
    t = np.linspace(0, duration_sec, int(SAMPLE_RATE * duration_sec))
    noise = np.random.normal(0, 1, len(t))
    b, a = signal.butter(3, 800/22050, btype='low')
    base = signal.lfilter(b, a, noise)
    wave = 0.5 + 0.5 * np.sin(2 * np.pi * 0.08 * t)
    wave2 = 0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t + 0.8)
    left  = base * wave  * 0.55
    right = base * wave2 * 0.55
    return np.stack([left, right], axis=1)

def make_wind(duration_sec=300, strength="gentle"):
    t = np.linspace(0, duration_sec, int(SAMPLE_RATE * duration_sec))
    noise = np.random.normal(0, 1, len(t))
    if strength == "gentle":
        b, a = signal.butter(3, [80/22050, 1200/22050], btype='band')
        vol = 0.3
    else:
        b, a = signal.butter(3, [60/22050, 2000/22050], btype='band')
        vol = 0.5
    base = signal.lfilter(b, a, noise)
    lfo = 0.5 + 0.5 * np.sin(2 * np.pi * 0.03 * t + np.random.rand())
    left  = base * lfo * vol
    right = base * (lfo * 0.9 + 0.1) * vol
    return np.stack([left, right], axis=1)

def make_fire(duration_sec=300):
    t = np.linspace(0, duration_sec, int(SAMPLE_RATE * duration_sec))
    noise = np.random.normal(0, 1, len(t))
    b, a = signal.butter(4, [200/22050, 3000/22050], btype='band')
    base = signal.lfilter(b, a, noise)
    crackle_noise = np.random.normal(0, 1, len(t))
    crackle_mask = (np.random.rand(len(t)) > 0.998).astype(float)
    crackle = crackle_noise * crackle_mask * 0.4
    b2, a2 = signal.butter(2, 5000/22050, btype='low')
    crackle = signal.lfilter(b2, a2, crackle)
    lfo = 0.7 + 0.3 * np.sin(2 * np.pi * 0.07 * t)
    fire = (base * lfo * 0.35 + crackle)
    stereo = np.stack([fire, fire * 0.9 + np.random.normal(0, 0.005, len(t))], axis=1)
    return stereo

def make_noise(duration_sec=300, noise_type="pink"):
    t_len = int(SAMPLE_RATE * duration_sec)
    white = np.random.normal(0, 1, t_len)
    if noise_type == "white":
        data = white * 0.3
    elif noise_type == "pink":
        b = np.array([0.049922035, -0.095993537, 0.050612699, -0.004408786])
        a = np.array([1, -2.494956002, 2.017265875, -0.522189400])
        data = signal.lfilter(b, a, white) * 0.5
    else:  # brown
        data = np.cumsum(white) 
        data = data / np.max(np.abs(data)) * 0.4
        b, a = signal.butter(2, 500/22050, btype='low')
        data = signal.lfilter(b, a, data)
        data = data / np.max(np.abs(data)) * 0.4
    stereo = np.stack([data, data], axis=1)
    return stereo

def make_birds(duration_sec=300):
    t_len = int(SAMPLE_RATE * duration_sec)
    t = np.linspace(0, duration_sec, t_len)
    bg_noise = np.random.normal(0, 0.05, t_len)
    b, a = signal.butter(3, [1000/22050, 8000/22050], btype='band')
    bg = signal.lfilter(b, a, bg_noise)
    birds = np.zeros(t_len)
    np.random.seed(42)
    for _ in range(int(duration_sec / 4)):
        start = np.random.randint(0, t_len - SAMPLE_RATE)
        freq = np.random.uniform(2000, 6000)
        dur = np.random.randint(int(0.1*SAMPLE_RATE), int(0.5*SAMPLE_RATE))
        chirp_t = np.linspace(0, dur/SAMPLE_RATE, dur)
        chirp = np.sin(2*np.pi*freq*chirp_t) * np.exp(-chirp_t*8) * 0.15
        end = min(start+dur, t_len)
        birds[start:end] += chirp[:end-start]
    data = bg + birds
    stereo = np.stack([data, data * 0.95], axis=1)
    return stereo

if __name__ == "__main__":
    print("Tạo thư viện âm thanh tự nhiên (5 phút mỗi file)...")
    
    save_wav(make_rain(300, "light"),   "rain_light.wav")
    save_wav(make_rain(300, "heavy"),   "rain_heavy.wav")
    save_wav(make_rain(300, "forest"),  "rain_forest.wav")
    save_wav(make_river(300),           "river.wav")
    save_wav(make_ocean(300),           "ocean.wav")
    save_wav(make_wind(300, "gentle"),  "wind_gentle.wav")
    save_wav(make_wind(300, "strong"),  "wind_strong.wav")
    save_wav(make_fire(300),            "fire.wav")
    save_wav(make_noise(300, "white"),  "noise_white.wav")
    save_wav(make_noise(300, "pink"),   "noise_pink.wav")
    save_wav(make_noise(300, "brown"),  "noise_brown.wav")
    save_wav(make_birds(300),           "birds_morning.wav")
    
    print("\nHoàn thành! 12 file âm thanh trong thư mục samples/")
