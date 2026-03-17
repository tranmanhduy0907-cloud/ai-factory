import argparse
import os
import subprocess
import sys

# --- CẤU HÌNH ĐƯỜNG DẪN ---
BASE_DIR = "/home/tranmanhduy0907/audio-factory"
INCOMING = os.path.join(BASE_DIR, "videos/incoming")
SAMPLES = os.path.join(BASE_DIR, "samples")
OUTPUT_DIR = os.path.join(BASE_DIR, "videos/output")
NATURE_ASSETS = os.path.join(BASE_DIR, "assets/nature")

# Đảm bảo các thư mục tồn tại
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(NATURE_ASSETS, exist_ok=True)

def run_cmd(cmd):
    print(f"\n🚀 Đang chạy lệnh: {cmd}\n")
    try:
        subprocess.run(cmd, shell=True, check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ LỖI NGHIÊM TRỌNG: Lệnh thất bại!")
        print(f"Chi tiết: {e}")
        sys.exit(1) # Ép hệ thống dừng ngay lập tức và báo đỏ cho n8n

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", default="2.2 Video Sync Engine (AI Idol / Lip Sync)")
    parser.add_argument("--audio", default="")
    parser.add_argument("--kol", default="")
    parser.add_argument("--pitch", type=int, default=0)
    parser.add_argument("--ambient", default="")
    parser.add_argument("--ambient_vol", type=float, default=0.3)
    parser.add_argument("--wm_type", default="Text")
    parser.add_argument("--wm_val", default="TONY THƯ GIÃN")
    
    args = parser.parse_args()
    
    print(f"--- Bắt đầu sản xuất chế độ: {args.mode} ---")
    
    # 1. Đường dẫn file cơ bản
    audio_path = os.path.join(INCOMING, args.audio)
    kol_path = os.path.join(SAMPLES, args.kol)
    temp_audio = os.path.join(OUTPUT_DIR, "temp_audio.mp3")
    
    # 2. Xử lý Pitch Shift (Lách bản quyền âm thanh) 
    pitch_val = 2**(args.pitch/12)
    run_cmd(f"ffmpeg -y -i '{audio_path}' -af 'rubberband=pitch={pitch_val}' '{temp_audio}'")
    
    # 3. Chạy Lip-sync (Module 4) 
    raw_video = os.path.join(OUTPUT_DIR, "raw_video.mp4")
    if "AI Idol" in args.mode:
        run_cmd(f"python3 /home/tranmanhduy0907/ai-content-factory/LivePortrait/inference.py \
                  --source '{kol_path}' --driving '{temp_audio}' \
                  --output '{raw_video}'")

    # 4. Trộn âm thanh thiên nhiên (Module 3)
    mixed_audio = os.path.join(OUTPUT_DIR, "mixed_audio.mp3")
    
    # Nếu Duy có chọn nhạc nền thiên nhiên (VD: Rain, Ocean)
    if args.ambient and args.ambient != "[]" and args.ambient != "":
        # Lấy tên file đầu tiên trong mảng
        nature_name = args.ambient.split(',')[0].strip()
        nature_file = os.path.join(NATURE_ASSETS, f"{nature_name}.mp3")
        
        # Kiểm tra xem file thiên nhiên có tồn tại trên máy không
        if os.path.exists(nature_file):
            mix_cmd = (
                f"ffmpeg -y -i '{temp_audio}' -i '{nature_file}' "
                f"-filter_complex \"[1:a]volume={args.ambient_vol}[bg];[0:a][bg]amix=inputs=2:duration=first\" "
                f"'{mixed_audio}'"
            )
            run_cmd(mix_cmd)
        else:
            print(f"⚠️ Cảnh báo: Không tìm thấy file {nature_file}. Sẽ bỏ qua tiếng thiên nhiên.")
            mixed_audio = temp_audio
    else:
        mixed_audio = temp_audio

    # 5. Hậu kỳ & Đóng dấu Watermark (Module 5)
    final_video = os.path.join(OUTPUT_DIR, "final_video.mp4")
    
    if args.wm_type == "Text":
        filter_str = f"drawtext=text='{args.wm_val}':x=w-tw-20:y=h-th-20:fontsize=30:fontcolor=white:shadowcolor=black:shadowx=2:shadowy=2"
        run_cmd(f"ffmpeg -y -i '{raw_video}' -i '{mixed_audio}' -map 0:v -map 1:a -c:v libx264 -shortest "
                f"-vf \"{filter_str}\" '{final_video}'")
    else:
        logo_path = os.path.join(SAMPLES, args.wm_val)
        run_cmd(f"ffmpeg -y -i '{raw_video}' -i '{mixed_audio}' -i '{logo_path}' -map 0:v -map 1:a "
                f"-filter_complex \"[0:v][2:v]overlay=W-w-20:H-h-20\" -c:v libx264 -shortest '{final_video}'")

    print(f"✅ QUY TRÌNH KẾT THÚC! File xuất ra tại: {final_video}")
