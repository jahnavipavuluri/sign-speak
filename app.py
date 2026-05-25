from flask import Flask, render_template, request, jsonify, session
import cv2
import numpy as np
import base64
import pyttsx3
import threading
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'signspeakkey2025'

# MediaPipe hands
try:
    import mediapipe as mp
    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
    hands = mp_hands.Hands(static_image_mode=False, max_num_hands=1,
                           min_detection_confidence=0.7, min_tracking_confidence=0.7)
    MEDIAPIPE_AVAILABLE = True
    print("✅ MediaPipe loaded!")
except Exception as e:
    print(f"❌ MediaPipe error: {e}")
    MEDIAPIPE_AVAILABLE = False
    hands = None

tts_lock = threading.Lock()

GESTURE_MAP = {
    'A': 'Fist with thumb out',
    'B': 'Four fingers up, thumb in',
    'C': 'Curved hand like C',
    'D': 'Index up, others curved',
    'E': 'All fingers bent',
    'F': 'Index and thumb touch',
    'G': 'Index points sideways',
    'H': 'Two fingers sideways',
    'I': 'Pinky up',
    'L': 'L shape - index and thumb',
    'O': 'All fingers form O',
    'V': 'Peace sign - two fingers up',
    'W': 'Three fingers up',
    'Y': 'Thumb and pinky out',
}

# Fix: Added more cities and districts
LOCATION_LANGUAGE = {
    'tamil nadu': {'lang': 'te', 'name': 'Tamil', 'tts_lang': 'ta-IN'},
    'chennai': {'lang': 'te', 'name': 'Tamil', 'tts_lang': 'ta-IN'},
    'coimbatore': {'lang': 'te', 'name': 'Tamil', 'tts_lang': 'ta-IN'},
    'andhra pradesh': {'lang': 'te', 'name': 'Telugu', 'tts_lang': 'te-IN'},
    'telangana': {'lang': 'te', 'name': 'Telugu', 'tts_lang': 'te-IN'},
    'hyderabad': {'lang': 'te', 'name': 'Telugu', 'tts_lang': 'te-IN'},
    'guntur': {'lang': 'te', 'name': 'Telugu', 'tts_lang': 'te-IN'},
    'vijayawada': {'lang': 'te', 'name': 'Telugu', 'tts_lang': 'te-IN'},
    'visakhapatnam': {'lang': 'te', 'name': 'Telugu', 'tts_lang': 'te-IN'},
    'tirupati': {'lang': 'te', 'name': 'Telugu', 'tts_lang': 'te-IN'},
    'nellore': {'lang': 'te', 'name': 'Telugu', 'tts_lang': 'te-IN'},
    'kurnool': {'lang': 'te', 'name': 'Telugu', 'tts_lang': 'te-IN'},
    'kerala': {'lang': 'ml', 'name': 'Malayalam', 'tts_lang': 'ml-IN'},
    'kochi': {'lang': 'ml', 'name': 'Malayalam', 'tts_lang': 'ml-IN'},
    'karnataka': {'lang': 'kn', 'name': 'Kannada', 'tts_lang': 'kn-IN'},
    'bangalore': {'lang': 'kn', 'name': 'Kannada', 'tts_lang': 'kn-IN'},
    'bengaluru': {'lang': 'kn', 'name': 'Kannada', 'tts_lang': 'kn-IN'},
    'maharashtra': {'lang': 'mr', 'name': 'Marathi', 'tts_lang': 'mr-IN'},
    'mumbai': {'lang': 'mr', 'name': 'Marathi', 'tts_lang': 'mr-IN'},
    'pune': {'lang': 'mr', 'name': 'Marathi', 'tts_lang': 'mr-IN'},
    'gujarat': {'lang': 'gu', 'name': 'Gujarati', 'tts_lang': 'gu-IN'},
    'ahmedabad': {'lang': 'gu', 'name': 'Gujarati', 'tts_lang': 'gu-IN'},
    'west bengal': {'lang': 'bn', 'name': 'Bengali', 'tts_lang': 'bn-IN'},
    'kolkata': {'lang': 'bn', 'name': 'Bengali', 'tts_lang': 'bn-IN'},
    'delhi': {'lang': 'hi', 'name': 'Hindi', 'tts_lang': 'hi-IN'},
    'new delhi': {'lang': 'hi', 'name': 'Hindi', 'tts_lang': 'hi-IN'},
    'uttar pradesh': {'lang': 'hi', 'name': 'Hindi', 'tts_lang': 'hi-IN'},
    'rajasthan': {'lang': 'hi', 'name': 'Hindi', 'tts_lang': 'hi-IN'},
    'default': {'lang': 'en', 'name': 'English', 'tts_lang': 'en-IN'},
}

COMMON_PHRASES = [
    {"text": "Hello", "icon": "👋"},
    {"text": "Thank you", "icon": "🙏"},
    {"text": "Help me", "icon": "🆘"},
    {"text": "Where is hospital?", "icon": "🏥"},
    {"text": "I need water", "icon": "💧"},
    {"text": "Please call police", "icon": "🚔"},
    {"text": "I am lost", "icon": "📍"},
    {"text": "Good morning", "icon": "🌅"},
]

SIGN_IMAGES = {
    'A': '✊', 'B': '🖐️', 'C': '🤏', 'D': '👆', 'E': '🤙',
    'F': '👌', 'G': '👉', 'H': '✌️', 'I': '🤙', 'J': '🤙',
    'K': '✌️', 'L': '🤙', 'M': '✊', 'N': '✊', 'O': '👌',
    'P': '👇', 'Q': '👇', 'R': '✌️', 'S': '✊', 'T': '✊',
    'U': '✌️', 'V': '✌️', 'W': '🖖', 'X': '☝️', 'Y': '🤙', 'Z': '☝️'
}

conversation_history = []


def detect_gesture(landmarks):
    """Detect hand gesture from MediaPipe landmarks."""
    if not landmarks:
        return None
    lm = landmarks.landmark

    # Fingertip landmarks: thumb=4, index=8, middle=12, ring=16, pinky=20
    # Base landmarks: index=5, middle=9, ring=13, pinky=17
    thumb_tip = lm[4]
    index_tip = lm[8]
    middle_tip = lm[12]
    ring_tip = lm[16]
    pinky_tip = lm[20]

    index_base = lm[5]
    middle_base = lm[9]
    ring_base = lm[13]
    pinky_base = lm[17]
    wrist = lm[0]

    # Check which fingers are up (tip above base)
    index_up = index_tip.y < index_base.y
    middle_up = middle_tip.y < middle_base.y
    ring_up = ring_tip.y < ring_base.y
    pinky_up = pinky_tip.y < pinky_base.y
    thumb_up = thumb_tip.x < lm[3].x  # thumb extends sideways

    fingers_up = sum([index_up, middle_up, ring_up, pinky_up])

    # Gesture recognition rules
    if fingers_up == 0 and not thumb_up:
        return "S"  # Closed fist
    elif fingers_up == 0 and thumb_up:
        return "A"  # Fist with thumb
    elif fingers_up == 4:
        return "B"  # All four fingers up
    elif index_up and middle_up and not ring_up and not pinky_up:
        return "V"  # Peace / Victory
    elif index_up and not middle_up and not ring_up and not pinky_up:
        return "D"  # Index only
    elif not index_up and not middle_up and not ring_up and pinky_up:
        return "I"  # Pinky only
    elif fingers_up == 3 and index_up and middle_up and ring_up:
        return "W"  # Three fingers
    elif fingers_up == 2 and ring_up and pinky_up:
        return "H"
    elif index_up and pinky_up and not middle_up and not ring_up:
        return "Y"  # Rock sign / Y
    else:
        return "?"


def speak_text(text):
    """Speak text using pyttsx3."""
    def _speak():
        with tts_lock:
            try:
                engine = pyttsx3.init()
                engine.setProperty('rate', 150)
                engine.say(text)
                engine.runAndWait()
                engine.stop()
            except Exception as e:
                print(f"TTS Error: {e}")
    threading.Thread(target=_speak, daemon=True).start()


def get_location_language(location_text):
    """Get language info based on location."""
    location_lower = location_text.lower().strip()
    # Direct match first
    if location_lower in LOCATION_LANGUAGE:
        return LOCATION_LANGUAGE[location_lower]
    # Partial match
    for key, lang_info in LOCATION_LANGUAGE.items():
        if key in location_lower or location_lower in key:
            return lang_info
    return LOCATION_LANGUAGE['default']


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/deaf')
def deaf():
    location = request.args.get('location', 'default')
    lang_info = get_location_language(location)
    return render_template('deaf.html', lang_info=lang_info,
                           common_phrases=COMMON_PHRASES, location=location)


@app.route('/normal')
def normal():
    return render_template('normal.html', sign_images=SIGN_IMAGES)


@app.route('/guide')
def guide():
    return render_template('guide.html', sign_images=SIGN_IMAGES, gesture_map=GESTURE_MAP)


@app.route('/process_frame', methods=['POST'])
def process_frame():
    """Process webcam frame and detect hand gesture."""
    data = request.json
    image_data = data.get('image', '').split(',')[1]
    image_bytes = base64.b64decode(image_data)
    np_arr = np.frombuffer(image_bytes, np.uint8)
    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    gesture = None

    if MEDIAPIPE_AVAILABLE and hands:
        try:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = hands.process(rgb)
            if result.multi_hand_landmarks:
                for hand_landmarks in result.multi_hand_landmarks:
                    gesture = detect_gesture(hand_landmarks)
                    mp_drawing.draw_landmarks(
                        frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
        except Exception as e:
            print(f"Detection error: {e}")

    _, buffer = cv2.imencode('.jpg', frame)
    processed = base64.b64encode(buffer).decode('utf-8')
    return jsonify({
        'gesture': gesture,
        'image': f'data:image/jpeg;base64,{processed}',
        'mediapipe': MEDIAPIPE_AVAILABLE
    })


@app.route('/speak', methods=['POST'])
def speak():
    text = request.json.get('text', '')
    if text:
        speak_text(text)
    return jsonify({'status': 'speaking'})


@app.route('/add_to_history', methods=['POST'])
def add_to_history():
    data = request.json
    entry = {
        'mode': data.get('mode', 'deaf'),
        'text': data.get('text', ''),
        'time': datetime.now().strftime('%H:%M'),
        'icon': '🤟' if data.get('mode') == 'deaf' else '💬'
    }
    conversation_history.append(entry)
    if len(conversation_history) > 50:
        conversation_history.pop(0)
    return jsonify({'status': 'ok'})


@app.route('/get_history')
def get_history():
    return jsonify(conversation_history)


@app.route('/clear_history', methods=['POST'])
def clear_history():
    conversation_history.clear()
    return jsonify({'status': 'cleared'})


@app.route('/text_to_signs', methods=['POST'])
def text_to_signs():
    text = request.json.get('text', '').upper()
    signs = []
    for char in text:
        if char in SIGN_IMAGES:
            signs.append({'char': char, 'emoji': SIGN_IMAGES[char]})
        elif char == ' ':
            signs.append({'char': ' ', 'emoji': '⬜'})
    return jsonify({'signs': signs})


if __name__ == '__main__':
    app.run(debug=True, port=5002)
