# 📸 Snap & Explain

An AI-powered visual tutor that analyzes photos of homework, diagrams, or everyday objects and explains them step by step.

## ✨ Features
- **Photo Analysis:** Upload any PNG or JPG image and ask questions about it.
- **Child-Safe Filtering:** Built-in dual-layer safety check before processing images.
- **Session History & Export:** Review past Q&As and download them as a `.txt` file.
- **Cross-Platform Installers:** Available for Windows, Android, iOS, and Web.

## 📥 Device Installation Guide

### 🪟 Windows (.exe)
1. Go to the **Releases** panel on the right side of this GitHub repository.
2. Under **Assets**, download **`SnapAndExplain-Windows.exe`**.
3. Double-click the file to launch the app directly (no Python installation needed).

### 🤖 Android (.apk)
1. Open the **Releases** panel on the right side of this page on your Android device.
2. Download **`app-release.apk`** under **Assets**.
3. Open your **Downloads** folder, tap the `.apk` file, allow **Install from unknown sources** if prompted, and tap **Install**.

### 🍎 iOS (.ipa)
1. Download **`SnapAndExplain-iOS.ipa`** from the **Releases** panel onto your Mac or Windows PC.
2. Install **Sideloadly** or **AltStore** on your computer and connect your iPhone via USB.
3. Drag the `.ipa` file into the sideloading tool, sign it with your Apple ID, and click **Start**.
4. On your iPhone, go to **Settings > General > VPN & Device Management**, tap your Apple ID, and select **Trust**.

### 💻 Run Locally from Source
```bash
pip install -r requirements.txt
streamlit run app.py
