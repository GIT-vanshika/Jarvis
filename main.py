import speech_recognition as sr
import webbrowser
import pyttsx3
import musicLibrary
import requests
import datetime
import config
import google.generativeai as genai
import pyscreenshot

# Configure the Gemini API
genai.configure(api_key=config.GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

recognizer = sr.Recognizer()
engine = pyttsx3.init()
newsApi = "221cbd61c22a46c29b00755b68863e89"
listening = True

def speak(text):
    engine.say(text)
    engine.runAndWait()

def get_greeting():
    current_hour = datetime.datetime.now().hour
    if 5 <= current_hour < 12:
        return "Good morning!"
    elif 12 <= current_hour < 18:
        return "Good afternoon!"
    elif 18 <= current_hour < 22:
        return "Good evening!"
    else:
        return "Good night!"

def greet_user():
    greeting = get_greeting()
    speak(greeting)

def call_gemini_api(prompt):
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"An error occurred while calling the Gemini API: {e}"
    
def take_image():
    image = pyscreenshot.grab()
    image.show()
    image.save("Vanshika.png")
    speak("Screenshot taken successfully")

def get_weather():
    speak("Please tell me the city, country, or state for the weather information.")
    try:
        with sr.Microphone() as source:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
            city_info = recognizer.recognize_google(audio)
            city_info = city_info.lower()
        
        speak(f"Fetching weather for {city_info}...")
        
        # Fetch weather details from the Weatherstack API
        url = f"http://api.weatherstack.com/current?access_key={config.YOUR_ACCESS_KEY}&query={city_info}"
        response = requests.get(url)
        data = response.json()

        if response.status_code == 200 and "current" in data:
            current_weather = data["current"]
            temperature = current_weather["temperature"]  # Corrected key
            description = current_weather["weather_descriptions"][0]
            speak(f"The current temperature in {city_info} is {temperature}°C with {description}.")
        else:
            speak("Sorry, I couldn't fetch the weather information.")
    except sr.UnknownValueError:
        speak("Sorry, I couldn't understand the city name. Please try again.")
    except requests.RequestException as e:
        speak(f"An error occurred while fetching weather information: {e}")
    except Exception as e:
        speak(f"An unexpected error occurred: {e}")




def processCommand(c):
    recognized = False
    if "open google" in c.lower():
        webbrowser.open("http://google.com")
        recognized = True
    elif "open youtube" in c.lower():
        webbrowser.open("http://youtube.com")
        recognized = True
    elif "open linkedin" in c.lower():
        webbrowser.open("http://linkedin.com")
        recognized = True
    elif "open instagram" in c.lower():
        webbrowser.open("http://instagram.com")
        recognized = True
    elif "open spotify" in c.lower():
        webbrowser.open("http://spotify.com")
        recognized = True
    elif "open ChatGPT" in c.lower():
        webbrowser.open("http://chatgpt.com")
        recognized = True
    elif c.lower().startswith("play"):
        song_name = ' '.join(c.lower().split()[1:])  # Handles cases like "play the song_name"
        song_name = song_name.strip().title()
        try:
            link = musicLibrary.Music[song_name]
            webbrowser.open(link)
            recognized = True
        except KeyError:
            speak("Sorry, I couldn't find the song in your library.")
    elif "news" in c.lower():
        try:
            r = requests.get(
                f"https://newsapi.org/v2/top-headlines?country=in&apiKey={newsApi}")
            if r.status_code == 200:
                data = r.json()
                articles = data.get('articles', [])
                for article in articles[:5]:  # Read out only the top 5 headlines
                    speak(article['title'])
                recognized = True
            else:
                speak("Sorry, I couldn't fetch the news.")
        except requests.RequestException as e:
            speak(f"An error occurred: {e}")
    elif "screenshot" in c.lower():
        take_image()
        recognized= True

    elif "weather" in c.lower():
        get_weather()
        recognized = True
    elif "stop" in c.lower():
        speak("Stopping. Goodbye!")
        global listening
        listening = False
        recognized = True

    # Fallback to Gemini API
    if not recognized:
        generated_text = call_gemini_api(c)
        speak(generated_text)

if __name__ == "__main__":
    greet_user()
    speak("How may I help you?")
    while listening:
        try:
            with sr.Microphone() as source:
                print("Listening...")
                audio = recognizer.listen(source, timeout=3, phrase_time_limit=3)
                word = recognizer.recognize_google(audio)
                if word.lower() == "jarvis":
                    speak("Yes?")
                    with sr.Microphone() as source:
                        print("jarvis Active...")
                        audio = recognizer.listen(source)
                        command = recognizer.recognize_google(audio)
                        processCommand(command)
        except sr.UnknownValueError:
            print("Sorry, I couldn't understand what you said.")
        except sr.RequestError as e:
            print(f"Could not request results; {e}")
        except Exception as e:
            print(f"Error: {e}")
    print("jarvis has stopped.")





