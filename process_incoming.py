import subprocess, sys, os, json
from datetime import datetime
from make_thumbnail import make_thumbnail, PRESETS as THUMB_PRESETS

BINAURAL_MAP = {
    "relax":"theta_6hz","sleep":"delta_2hz","focus":"alpha_10hz",
    "meditate":"theta_4hz","morning":"alpha_8hz","deep_sleep":"delta_2hz",
    "campfire":"theta_6hz","river_flow":"alpha_10hz",
}
THUMB_MAP = {
    "relax":"theta_6hz","sleep":"delta_2hz","focus":"alpha_10hz",
    "meditate":"theta_6hz","morning":"alpha_10hz","deep_sleep":"delta_2hz",
    "campfire":"theta_6hz","river_flow":"alpha_10hz",
}
AUDIO_EXTS = {".mp3",".wav",".ogg",".flac",".m4a",".aac"}
VIDEO_EXTS = {".mp4",".mov",".avi",".mkv",".webm"}
WM = "/home/tranmanhduy0907/audio-factory/assets/watermark.png"

def run(cmd, label):
    print(f"  ▶ {label}...")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"  ❌ {label}: {r.stderr[-400:]}")
        sys.exit(1)
    print(f"  ✅ {label} xong")
    return r

def get_dur(f):
    r = subprocess.run(["ffprobe","-v","quiet","-print_format","json","-show_format",f],
                       capture_output=True, text=True)
    try: return float(json.loads(r.stdout)["format"]["duration"])
    except: return 60.0

def ensure_binaural(preset, duration_min):
    key = BINAURAL_MAP.get(preset, "theta_6hz")
    f = f"output/{key}_{duration_min}min.wav"
    if not os.path.exists(f):
        run(["python3","binaural.py",key,str(duration_min)], f"Binaural {key}")
    else:
        print(f"  ✅ Binaural đã có")
    return f

def ensure_thumbnail(preset):
    key = THUMB_MAP.get(preset, "theta_6hz")
    f = f"thumbnails/{key}.jpg"
    if not os.path.exists(f):
        h,s,freq,t = THUMB_PRESETS[key]
        make_thumbnail(h,s,freq,f,t)
    else:
        print(f"  ✅ Thumbnail đã có")
    return f

def add_watermark(src, dst, duration_sec=0):
    """Chỉ thêm watermark, không đổi nội dung"""
    t_arg = ["-t", str(duration_sec)] if duration_sec > 0 else []
    if os.path.exists(WM):
        vf = f"movie={WM}[wm];[in][wm]overlay=W-w-20:H-h-20[out]"
        run(["ffmpeg","-y","-i",src] + t_arg + [
            "-vf", vf, "-c:a","copy",
            "-movflags","+faststart", dst
        ], "Watermark")
    else:
        run(["ffmpeg","-y","-i",src] + t_arg + [
            "-c","copy","-movflags","+faststart", dst
        ], "Copy (không có watermark)")

def loop_video(src, duration_sec, dst):
    src_dur = get_dur(src)
    loops = int(duration_sec / src_dur) + 2
    print(f"  File gốc: {src_dur:.1f}s → loop {loops}x → {duration_sec//60:.0f} phút")
    run(["ffmpeg","-y",
         "-stream_loop",str(loops),"-i",src,
         "-t",str(duration_sec),
         "-c:v","libx264","-preset","ultrafast","-crf","23",
         "-c:a","aac","-b:a","192k",
         "-pix_fmt","yuv420p","-movflags","+faststart", dst
    ], "Loop video")

def loop_audio(src, duration_sec, dst):
    src_dur = get_dur(src)
    loops = int(duration_sec / src_dur) + 2
    run(["ffmpeg","-y",
         "-stream_loop",str(loops),"-i",src,
         "-t",str(duration_sec),
         "-ar","44100","-ac","2", dst
    ], "Loop audio")

def process(file_path, preset="relax", duration_min=60, mode="loop_binaural"):
    if not os.path.exists(file_path):
        print(f"❌ Không tìm thấy: {file_path}"); sys.exit(1)

    ext = os.path.splitext(file_path)[1].lower()
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    start = datetime.now()
    duration_sec = duration_min * 60
    base = os.path.splitext(os.path.basename(file_path))[0]

    for d in ["output","thumbnails","videos/output","videos/incoming"]:
        os.makedirs(d, exist_ok=True)

    print(f"\n{'='*55}")
    print(f"🎬 PROCESS: {os.path.basename(file_path)}")
    print(f"   Mode  : {mode}")
    print(f"   Preset: {preset} | Duration: {duration_min} phút")
    print(f"{'='*55}\n")

    output = f"videos/output/{base}_{preset}_{ts}.mp4"

    # ── CHẾ ĐỘ 1: Chỉ watermark ──────────────────────────
    if mode == "watermark_only":
        print("[1/1] Thêm watermark...")
        add_watermark(file_path, output)

    # ── CHẾ ĐỘ 2: Loop + watermark ───────────────────────
    elif mode == "loop_only":
        print(f"[1/2] Loop video → {duration_min} phút...")
        tmp = f"output/tmp_loop_{ts}.mp4"
        if ext in VIDEO_EXTS:
            loop_video(file_path, duration_sec, tmp)
        else:
            # Audio → cần thumbnail
            looped_audio = f"output/tmp_audio_{ts}.wav"
            loop_audio(file_path, duration_sec, looped_audio)
            thumb = ensure_thumbnail(preset)
            run(["ffmpeg","-y",
                 "-loop","1","-i",thumb,"-i",looped_audio,
                 "-c:v","libx264","-tune","stillimage","-preset","ultrafast","-crf","28",
                 "-c:a","aac","-b:a","192k",
                 "-shortest","-pix_fmt","yuv420p","-movflags","+faststart",
                 "-t",str(duration_sec), tmp
            ], "Render MP4 từ audio")
            os.remove(looped_audio)

        print("[2/2] Thêm watermark...")
        add_watermark(tmp, output)
        os.remove(tmp)

    # ── CHẾ ĐỘ 3: Loop + binaural + watermark ────────────
    else:  # loop_binaural (mặc định)
        tmp_loop = f"output/tmp_loop_{ts}.mp4"
        tmp_mixed = f"output/tmp_mixed_{ts}.mp4"

        if ext in VIDEO_EXTS:
            print(f"[1/3] Loop video → {duration_min} phút...")
            loop_video(file_path, duration_sec, tmp_loop)

            print("[2/3] Mix binaural beats...")
            binaural = ensure_binaural(preset, duration_min)
            probe = subprocess.run(["ffprobe","-v","quiet","-select_streams","a",
                                    "-show_streams",file_path], capture_output=True, text=True)
            has_audio = len(probe.stdout.strip()) > 0
            if has_audio:
                run(["ffmpeg","-y","-i",tmp_loop,"-i",binaural,
                     "-filter_complex","[0:a]volume=0.70[orig];[1:a]volume=0.30[bin];[orig][bin]amix=inputs=2:duration=shortest[outa]",
                     "-map","0:v","-map","[outa]",
                     "-c:v","copy","-c:a","aac","-b:a","192k",
                     "-t",str(duration_sec),"-movflags","+faststart", tmp_mixed
                ], "Mix video+audio+binaural")
            else:
                run(["ffmpeg","-y","-i",tmp_loop,"-i",binaural,
                     "-map","0:v","-map","1:a",
                     "-c:v","copy","-c:a","aac","-b:a","192k",
                     "-t",str(duration_sec),"-movflags","+faststart", tmp_mixed
                ], "Ghép video+binaural")
            os.remove(tmp_loop)

        else:  # Audio file
            print(f"[1/3] Loop audio → {duration_min} phút...")
            looped_audio = f"output/tmp_audio_{ts}.wav"
            loop_audio(file_path, duration_sec, looped_audio)

            print("[2/3] Mix binaural beats...")
            binaural = ensure_binaural(preset, duration_min)
            mixed_audio = f"output/tmp_mix_{ts}.mp3"
            run(["ffmpeg","-y","-i",looped_audio,"-i",binaural,
                 "-filter_complex","[0:a]volume=0.72[nat];[1:a]volume=0.28[bin];[nat][bin]amix=inputs=2:duration=shortest[out]",
                 "-map","[out]","-t",str(duration_sec),
                 "-ar","44100","-ac","2","-codec:a","libmp3lame","-b:a","192k", mixed_audio
            ], "Mix audio+binaural")
            os.remove(looped_audio)

            thumb = ensure_thumbnail(preset)
            run(["ffmpeg","-y",
                 "-loop","1","-i",thumb,"-i",mixed_audio,
                 "-c:v","libx264","-tune","stillimage","-preset","ultrafast","-crf","28",
                 "-c:a","aac","-b:a","192k",
                 "-shortest","-pix_fmt","yuv420p","-movflags","+faststart",
                 "-t",str(duration_sec), tmp_mixed
            ], "Render MP4")
            os.remove(mixed_audio)

        print("[3/3] Thêm watermark...")
        add_watermark(tmp_mixed, output)
        os.remove(tmp_mixed)

    elapsed = int((datetime.now()-start).total_seconds())
    size_mb = round(os.path.getsize(output)/(1024*1024), 1)
    meta = {
        "source_file":file_path,"mode":mode,"preset":preset,
        "duration_min":duration_min,"video_file":output,
        "size_mb":size_mb,"timestamp":ts,"elapsed_sec":elapsed
    }
    with open(output.replace(".mp4",".json"),"w") as f:
        json.dump(meta,f,ensure_ascii=False,indent=2)

    print(f"\n{'='*55}")
    print(f"🎉 HOÀN THÀNH! {output} ({size_mb}MB) {elapsed}s")
    print(f"{'='*55}\n")
    print("OUTPUT_JSON:"+json.dumps(meta))

    # --- BƯỚC 3: AUTO UPLOAD TO GDRIVE ---
    print(f"🚀 Đang đẩy {output} lên Google Drive...")
    remote_dest = "gdrive:AI_Factory_Uploads"
    rclone_cmd = ["rclone", "copy", output, remote_dest, "--bwlimit", "8M", "--drive-chunk-size", "16M"]
    r_upload = subprocess.run(rclone_cmd)
    
    if r_upload.returncode == 0:
        print(f"✅ Đã tải lên Drive thành công!")
    else:
        print(f"❌ Lỗi khi upload lên Drive.")
    # --------------------------------------
    

    # --- BƯỚC 4: TRIGGER YOUTUBE UPLOAD ---
    # Lấy File ID từ rclone (hoặc dùng mẹo tìm file theo tên)
    # Ở đây chúng ta giả định bạn sẽ dùng n8n để lấy ID hoặc quét Drive định kỳ.
    # Cách đơn giản nhất: Gửi Webhook báo cho n8n rằng file đã sẵn sàng.
    
    print(f"📢 Đã xong Pipeline. Gửi tín hiệu cho Apps Script...")
    # Bạn thay URL Web App của Apps Script vào đây sau khi Deploy
    GAS_URL = "URL_APPS_SCRIPT_CỦA_BẠN" 
    
    # Payload này sẽ kích hoạt script bạn vừa dán ở trên
    # Lưu ý: Bạn cần tìm cách lấy File ID từ Drive (n8n làm việc này rất tốt)
    
    return meta



if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 process_incoming.py <file> [preset] [duration_min] [mode]")
        print("  mode: watermark_only | loop_only | loop_binaural (default)")
        sys.exit(1)
    process(
        sys.argv[1],
        sys.argv[2] if len(sys.argv)>2 else "relax",
        int(sys.argv[3]) if len(sys.argv)>3 else 60,
        sys.argv[4] if len(sys.argv)>4 else "loop_binaural"
    )