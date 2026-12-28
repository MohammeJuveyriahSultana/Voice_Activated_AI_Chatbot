import speech_recognition as sr
import pyttsx3
import wikipediaapi
import webbrowser
import datetime
import os
import re
import threading
from urllib.parse import quote_plus

print("Voice Activated AI Chatbot")

# FIXED: Create a new engine for every speak() call
def speak(text):
    print("Assistant:", text)
    try:
        engine = pyttsx3.init('sapi5')
        engine.setProperty('rate', 150)
        engine.setProperty('volume', 1.0)
        engine.say(str(text))
        engine.runAndWait()
        engine.stop()
    except Exception as e:
        print("Speech Error:", e)

def takeCommand():
    recognizer = sr.Recognizer()
    recognizer.pause_threshold = 0.8
    recognizer.dynamic_energy_threshold = True

    try:
        with sr.Microphone() as source:
            print("\nListening...")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=8)

        print("Recognizing...")
        query = recognizer.recognize_google(audio, language='en-IN')
        print("You said:", query)
        return query.lower()

    except sr.UnknownValueError:
        speak("Sorry, I could not understand.")
        return ""
    except sr.RequestError:
        speak("Speech recognition service is unavailable. Check your internet.")
        return ""
    except sr.WaitTimeoutError:
        return ""  # Don't speak every time, just listen again
    except OSError:
        speak("Microphone is not available.")
        return ""

def wishMe():
    hour = datetime.datetime.now().hour
    if hour < 12:
        speak("Good morning!")
    elif hour < 18:
        speak("Good afternoon!")
    else:
        speak("Good evening!")
    speak("Welcome! How can I help you?")

def searchGoogle(query):
    search_query = query.replace("search", "", 1).strip()
    if not search_query:
        speak("What should I search?")
        return
    webbrowser.open("https://www.google.com/search?q=" + quote_plus(search_query))
    speak(f"Searching Google for {search_query}")

def openWebsite(query):
    sites = {
        "google": "https://www.google.com",
        "youtube": "https://www.youtube.com",
        "github": "https://github.com",
        "gmail": "https://mail.google.com",
        "chatgpt": "https://chatgpt.com",
        "chat gpt": "https://chatgpt.com",
    }
    for name, url in sites.items():
        if name in query:
            webbrowser.open(url)
            speak(f"Opening {name}.")
            return
    speak("Sorry, website not available.")

def searchWikipedia(query):
    search_query = query.strip()
    if not search_query:
        speak("What should I search on Wikipedia?")
        return
    try:
        speak("Searching Wikipedia...")
        wiki = wikipediaapi.Wikipedia(
            user_agent="VoiceActivatedAIChatbot/1.0 (student project)",
            language="en"
        )
        page = wiki.page(search_query)
        if page.exists():
            # Speak only first 2 sentences, otherwise it speaks for too long
            summary = ". ".join(page.summary.split(". ")[:2]) + "."
            speak(summary)
        else:
            speak("Sorry, I could not find information on Wikipedia.")
    except Exception as e:
        print("Wikipedia Error:", e)
        speak("Something went wrong while searching Wikipedia.")

def openApplication(query):
    if "notepad" in query:  # lowercase, because query is lowercase
        os.system("start notepad")
        speak("Opening Notepad.")
    elif "calculator" in query:
        os.system("start calc")
        speak("Opening Calculator.")
    elif "lock" in query:
        speak("Locking your computer.")
        os.system("rundll32.exe user32.dll,LockWorkStation")
    else:
        speak("Application not available.")

def writeNote(query):
    note = query.replace("write a note", "").replace("write note", "").strip()
    if not note:
        speak("What should I write? Say, write a note, and then your note.")
        return
    with open("notes.txt", "a", encoding="utf-8") as file:
        file.write(note + "\n")
    speak("Your note has been saved successfully.")

def readNotes():
    try:
        with open("notes.txt", "r", encoding="utf-8") as file:
            notes = file.read().strip()
        if notes:
            speak("Here are your saved notes.")
            speak(notes)
        else:
            speak("You have no saved notes.")
    except FileNotFoundError:
        speak("You have no saved notes.")

def setReminder(query):
    match = re.search(r"remind me in (\d+) (seconds?|minutes?) to (.+)", query)
    if match:
        number = int(match.group(1))
        unit = match.group(2)
        message = match.group(3)
        delay = number * 60 if "minute" in unit else number
        speak(f"Reminder set for {number} {unit}.")
        threading.Timer(delay, lambda: speak("Reminder! " + message)).start()
    else:
        speak("Please say, remind me in 10 seconds to drink water.")

def handleCommands(query):
    if query == "":
        return

    # Check specific commands FIRST, general "open" and "search" LAST
    if "exit" in query or "stop" in query or "goodbye" in query:
        speak("Goodbye! Have a nice day.")
        return "exit"

    elif "wikipedia" in query:
        searchWikipedia(query.replace("search wikipedia for", "")
                             .replace("search wikipedia", "")
                             .replace("wikipedia", ""))

    elif "notepad" in query or "calculator" in query or "lock computer" in query:
        openApplication(query)

    elif "write a note" in query or "write note" in query:
        writeNote(query)

    elif "read my notes" in query or "give me notes" in query or "show notes" in query:
        readNotes()

    elif "remind me in" in query:
        setReminder(query)

    elif "time" in query:
        speak("The current time is " + datetime.datetime.now().strftime("%I:%M %p"))

    elif "date" in query or "today" in query:
        speak("Today is " + datetime.datetime.now().strftime("%d %B %Y"))

    elif "your name" in query:
        speak("I am your voice activated AI chatbot.")

    elif "how are you" in query:
        speak("I am doing great. Thank you for asking!")

    elif query.startswith("hello") or query.startswith("hi"):
        speak("Hello! How can I help you?")

    elif "open" in query:
        openWebsite(query)

    elif "search" in query:
        searchGoogle(query)

    else:
        speak("Sorry, I didn't understand that command. Please try again.")

def main():
    wishMe()
    while True:
        query = takeCommand()
        if handleCommands(query) == "exit":
            break

if __name__ == "__main__":
    main()