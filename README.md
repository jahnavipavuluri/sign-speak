# Sign Speak — Bridge the Silence

A real-time, bilingual sign language translation web app that bridges communication between deaf/mute and hearing people — powered by MediaPipe and Flask.

---

## 🚀 Features

### 🤟 Deaf / Mute Mode
- Real-time ASL hand gesture detection via webcam
- Auto-detects location → outputs speech in local Indian language
- Text display + Speech output
- Quick common phrases library
- Emergency SOS button
- Conversation history

### 💬 Normal Person Mode
- Type or speak your message
- Converts text to sign language gesture display
- Speed control for gesture animation
- Speech recognition input
- Full conversation history

### 📖 Gesture Guide
- Complete ASL alphabet reference
- Tips for better detection accuracy

---

## 🧠 Tech Stack

| Technology | Purpose |
|------------|---------|
| Python | Core language |
| Flask | Web framework |
| MediaPipe | Hand landmark detection |
| OpenCV | Webcam video processing |
| pyttsx3 | Text-to-speech engine |
| HTML / CSS / JS | Dark neon frontend UI |

---

## ⚙️ Installation & Setup

```bash
git clone https://github.com/jahnavipavuluri/sign-speak.git
cd sign-speak
pip install -r requirements.txt
py -3.11 app.py
```

Open browser at `http://127.0.0.1:5002`

---

## 🗂️ Project Structure

```
sign-speak/
├── app.py                  # Flask app + MediaPipe detection
├── requirements.txt
├── README.md
└── templates/
    ├── index.html          # Pictorial home — mode selection
    ├── deaf.html           # Deaf/Mute mode
    ├── normal.html         # Normal person mode
    └── guide.html          # ASL gesture guide
```

---

## 👩‍💻 Developed By

**Pavuluri Jahnavi**  
B.Tech CSE — KKR & KSR Institute of Technology and Sciences  
GitHub: [github.com/jahnavipavuluri](https://github.com/jahnavipavuluri)
