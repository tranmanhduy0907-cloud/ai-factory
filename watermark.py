"""
watermark.py — Burn watermark vào video
Usage: python3 watermark.py <input_video> [output_video]
"""
import subprocess, sys, os, json
from datetime import datetime

# Cấu hình watermark
WM_TEXT       = "TONY THU GIAN"   # Không dấu cho FFmpeg drawtext
WM_TEXT_VI    = "© TONY THƯ GIÃN"
WM_FONT_SIZE  = 28
WM_OPACITY    = 0.75
WM_COLOR      = "white"
WM_SHADOW     = True

# Thử các font path phổ biến trên Ubuntu
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
]

def get_font():
    for f in FONT_CANDIDATES:
        if os.path.exists(f):
            return f
    return ""  # FFmpeg dùng default font

def get_video_info(video_path):
    """Lấy width, height của video"""
    cmd = [
        "ffprobe", "-v", "quiet",
        "-print_format", "json",
        "-show_streams", video_path
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    try:
        streams = json.loads(r.stdout)["streams"]
        for s in streams:
            if s.get("codec_type") == "video":
                return s.get("width", 1280), s.get("height", 720)
    except:
        pass
    return 1280, 720

def add_watermark(input_path, output_path=None, position="bottom_right"):
    """
    Burn watermark text + logo vào video
    position: bottom_right / bottom_left / bottom_center / top_right
    """
    if not os.path.exists(input_path):
        print(f"❌ File không tồn tại: {input_path}")
        return None

    # Auto output path
    if output_path is None:
        base, ext = os.path.splitext(input_path)
        output_path = f"{base}_wm{ext}"

    font_path = get_font()
    w, h = get_video_info(input_path)

    # Tính vị trí text
    MARGIN = 20
    positions = {
        "bottom_right":  f"x=w-tw-{MARGIN}:y=h-th-{MARGIN}",
        "bottom_left":   f"x={MARGIN}:y=h-th-{MARGIN}",
        "bottom_center": f"x=(w-tw)/2:y=h-th-{MARGIN}",
        "top_right":     f"x=w-tw-{MARGIN}:y={MARGIN}",
    }
    pos = positions.get(position, positions["bottom_right"])

    # Build drawtext filter
    font_str = f":fontfile='{font_path}'" if font_path else ""
    shadow_str = ":shadowcolor=black@0.8:shadowx=2:shadowy=2" if WM_SHADOW else ""

    # Filter complex: text watermark + subtle bar background
    bar_height = WM_FONT_SIZE + 20
    filter_complex = (
        # Semi-transparent dark bar ở dưới
        f"[0:v]drawbox=x=0:y=h-{bar_height}:w=iw:h={bar_height}"
        f":color=black@0.35:t=fill[boxed];"
        # Text watermark
        f"[boxed]drawtext=text='© TONY THU GIAN'"
        f"{font_str}"
        f":fontsize={WM_FONT_SIZE}"
        f":fontcolor=white@{WM_OPACITY}"
        f"{shadow_str}"
        f":{pos}[wm];"
        # Dot separator
        f"[wm]drawtext=text='  |  '"
        f"{font_str}"
        f":fontsize={WM_FONT_SIZE}"
        f":fontcolor=white@0.4"
        f":{pos.replace('x=w-tw', 'x=w-tw-180')}[sep];"
        # Channel tag góc trên trái
        f"[sep]drawtext=text='TONY THU GIAN'"
        f"{font_str}"
        f":fontsize=16"
        f":fontcolor=white@0.6"
        f":shadowcolor=black@0.8:shadowx=1:shadowy=1"
        f":x=10:y=10[out]"
    )

    cmd = [
        "ffmpeg", "-y",
        "-i", input_path,
        "-vf", filter_complex,
        "-c:v", "libx264",
        "-preset", "ultrafast",
        "-crf", "23",
        "-c:a", "copy",
        "-movflags", "+faststart",
        output_path
    ]

    print(f"  🔏 Burn watermark: {os.path.basename(input_path)}")
    print(f"     Font : {font_path or 'default'}")
    print(f"     Size : {w}x{h}")
    print(f"     Output: {output_path}")

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print(f"  ❌ FFmpeg lỗi:\n{result.stderr[-500:]}")
        return None

    size_mb = os.path.getsize(output_path) / (1024 * 1024)
    print(f"  ✅ Watermark xong! {output_path} ({size_mb:.1f}MB)")
    return output_path


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 watermark.py <input.mp4> [output.mp4] [position]")
        print("Positions: bottom_right (default) / bottom_left / bottom_center / top_right")
        sys.exit(1)

    inp  = sys.argv[1]
    out  = sys.argv[2] if len(sys.argv) > 2 else None
    pos  = sys.argv[3] if len(sys.argv) > 3 else "bottom_right"

    result = add_watermark(inp, out, pos)
    if result:
        print(f"\n✅ Done: {result}")
    else:
        print("❌ Watermark thất bại")
        sys.exit(1)
