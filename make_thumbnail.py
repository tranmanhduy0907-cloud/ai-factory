from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, sys, math

FONT_BOLD    = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FONT_REGULAR = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"

THEMES = {
    "purple": {"bg1":(12,5,30),  "bg2":(50,15,90),  "accent":(190,110,255), "glow":(120,50,210)},
    "blue":   {"bg1":(5,12,40),  "bg2":(15,45,110), "accent":(90,190,255),  "glow":(40,120,220)},
    "green":  {"bg1":(5,22,12),  "bg2":(12,60,35),  "accent":(90,230,140),  "glow":(40,160,80)},
    "dark":   {"bg1":(6,6,10),   "bg2":(20,20,38),  "accent":(210,180,255), "glow":(100,80,180)},
    "gold":   {"bg1":(18,8,4),   "bg2":(55,28,8),   "accent":(255,200,80),  "glow":(190,130,30)},
}

PRESETS = {
    "theta_6hz":  ("DEEP THETA 6Hz",   "Thư Giãn Sâu  •  Thiền Định",      "6Hz",  "purple"),
    "delta_2hz":  ("DELTA SLEEP 2Hz",  "Ngủ Sâu  •  Phục Hồi Năng Lượng",  "2Hz",  "blue"),
    "alpha_10hz": ("ALPHA FOCUS 10Hz", "Tập Trung  •  Sáng Tạo",            "10Hz", "green"),
    "freq_528hz": ("528Hz HEALING",    "Tần Số Chữa Lành",                  "528",  "purple"),
    "freq_432hz": ("432Hz UNIVERSE",   "Hòa Hợp Vũ Trụ  •  Bình An",       "432",  "dark"),
    "rain":       ("RAIN SOUNDS",      "Tiếng Mưa Thư Giãn  •  Ngủ Ngon",  "RAIN", "blue"),
    "ocean":      ("OCEAN WAVES",      "Sóng Biển  •  Thư Giãn Tuyệt Đối", "WAVE", "blue"),
    "forest":     ("FOREST SOUNDS",    "Âm Thanh Rừng  •  Thiền Định",     "TREE", "green"),
    "fire":       ("FIRE CRACKLING",   "Lửa Bập Bùng  •  Ấm Áp",           "FIRE", "gold"),
}

def make_thumbnail(headline, subtitle, freq_label, output_path, theme="purple"):
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else "thumbnails", exist_ok=True)
    W, H = 1280, 720
    c = THEMES.get(theme, THEMES["purple"])

    # --- Background gradient ---
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    for y in range(H):
        r2 = y / H
        col = tuple(int(c["bg1"][i] + (c["bg2"][i]-c["bg1"][i])*r2) for i in range(3))
        draw.line([(0,y),(W,y)], fill=col)

    # --- Radial glow ---
    cx, cy = W//2, H//2 + 20
    glow = Image.new("RGB", (W, H), (0,0,0))
    gd = ImageDraw.Draw(glow)
    for rad in range(320, 30, -6):
        t = 1 - rad/320
        intensity = int(110 * t**1.8)
        gc = tuple(min(255, c["glow"][i]+intensity) for i in range(3))
        gd.ellipse([cx-rad, cy-rad, cx+rad, cy+rad], fill=gc)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=22))
    img = Image.blend(img, glow, alpha=0.5)
    draw = ImageDraw.Draw(img)

    # --- Vòng tròn đồng tâm ---
    for i, rad in enumerate(range(220, 45, -25)):
        t = 1 - rad/220
        bright = int(80 * t)
        gc = tuple(min(255, c["glow"][j]+bright) for j in range(3))
        lw = 2 if i == 0 else 1
        draw.ellipse([cx-rad, cy-rad, cx+rad, cy+rad], outline=gc, width=lw)

    # Vòng ngoài sáng nhất
    draw.ellipse([cx-110, cy-110, cx+110, cy+110], outline=c["accent"], width=3)

    # --- Hz label ---
    fhz = ImageFont.truetype(FONT_BOLD, 50)
    bb = draw.textbbox((0,0), freq_label, font=fhz)
    tw, th = bb[2]-bb[0], bb[3]-bb[1]
    draw.text((cx-tw//2, cy-th//2-4), freq_label, fill=c["accent"], font=fhz)

    # --- Waveform dưới ---
    wy = H - 80
    pts = [(x, wy + int(22*math.sin(x*0.035)*math.sin(x*0.011))) for x in range(0, W, 2)]
    for i in range(len(pts)-1):
        draw.line([pts[i], pts[i+1]], fill=c["accent"], width=2)

    # --- Viền accent trái/phải ---
    for xb in [0, W-3]:
        for yy in range(H):
            t = 1 - abs(yy/H - 0.5)*2
            bright = int(200*t)
            draw.line([(xb,yy),(xb+2,yy)], fill=tuple(min(255,c["accent"][i]*bright//255) for i in range(3)))

    # --- Fonts text ---
    fhead = ImageFont.truetype(FONT_BOLD,    76)
    fsub  = ImageFont.truetype(FONT_REGULAR, 32)
    ftag  = ImageFont.truetype(FONT_BOLD,    19)
    fwm   = ImageFont.truetype(FONT_REGULAR, 18)

    # Headline
    bb = draw.textbbox((0,0), headline, font=fhead)
    tw = bb[2]-bb[0]
    # shadow
    draw.text((W//2-tw//2+2, 47), headline, fill=(0,0,0), font=fhead)
    draw.text((W//2-tw//2,   45), headline, fill=(255,255,255), font=fhead)

    # Subtitle
    bb = draw.textbbox((0,0), subtitle, font=fsub)
    tw = bb[2]-bb[0]
    draw.text((W//2-tw//2, 138), subtitle, fill=c["accent"], font=fsub)

    # Gạch ngang trang trí
    draw.line([(W//2-180, 182),(W//2+180, 182)], fill=c["accent"], width=1)
    draw.ellipse([W//2-4, 179, W//2+4, 187], fill=c["accent"])

    # Tag góc trên trái
    draw.rectangle([10, 10, 10+len("TONY THƯ GIÃN")*11+10, 36], fill=(0,0,0))
    draw.text((16, 12), "TONY THƯ GIÃN", fill=c["accent"], font=ftag)

    # Watermark góc dưới phải
    wm = "© TONY THƯ GIÃN — All Rights Reserved"
    bb = draw.textbbox((0,0), wm, font=fwm)
    draw.text((W-bb[2]-14, H-30), wm, fill=(130,130,130), font=fwm)

    img.save(output_path, "JPEG", quality=95)
    print(f"OK: {output_path} ({os.path.getsize(output_path)//1024} KB)")

if __name__ == "__main__":
    preset = sys.argv[1] if len(sys.argv) > 1 else "theta_6hz"
    if preset in PRESETS:
        h, s, f, t = PRESETS[preset]
        make_thumbnail(h, s, f, f"thumbnails/{preset}.jpg", t)
    else:
        print(f"Chọn: {list(PRESETS.keys())}")
