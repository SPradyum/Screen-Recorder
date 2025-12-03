# 🎥 Screen Recorder PRO
### Record Screen + Microphone Audio with a Modern Python UI

---

## 📝 Overview
**Screen Recorder PRO** is a lightweight and modern desktop screen-recording application built with **Python**.  
It allows users to **record fullscreen video**, capture **microphone audio**, and merge them into a final saved file using **FFmpeg** — all inside an elegant UI created with **CustomTkinter**.

Unlike heavy alternatives that depend on MoviePy or OpenCV, this project uses **MSS + ImageIO + SoundDevice**, providing **high performance and fast processing**.

---

## ✨ Features
- 🎥 Fullscreen recording
- 🎤 Microphone audio recording (toggle option)
- ⚡ Ultra-fast screen capture using *MSS*
- 🔉 Audio waveform capture using *SoundDevice*
- 🧠 Smart merge using *FFmpeg* (no MoviePy or OpenCV)
- 🕒 Live recording timer
- 🎛 Change FPS (15 / 24 / 30 / 60)
- 🌓 Modern dark UI built with **CustomTkinter**
- 💾 Custom save directory selector
- 🔧 Lightweight, no lag, no frame drop

---

## 📦 Installation

### **1. Install Python dependencies**
```bash
pip install customtkinter mss imageio sounddevice soundfile numpy pyautogui
```

---
## 🧠 Tech Stack

| Component        | Library              |
| ---------------- | -------------------- |
| User Interface   | CustomTkinter        |
| Screen Capture   | MSS                  |
| Video Encoding   | ImageIO              |
| Audio Capture    | SoundDevice          |
| Audio Storage    | SoundFile            |
| A/V Merging      | FFmpeg               |
| System & Threads | threading, pyautogui |

---
## 🚀 Planned Enhancements

- 📍 Selectable screen region capture
- 🎥 Webcam overlay mode (PIP)
- 🔊 Internal/System audio capture
- 🎚 Volume meter & visualizer
- ⌨ Keyboard shortcuts (Start/Stop)
- 📦 EXE packaging & installer
---
## 🤝 Contributing

Contributions and improvement suggestions are welcome! Create a PR or open an issue to propose features.
