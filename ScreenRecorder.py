import numpy as np
import customtkinter as ctk
import threading
import datetime
import sounddevice as sd
import soundfile as sf
import imageio
import time
import os
from tkinter import filedialog
import pyautogui

# ----------------- Global Variables -----------------
recording = False
audio_enabled = True
output_path = os.getcwd()

secs = 0
mins = 0
hrs = 0

audio_frames = []
audio_thread = None
current_timestamp = None  # shared for video+audio file naming

SAMPLE_RATE = 44100
CHANNELS = 2


# ----------------- Timer -----------------
def reset_time():
    global secs, mins, hrs
    secs = mins = hrs = 0
    timer_label.configure(text="00:00:00")


def timer_loop():
    global recording, secs, mins, hrs
    while recording:
        time.sleep(1)
        secs += 1
        if secs >= 60:
            secs = 0
            mins += 1
        if mins >= 60:
            mins = 0
            hrs += 1

        # Safely update UI from main thread
        app.after(0, lambda: timer_label.configure(
            text=f"{hrs:02d}:{mins:02d}:{secs:02d}"
        ))


# ----------------- Audio Recorder -----------------
def audio_callback(indata, frames, time_info, status):
    if status:
        print(status)
    audio_frames.append(indata.copy())


def record_audio():
    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype="int16",
        callback=audio_callback
    ):
        while recording:
            sd.sleep(100)


def save_audio(audio_path):
    if not audio_frames:
        return False
    audio_np = np.concatenate(audio_frames, axis=0)
    sf.write(audio_path, audio_np, SAMPLE_RATE)
    return True


# ----------------- Screen Recorder -----------------
def record_screen():
    global recording, current_timestamp

    # Use one timestamp for both audio & video files
    current_timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    video_filename = f"Recording_{current_timestamp}.mp4"
    video_path = os.path.join(output_path, video_filename)

    fps = int(fps_option.get())

    # Screen size
    screen_w, screen_h = pyautogui.size()

    # imageio with ffmpeg backend (internal), no external ffmpeg executable required
    writer = imageio.get_writer(
        video_path,
        fps=fps,
        macro_block_size=None  # avoid resizing/padding warnings
    )

    try:
        while recording:
            # Capture screen as RGB
            img = pyautogui.screenshot()
            frame = np.array(img)  # PIL screenshot gives RGB
            # frame shape: (H, W, 3), correct color order
            writer.append_data(frame)
            time.sleep(1 / fps)
    finally:
        writer.close()

    app.after(0, lambda: status_label.configure(
        text=f"Saved video: {video_filename}", text_color="cyan"
    ))


# ----------------- Control Handlers -----------------
def start_recording():
    global recording, audio_frames, audio_enabled, audio_thread

    if recording:
        return

    recording = True
    audio_frames = []
    audio_enabled = (audio_switch.get() == 1)

    status_label.configure(text="Recording...", text_color="skyblue")
    start_button.configure(state="disabled")
    stop_button.configure(state="normal")

    reset_time()

    # Start screen recording thread
    screen_thread = threading.Thread(target=record_screen, daemon=True)
    screen_thread.start()

    # Start audio recording thread if enabled
    if audio_enabled:
        audio_thread = threading.Thread(target=record_audio, daemon=True)
        audio_thread.start()
    else:
        audio_thread = None

    # Start timer thread
    timer_thread = threading.Thread(target=timer_loop, daemon=True)
    timer_thread.start()


def stop_recording():
    global recording, audio_thread, current_timestamp

    if not recording:
        return

    recording = False
    status_label.configure(text="Stopping...", text_color="yellow")

    # Wait for audio thread to finish cleanly
    if audio_thread is not None and audio_thread.is_alive():
        audio_thread.join()

    # Save audio if enabled
    if audio_enabled and current_timestamp is not None:
        audio_filename = f"Audio_{current_timestamp}.wav"
        audio_path = os.path.join(output_path, audio_filename)
        ok = save_audio(audio_path)
        if ok:
            status_label.configure(
                text=f"Saved: Recording_{current_timestamp}.mp4 + {audio_filename}",
                text_color="lime"
            )
        else:
            status_label.configure(
                text="Video saved, but no audio captured.",
                text_color="orange"
            )
    else:
        status_label.configure(
            text="Recording stopped (audio disabled).",
            text_color="orange"
        )

    start_button.configure(state="normal")
    stop_button.configure(state="disabled")


def browse_folder():
    global output_path
    folder = filedialog.askdirectory()
    if folder:
        output_path = folder
        folder_label.configure(text=output_path)


# ----------------- UI Setup -----------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

app = ctk.CTk()
app.title("Screen Recorder PRO (No FFmpeg)")
app.geometry("720x480")
app.resizable(False, False)

main_frame = ctk.CTkFrame(app, corner_radius=15)
main_frame.pack(fill="both", expand=True, padx=20, pady=20)

title_label = ctk.CTkLabel(
    main_frame,
    text="Screen Recorder PRO 🎥",
    font=("Segoe UI", 26, "bold")
)
title_label.pack(pady=10)

subtitle_label = ctk.CTkLabel(
    main_frame,
    text="Screen + Mic Audio (saved separately)",
    font=("Segoe UI", 14)
)
subtitle_label.pack(pady=5)

timer_label = ctk.CTkLabel(
    main_frame,
    text="00:00:00",
    font=("Consolas", 36, "bold")
)
timer_label.pack(pady=10)

control_frame = ctk.CTkFrame(main_frame, corner_radius=15)
control_frame.pack(pady=10)

# FPS selection
ctk.CTkLabel(control_frame, text="FPS:").grid(row=0, column=0, padx=10)
fps_option = ctk.CTkOptionMenu(control_frame, values=["15", "24", "30", "60"])
fps_option.set("30")
fps_option.grid(row=0, column=1, padx=10)

# Audio toggle
audio_switch = ctk.CTkSwitch(control_frame, text="Mic Audio")
audio_switch.grid(row=0, column=2, padx=10)
audio_switch.select()

buttons_frame = ctk.CTkFrame(main_frame)
buttons_frame.pack(pady=10)

start_button = ctk.CTkButton(
    buttons_frame,
    text="● START",
    fg_color="#ff1744",
    command=start_recording
)
start_button.grid(row=0, column=0, padx=20)

stop_button = ctk.CTkButton(
    buttons_frame,
    text="■ STOP",
    fg_color="#00c853",
    command=stop_recording,
    state="disabled"
)
stop_button.grid(row=0, column=1, padx=20)

folder_frame = ctk.CTkFrame(main_frame)
folder_frame.pack(pady=10, fill="x")

ctk.CTkLabel(folder_frame, text="Save To:").grid(row=0, column=0, padx=10)
folder_label = ctk.CTkLabel(folder_frame, text=output_path)
folder_label.grid(row=0, column=1, padx=20)

browse_button = ctk.CTkButton(folder_frame, text="Browse", command=browse_folder)
browse_button.grid(row=0, column=2, padx=10)

status_label = ctk.CTkLabel(
    main_frame,
    text="Ready to record...",
    font=("Segoe UI", 12)
)
status_label.pack(pady=10)

app.mainloop()
