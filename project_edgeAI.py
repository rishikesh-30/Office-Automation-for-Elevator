import cv2
import speech_recognition as sr
import time
import re

# only 0–7 supported now
VALID_FLOORS = set(range(0, 8))
word_to_num = {
    "zero": 0, "one": 1, "two": 2, "three": 3,
    "four": 4, "five": 5, "six": 6, "seven": 7
}

def detect_person():
    print("[Camera] Scanning for person...")
    cap = cv2.VideoCapture(0)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to read from camera.")
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)
        cv2.putText(frame, "Press 'q' to quit", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)
        if len(faces) > 0:
            print("Person detected. Opening elevator door...7")
            cap.release()
            cv2.destroyAllWindows()
            return
        cv2.imshow('Elevator Camera', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("Exiting camera...")
            break
    cap.release()
    cv2.destroyAllWindows()
    exit(0)

def extract_floor_number(text):
    text = re.sub(r'[^\w\s]', '', text.lower().strip())
    for token in text.split():
        if token.isdigit():
            return int(token)
        if token in word_to_num:
            return word_to_num[token]
    return None

def listen_for_floor():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)
        print("Which floor? (0–7)")
        try:
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=6)
        except sr.WaitTimeoutError:
            print("No speech detected.")
            return None

    try:
        text = recognizer.recognize_google(audio)
        floor = extract_floor_number(text)
        if floor is None:
            print("Could not detect a number.")
            return None
        if floor not in VALID_FLOORS:
            print(f"Invalid floor number: {floor}. Please choose between 0 and 7.")
            return None
        return floor
    except sr.UnknownValueError:
        print("Could not understand.")
    except sr.RequestError:
        print("Recognition service error.")
    return None

def confirm_floor(floor):
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        print(f"Confirm floor {floor}? Say 'yes' or 'no'")
        try:
            audio = recognizer.listen(source, timeout=6, phrase_time_limit=3)
        except sr.WaitTimeoutError:
            print("No confirmation heard.")
            return False

    try:
        text = recognizer.recognize_google(audio).lower()
        return "yes" in text
    except:
        print("Confirmation error.")
    return False

def move_elevator(floor):
    print(f"Moving to floor {floor}...")
    for i in range(floor + 1):
        print(f"Floor {i}")
        time.sleep(1)
    print("Arrived. Elevator door opening.")

if __name__ == "__main__":
    detect_person()
    retries = 0
    MAX_RETRIES = 3
    while retries < MAX_RETRIES:
        floor = listen_for_floor()
        if floor is None:
            retries += 1
            continue
        if confirm_floor(floor):
            move_elevator(floor)
            break
        print("Let's try again.")
        retries += 1

    if retries >= MAX_RETRIES:
        print("Too many failed attempts. Exiting.")
