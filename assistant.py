import datetime
import os
import platform
import subprocess
import webbrowser

import pyjokes
import pyttsx3
import speech_recognition as sr
import wikipedia

engine = pyttsx3.init()
engine.setProperty("rate", 175)


def speak(text: str) -> None:
    print(f"Assistant: {text}")
    engine.say(text)
    engine.runAndWait()


def take_command(timeout: int = 5, phrase_time_limit: int = 8) -> str:
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.pause_threshold = 0.8
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = recognizer.listen(
                source, timeout=timeout, phrase_time_limit=phrase_time_limit
            )
        except sr.WaitTimeoutError:
            return ""

    try:
        print("Recognizing...")
        query = recognizer.recognize_google(audio)
        print(f"You: {query}")
        return query.lower().strip()
    except sr.UnknownValueError:
        return ""
    except sr.RequestError:
        speak("Speech service is unavailable right now.")
        return ""


def open_notepad() -> None:
    system = platform.system()
    if system == "Windows":
        subprocess.Popen(["notepad.exe"])
    elif system == "Darwin":
        subprocess.Popen(["open", "-a", "TextEdit"])
    else:
        for editor in ("gedit", "mousepad", "xdg-open"):
            try:
                subprocess.Popen([editor])
                return
            except FileNotFoundError:
                continue


def greet_user() -> None:
    hour = datetime.datetime.now().hour
    if hour < 12:
        greeting = "Good morning!"
    elif hour < 18:
        greeting = "Good afternoon!"
    else:
        greeting = "Good evening!"
    speak(f"{greeting} How can I help you?")


def run_assistant() -> None:
    greet_user()

    while True:
        query = take_command()
        if not query:
            continue

        if "time" in query:
            current_time = datetime.datetime.now().strftime("%I:%M %p")
            speak(f"The time is {current_time}")

        elif "date" in query:
            current_date = datetime.datetime.now().strftime("%B %d, %Y")
            speak(f"Today is {current_date}")

        elif "open youtube" in query:
            speak("Opening YouTube")
            webbrowser.open("https://www.youtube.com/")

        elif "open google" in query:
            speak("Opening Google")
            webbrowser.open("https://www.google.com/")

        elif "open notepad" in query or "open editor" in query:
            speak("Opening editor")
            open_notepad()

        elif "wikipedia" in query:
            topic = query.replace("wikipedia", "").strip()
            if not topic:
                speak("What topic should I search on Wikipedia?")
                topic = take_command()
            if topic:
                speak(f"Searching Wikipedia for {topic}")
                try:
                    summary = wikipedia.summary(topic, sentences=2)
                    speak(summary)
                except Exception:
                    speak("Sorry, I could not find a summary for that.")

        elif "joke" in query:
            speak(pyjokes.get_joke())

        elif "screenshot" in query:
            try:
                import pyautogui

                filename = f"screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                pyautogui.screenshot().save(os.path.abspath(filename))
                speak(f"Saved {filename}")
            except ImportError:
                speak("Install pyautogui to take screenshots.")

        elif "exit" in query or "quit" in query or "bye" in query:
            speak("Goodbye!")
            break

        else:
            speak("I didn't catch that command.")


if __name__ == "__main__":
    run_assistant()
