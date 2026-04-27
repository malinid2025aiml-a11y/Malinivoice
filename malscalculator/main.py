from flask import Flask, render_template, jsonify, request
import math
import re
import unicodedata

app = Flask(__name__)

# --- 1. THE UNIVERSAL MATH PARSER ---
def parse_expression(text):
    # FORCE Unicode normalization so Chrome's Hindi perfectly matches Python's Hindi
    text = unicodedata.normalize('NFC', text)
    text = text.lower()
    
    # OBLITERATE all punctuation and invisible line breaks
    for char in ["।", "|", ".", ",", "?", "!", ";", ":", "\n", "\t"]:
        text = text.replace(char, " ")
        
    # THE NUCLEAR OVERRIDE (Ignores spaces completely)
    # THE NUCLEAR OVERRIDE (Now with Trigonometry!)
    # THE NUCLEAR OVERRIDE (Now with Hinglish Operators!)
    # THE NUCLEAR OVERRIDE (Hindi, Kannada, Malayalam Native Scripts)
    direct_override = {
        # --- HINDI ---
        "एक": "1", "दो": "2", "दी": "2", "दौ": "2", "धो": "2", "तीन": "3", "चार": "4", "पांच": "5", "छह": "6", "सात": "7", "आठ": "8", "नौ": "9", "दस": "10", "शून्य": "0", "जीरो": "0",
        "तीस": "30", "पैंतालीस": "45", "पैंतालिस": "45", "पेंतालीस": "45", "साठ": "60", "नब्बे": "90",
        "जमा": "+", "जोड़": "+", "घटाव": "-", "घटा": "-", "गुणा": "*", "भाग": "/",
        "मल्टीप्लाई": "*", "मल्टीप्लाय": "*", "multiply": "*", "into": "*", "प्लस": "+", "माइनस": "-", "डिवाइड": "/", "मोड": "%", "मोडुलस": "%",
        "साइन": "sin", "सिन": "sin", "सीन": "sin", "कॉस": "cos", "कोस": "cos", "कौस": "cos", "टैन": "tan", "टेन": "tan",
        "१": "1", "२": "2", "३": "3", "४": "4", "५": "5", "६": "6", "७": "7", "८": "8", "९": "9", "०": "0",

        # --- KANNADA ---
        "ಸೊನ್ನೆ": "0", "ಒಂದು": "1", "ಎರಡು": "2", "ಮೂರು": "3", "ನಾಲ್ಕು": "4", "ಐದು": "5", "ಆರು": "6", "ಏಳು": "7", "ಎಂಟು": "8", "ಒಂಬತ್ತು": "9", "ಹತ್ತು": "10",
        "ಇಪ್ಪತ್ತು": "20", "ಮೂವತ್ತು": "30", "ನಲವತ್ತು": "40", "ಐವತ್ತು": "50", "ಅರವತ್ತು": "60", "ಎಪ್ಪತ್ತು": "70", "ಎಂಬತ್ತು": "80", "ತೊಂಬತ್ತು": "90", "ನೂರು": "100",
        "ಕೂಡಿಸು": "+", "ಕಳಿ": "-", "ಗುಣಿಸು": "*", "ಭಾಗಿಸು": "/",
        "೦": "0", "೧": "1", "೨": "2", "೩": "3", "೪": "4", "೫": "5", "೬": "6", "೭": "7", "೮": "8", "೯": "9",

        # --- MALAYALAM ---
        "പൂജ്യം": "0", "ഒന്ന്": "1", "രണ്ട്": "2", "മൂന്ന്": "3", "നാല്": "4", "അഞ്ച്": "5", "ആറ്": "6", "ഏഴ്": "7", "എട്ട്": "8", "ഒമ്പത്": "9", "പത്ത്": "10",
        "ഇരുപത്": "20", "മുപ്പത്": "30", "നാൽപ്പത്": "40", "അമ്പത്": "50", "അറുപത്": "60", "എഴുപത്": "70", "എൺപത്": "80", "തൊണ്ണൂറ്": "90", "നൂറ്": "100",
        "കൂട്ടണം": "+", "കുറയ്ക്കണം": "-", "ഗുണിക്കണം": "*", "ഹരിക്കണം": "/",
        "൦": "0", "൧": "1", "൨": "2", "൩": "3", "൪": "4", "൫": "5", "൬": "6", "൭": "7", "൮": "8", "൯": "9"
    }
    for native, math_sym in direct_override.items():
        text = text.replace(native, math_sym)

    # --- Tanglish Script Translator ---
    tamil_math_map = {
        "ஸ்கொயர் ரூட்": "squareroot", "வர்க்கமூலம்": "squareroot",
        "க்யூப் ரூட்": "cuberoot", "ஸ்கொயர்": "square",
        "வர்க்கம்": "square", "க்யூப்": "cube",
        "சைன்": "sin", "காஸ்": "cos", "டேன்": "tan",
        "லாக்": "log", "ஃபேக்டோரியல்": "factorial", "ரூட்": "root"
    }
    for t_word, e_word in tamil_math_map.items():
        text = text.replace(t_word, e_word)

    # --- Hinglish Script Translator ---
    hindi_math_map = {
        "स्क्वायर रूट": "squareroot", "वर्गमूल": "squareroot",
        "क्यूब रूट": "cuberoot", "घनमूल": "cuberoot",
        "स्क्वायर": "square", "वर्ग": "square",
        "क्यूब": "cube", "घन": "cube",
        "साइन": "sin", "कॉस": "cos", "टैन": "tan",
        "लॉग": "log", "फैक्टोरियल": "factorial", "रूट": "root"
    }
    for h_word, e_word in hindi_math_map.items():
        text = text.replace(h_word, e_word)
        
    text = text.replace("oneplus", "1 +")
    text = text.replace("+", " + ").replace("-", " - ").replace("*", " * ").replace("/", " / ")
    text = f" {text} "
    text = re.sub(r'\s+', ' ', text)
    
    ignore_words = ["of", "the", "what", "find", "bhai", "please", "calculate", "value", "karo"]
    for word in ignore_words:
        text = text.replace(f" {word} ", " ")

    number_map = {
        "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
        "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
        
        "egg": "1", "rent": "2", "trend": "2", "iron do": "2", "tho": "2", 
        "moon": "3", "munja": "3", "mun": "3", "moond": "3", "mone": "3", "mood": "3", 
        "knowledge": "4", "now": "4", "nariyal": "4", "lal": "4", "naal": "4",         
        "anjali": "5", "angie": "5", "an you": "5", "punch": "5",                      
        "are": "6", "r": "6", "aru": "6", "yellow": "7", "yele": "7", "elu": "7", 
        "eat": "8", "at": "8",                      
        
        # Hindi English-Mishears
        "shunya": "0", "ek": "1", "do": "2", "teen": "3", "theen": "3", "chaar": "4", "char": "4", 
        "paanch": "5", "panch": "5", "che": "6", "chah": "6", "saat": "7", "aath": "8", 
        "nau": "9", "das": "10", "dus": "10",
        "bees": "20", "base": "20", "these": "20", "bis": "20", "b is": "20", 
        "b's": "20", "vis": "20", "beast": "20", "piece": "20", "peace": "20",
        "tees": "30", "pees": "30", 
        "chalees": "40", "pachaas": "50", "saath": "60", "sattar": "70", "assi": "80", "nabbe": "90",
        "शून्य": "0", "बीस": "20", "तीस": "30", "चालीस": "40", "पचास": "50", "साठ": "60", "सत्तर": "70", "अस्सी": "80", "नब्बे": "90", "सौ": "100", 
        
        # Tamil
        "onru": "1", "onnu": "1", "irandu": "2", "rendu": "2", "moondru": "3", "moonu": "3", 
        "naangu": "4", "naalu": "4", "naan": "4", "nale": "4", "na": "4", 
        "anju": "5", "aindhu": "5", "pachu": "5", "aaru": "6", "ezhu": "7", 
        "ettu": "8", "onbadhu": "9", "ombodu": "9", "pattu": "10",
        "irubadhu": "20", "iruvathu": "20", "muppadhu": "30", "muppathu": "30", 
        "naarpathu": "40", "narpadhu": "40", "aimbathu": "50", "aymbadhu": "50", 
        "aruvathu": "60", "arubadhu": "60", "ezhuppathu": "70", "elupadhu": "70", 
        "enbathu": "80", "enbadhu": "80", "thonnooru": "90", "thonuru": "90", "nooru": "100",
        "பூஜ்ஜியம்": "0", "ஒன்று": "1", "ஒன்னு": "1", "இரண்டு": "2", "ரெண்டு": "2", 
        "மூன்று": "3", "மூனு": "3", "நான்கு": "4", "நாலு": "4", "ஐந்து": "5", "அஞ்சு": "5", 
        "ஆறு": "6", "ஏழு": "7", "எட்டு": "8", "ஒன்பது": "9", "ஒம்போது": "9", "பத்து": "10",
        "இருபது": "20", "முப்பது": "30", "நாற்பது": "40", "ஐம்பது": "50", "அறுபது": "60", "எழுபது": "70", "எண்பது": "80", "தொண்ணூறு": "90", "நூறு": "100",
        # Kannada (English Script)
        "sonne": "0", "ondu": "1", "eradu": "2", "mooru": "3", "naalku": "4", "aidu": "5", "aaru": "6", "elu": "7", "entu": "8", "ombattu": "9", "hattu": "10",

        # Malayalam (English Script)
        "poojyam": "0", "onnu": "1", "randu": "2", "moonnu": "3", "naalu": "4", "anju": "5", "aaru": "6", "ezhu": "7", "ettu": "8", "ombathu": "9", "pathu": "10",
        # Telugu (English Script)
        "sunna": "0", "okati": "1", "moodu": "3", "naalugu": "4", "nalugu": "4", "edu": "7", "yedu": "7", "enimidi": "8", "tommidi": "9", "thommidi": "9", "padi": "10",
        "iravai": "20", "muppai": "30", "nalabhai": "40", "yabhai": "50", "aravai": "60", "debbhai": "70", "enabhai": "80", "tombhai": "90", "vanda": "100",
    }

    op_map = {
        "plus": "+", "add": "+", "minus": "-", "times": "*", "multiply": "*", "x": "*", "divided by": "/", "divide by": "/", "divide": "/", "divides": "/", "over": "/", "by": "/",
        
        "jama": "+", "jod": "+", "ghata": "-", "guna": "*", "bhag": "/", "bhaag": "/", "bhaga": "/",
        "kootal": "+", "kuttal": "+", "kudal": "+", "putal": "+", "hotel": "+", "portal": "+",
        "kazhithal": "-", "kalithal": "-", "cultural": "-", "capital": "-", "colossal": "-",
        "perukkal": "*", "perukku": "*", "spherical": "*", "parikal": "*", "parikalpana": "*", 
        "vaguthal": "/", "bahadur": "/", "pakuthal": "/",
        
        "கூட்டல்": "+", "பிளஸ்": "+", "கழித்தல்": "-", "மைனஸ்": "-", "பெருக்கல்": "*", "வகுத்தல்": "/",
        
        # Kannada (English Script)
        "koodisu": "+", "kali": "-", "gunisu": "*", "bhagisu": "/",
        
        # Malayalam (English Scrip
        "koottanam": "+", "kurakkanam": "-", "gunikkanam": "*", "harikkanam": "/",
        
        "modulus": "%", "modulo": "%", "mod": "%", "remainder": "%", 
        "modules": "%", "mode": "%", "mad": "%", "model less": "%", "percentage": "%", "percent": "%",
        "शेषफल": "%", "शेष": "%", "மீதி": "%", "வகுதி": "%",
        # Telugu (English Script)
        "koodika": "+", "kootika": "+", "teesivetha": "-", "gunakaram": "*", "bhagaharam": "/",
    }

    for word in sorted(number_map.keys(), key=len, reverse=True):
        text = text.replace(f" {word} ", f" {number_map[word]} ")

    for word in sorted(op_map.keys(), key=len, reverse=True):
        text = text.replace(f" {word} ", f" {op_map[word]} ")

    text = text.replace("cune", "cube").replace("tube", "cube").replace("route", "root")
    text = text.replace("square root", "squareroot").replace("cube root", "cuberoot")

    if "cuberoot" in text:
        nums = re.findall(r'\d+', text)
        if nums: return f"({nums[0]})**(1/3)"
        
    if "squareroot" in text or "root" in text:
        nums = re.findall(r'\d+', text)
        if nums: return f"math.sqrt({nums[0]})"

    if "square" in text:
        nums = re.findall(r'\d+', text)
        if nums: return f"({nums[0]})**2"

    if "cube" in text:
        nums = re.findall(r'\d+', text)
        if nums: return f"({nums[0]})**3"

    if "factorial" in text:
        nums = re.findall(r'\d+', text)
        if nums: return f"math.factorial({int(nums[0])})"

    if re.search(r'\b(log|logarithm)\b', text):
        nums = re.findall(r'\d+', text)
        if nums: return f"math.log10({float(nums[0])})"
        
    if re.search(r'\b(ln|natural log)\b', text):
        nums = re.findall(r'\d+', text)
        if nums: return f"math.log({float(nums[0])})"

    trig_map = {"sin": "math.sin", "sine": "math.sin", "sign": "math.sin", "cos": "math.cos", "tan": "math.tan"}
    for word, func in trig_map.items():
        if f" {word} " in text or f"{word}" in text:
            nums = re.findall(r'\d+', text)
            if nums: 
                if word == "tan" and nums[0] == "90":
                    return "math.inf"
                return f"{func}(math.radians({float(nums[0])}))"

    text = re.sub(r'[^0-9+\-*/.**()%]', '', text)
    
    if re.match(r'^\d{1}\d{1}$', text):
        text = text[0] + "+" + text[1]

    return text

# --- 2. WEB SERVER ROUTES ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json()
    spoken_text = data.get("speech", "")
    language = data.get("language", "en-IN")
    
    print(f"Browser heard: '{spoken_text}' in {language}")

    if not spoken_text:
         return jsonify({"status": "error", "message": "Nothing heard", "speech_text": "I didn't hear anything."})

    math_query = parse_expression(spoken_text)
    print(f"Math Query to Evaluate: {math_query}")
    
    if not any(char.isdigit() for char in math_query) and "math." not in math_query:
        return jsonify({"status": "error", "message": "No math detected", "speech_text": "I didn't detect any math numbers."})
        
    if math_query[-1] in "+-*/%":
        return jsonify({"status": "error", "message": "Incomplete expression", "speech_text": "The math expression was incomplete."})

    try:
        result = eval(math_query)
        
        if result == math.inf:
            answer = "Infinity"
        else:
            answer = round(result, 2)
            if answer == int(answer):
                answer = int(answer)

        responses = {
            "en-IN": f"The answer is {answer}.",
            "hi-IN": f"जवाब है {answer}.",
            "ta-IN": f"விடை {answer}.",
            "te-IN": f"సమాధానం {answer}.",
            "ml-IN": f"ഉത്തരം {answer}.",
            "kn-IN": f"ಉತ್ತರ {answer}."
        }
        
        final_speech = responses.get(language, f"The answer is {answer}.")

        return jsonify({"status": "success", "query": math_query, "result": answer, "speech_text": final_speech})

    except Exception as e:
        print(f"Calculation Error: {e}")
        return jsonify({"status": "error", "message": "Could not calculate.", "speech_text": "Error."})

if __name__ == "__main__":
    print("Starting Bulletproof Voice Calculator...")
    print("Open your Google Chrome browser and go to: http://127.0.0.1:5000")
    app.run(debug=True, use_reloader=False, port=5000)