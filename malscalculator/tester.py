import speech_recognition as sr

def test_microphone():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300 
    recognizer.dynamic_energy_threshold = True
    
    with sr.Microphone() as source:
        print("\n--- MIC TESTER ACTIVE ---")
        print("Say a math problem naturally (e.g., 'Anju kootal naalu')")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
            
            # Testing Indian English model
            speech = recognizer.recognize_google(audio, language="en-IN") 
            print(f"\n[RAW GOOGLE OUTPUT]: '{speech}'")
            print("-" * 25)
            
        except sr.UnknownValueError:
            print("\n[ERROR]: Google couldn't understand the audio at all. (Speak louder or check mic)")
        except Exception as e:
            print(f"\n[ERROR]: {e}")

if __name__ == "__main__":
    while True:
        test_microphone()