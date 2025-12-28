import speech_recognition as sr
import webbrowser
import os
import sys
import subprocess
import time
import random
import datetime
import threading

# Configuration
WAKE_WORD = "boss"  # Wake word
USE_SIMPLE_ANIMATION = True
PLATFORM = "android" if hasattr(sys, 'getandroidapilevel') else os.name  # Detect platform

# ==============================================
# 1. Simplified Startup Animation
# ==============================================
def simple_startup():
    if not USE_SIMPLE_ANIMATION:
        return
    os.system('cls' if PLATFORM == 'nt' else 'clear')
    frames = [
        "🤖 JARVIS-Lite v3.0 ...",
        "🤖 JARVIS-Lite v3.0 [Booting]",
        "🤖 JARVIS-Lite v3.0 [Systems Online]",
        "✅ READY FOR COMMANDS, BOSS."
    ]
    for frame in frames:
        os.system('cls' if PLATFORM == 'nt' else 'clear')
        print(f"\n{'='*50}\n{frame}\n{'='*50}")
        time.sleep(0.7)

# ==============================================
# 2. Simplified Listening Animation
# ==============================================
def simple_listening_animation(stop_event):
    frames = ["█▒▒▒▒▒", "▒█▒▒▒▒", "▒▒█▒▒▒", "▒▒▒█▒▒", "▒▒▒▒█▒", "▒▒▒▒▒█"]
    i = 0
    while not stop_event.is_set():
        sys.stdout.write(f'\r🎤 Listening... {frames[i]} (Say "{WAKE_WORD}" then command)')
        sys.stdout.flush()
        i = (i + 1) % len(frames)
        time.sleep(0.2)
    sys.stdout.write('\r' + ' ' * 70 + '\r')

# ==============================================
# 3. Text-to-Speech (Always calls you Boss)
# ==============================================
def speak(text):
    try:
        # Always start with "Boss"
        if not text.strip().lower().startswith("boss"):
            text = f"Boss, {text}"
        print(f"🔊 JARVIS: {text}")
        
        # Method 1: pyttsx3 (Computer)
        try:
            import pyttsx3
            engine = pyttsx3.init()
            engine.say(text)
            engine.runAndWait()
            return True
        except:
            pass
        
        # Method 2: Android/Linux using termux-tts-speak
        if PLATFORM in ['android', 'posix']:
            try:
                subprocess.run(["termux-tts-speak", text], check=False)
                return True
            except:
                print(f"[Voice not available, showing text]: {text}")
        return False
    except Exception as e:
        print(f"Speech error: {e}")
        return False

# ==============================================
# 4. Speech Recognition
# ==============================================
def listen_for_wake_word():
    recognizer = sr.Recognizer()
    stop_event = threading.Event()
    anim_thread = threading.Thread(target=simple_listening_animation, args=(stop_event,))
    anim_thread.start()
    
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print(f"\n💡 Tip: Say \"{WAKE_WORD}\" then your command (e.g., '{WAKE_WORD} open instagram')")
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=4)
        
        stop_event.set()
        anim_thread.join()
        
        text = recognizer.recognize_google(audio, language='en-US').lower()
        print(f"👤 Heard: {text}")
        
        # Check for wake word
        if WAKE_WORD in text:
            command = text.split(WAKE_WORD, 1)[-1].strip()
            return command if command else None
        else:
            print(f"❌ Wake word '{WAKE_WORD}' not detected.")
            return None
            
    except sr.UnknownValueError:
        stop_event.set()
        anim_thread.join()
        print("❓ Could not understand audio")
        return None
    except sr.RequestError:
        stop_event.set()
        anim_thread.join()
        print("🌐 Internet required for speech recognition")
        return None
    except sr.WaitTimeoutError:
        stop_event.set()
        anim_thread.join()
        return None
    except Exception as e:
        stop_event.set()
        if anim_thread.is_alive():
            anim_thread.join()
        print(f"Microphone error: {e}")
        return None

# ==============================================
# 5. Enhanced Website & App Opening
# ==============================================
def open_website_or_app(command):
    cmd = command.lower()
    
    # Comprehensive list of websites and apps
    sites_and_apps = {
        # Social Media
        "open instagram": ("Instagram", "https://instagram.com"),
        "open facebook": ("Facebook", "https://facebook.com"),
        "open twitter": ("Twitter/X", "https://twitter.com"),
        "open linkedin": ("LinkedIn", "https://linkedin.com"),
        "open reddit": ("Reddit", "https://reddit.com"),
        "open pinterest": ("Pinterest", "https://pinterest.com"),
        "open tiktok": ("TikTok", "https://tiktok.com"),
        "open snapchat": ("Snapchat", "https://snapchat.com"),
        "open telegram": ("Telegram Web", "https://web.telegram.org"),
        
        # Messaging
        "open whatsapp": ("WhatsApp Web", "https://web.whatsapp.com"),
        "open messenger": ("Facebook Messenger", "https://messenger.com"),
        "open discord": ("Discord", "https://discord.com"),
        "open slack": ("Slack", "https://slack.com"),
        
        # Shopping
        "open amazon": ("Amazon", "https://amazon.com"),
        "open flipkart": ("Flipkart", "https://flipkart.com"),
        "open myntra": ("Myntra", "https://myntra.com"),
        "open ajio": ("AJIO", "https://ajio.com"),
        "open meesho": ("Meesho", "https://meesho.com"),
        "open shopify": ("Shopify", "https://shopify.com"),
        "open ebay": ("eBay", "https://ebay.com"),
        "open aliexpress": ("AliExpress", "https://aliexpress.com"),
        
        # Entertainment
        "open youtube": ("YouTube", "https://youtube.com"),
        "open netflix": ("Netflix", "https://netflix.com"),
        "open prime video": ("Prime Video", "https://primevideo.com"),
        "open hotstar": ("Disney+ Hotstar", "https://hotstar.com"),
        "open spotify": ("Spotify", "https://open.spotify.com"),
        "open jiosaavn": ("JioSaavn", "https://jiosaavn.com"),
        "open gaana": ("Gaana", "https://gaana.com"),
        "open twitch": ("Twitch", "https://twitch.tv"),
        
        # Productivity
        "open gmail": ("Gmail", "https://gmail.com"),
        "open google": ("Google", "https://google.com"),
        "open drive": ("Google Drive", "https://drive.google.com"),
        "open docs": ("Google Docs", "https://docs.google.com"),
        "open sheets": ("Google Sheets", "https://sheets.google.com"),
        "open calendar": ("Google Calendar", "https://calendar.google.com"),
        "open maps": ("Google Maps", "https://maps.google.com"),
        "open translate": ("Google Translate", "https://translate.google.com"),
        
        # Tech & Development
        "open github": ("GitHub", "https://github.com"),
        "open stackoverflow": ("Stack Overflow", "https://stackoverflow.com"),
        "open gitlab": ("GitLab", "https://gitlab.com"),
        "open docker": ("Docker Hub", "https://hub.docker.com"),
        "open chatgpt": ("ChatGPT", "https://chat.openai.com"),
        "open bard": ("Google Bard", "https://bard.google.com"),
        "open microsoft": ("Microsoft", "https://microsoft.com"),
        
        # News & Information
        "open wikipedia": ("Wikipedia", "https://wikipedia.org"),
        "open bbc": ("BBC News", "https://bbc.com"),
        "open cnn": ("CNN", "https://cnn.com"),
        "open nytimes": ("New York Times", "https://nytimes.com"),
        "open weather": ("Weather.com", "https://weather.com"),
        
        # Banking & Finance
        "open paytm": ("Paytm", "https://paytm.com"),
        "open phonepe": ("PhonePe", "https://phonepe.com"),
        "open google pay": ("Google Pay", "https://pay.google.com"),
        "open zerodha": ("Zerodha", "https://zerodha.com"),
        
        # Travel
        "open makemytrip": ("MakeMyTrip", "https://makemytrip.com"),
        "open goibibo": ("Goibibo", "https://goibibo.com"),
        "open uber": ("Uber", "https://uber.com"),
        "open ola": ("Ola", "https://olacabs.com"),
    }
    
    # Check if command matches any site
    for site_cmd, (site_name, url) in sites_and_apps.items():
        if site_cmd in cmd:
            speak(f"Opening {site_name}, Boss.")
            print(f"🌐 Opening: {site_name} ({url})")
            
            # Try to open using platform-specific methods
            if PLATFORM == 'android':
                try:
                    # On Android, try to use termux-open-url
                    subprocess.run(["termux-open-url", url], check=False)
                except:
                    # Fallback to browser
                    webbrowser.open(url)
            else:
                webbrowser.open(url)
            return True
    
    # Try to open native Android apps (if available)
    if PLATFORM == 'android':
        android_apps = {
            "open camera": ("Camera", "com.android.camera"),
            "open gallery": ("Gallery", "com.android.gallery3d"),
            "open contacts": ("Contacts", "com.android.contacts"),
            "open messages": ("Messages", "com.android.mms"),
            "open phone": ("Phone", "com.android.dialer"),
            "open settings": ("Settings", "com.android.settings"),
            "open calculator": ("Calculator", "com.android.calculator2"),
            "open calendar": ("Calendar", "com.android.calendar"),
            "open clock": ("Clock", "com.android.deskclock"),
            "open file manager": ("File Manager", "com.android.documentsui"),
        }
        
        for app_cmd, (app_name, package_name) in android_apps.items():
            if app_cmd in cmd:
                speak(f"Opening {app_name}, Boss.")
                try:
                    subprocess.run(["am", "start", "-n", f"{package_name}/.MainActivity"], check=False)
                except:
                    speak(f"Could not open {app_name} directly, Boss.")
                return True
    
    return False

# ==============================================
# 6. Cross-Platform System Control
# ==============================================
def cross_platform_system_control(command):
    cmd = command.lower()
    
    # --- Shutdown ---
    shutdown_triggers = ["shutdown", "power off", "turn off"]
    if any(trigger in cmd for trigger in shutdown_triggers):
        speak("Initiating shutdown, Boss.")
        time.sleep(1)
        if PLATFORM == 'nt':  # Windows
            os.system("shutdown /s /t 5")
        elif PLATFORM == 'android':  # Android
            speak("On Android, use power button or say: 'Boss lock phone' to lock.")
        else:  # Linux/Mac
            os.system("shutdown now")
        return True
    
    # --- Restart ---
    if "restart" in cmd or "reboot" in cmd:
        speak("Initiating reboot, Boss.")
        time.sleep(1)
        if PLATFORM == 'nt':
            os.system("shutdown /r /t 5")
        elif PLATFORM == 'android':
            speak("Android reboot requires manual restart or root access, Boss.")
        else:
            os.system("reboot")
        return True
    
    # --- Volume Control ---
    if "volume up" in cmd or "increase volume" in cmd:
        speak("Increasing volume, Boss.")
        if PLATFORM == 'nt':
            for _ in range(3):
                os.system(r'nircmd.exe changesysvolume 3000' if os.path.exists('nircmd.exe') else 'powershell -Command "(New-Object -ComObject WScript.Shell).SendKeys([char]175)"')
        elif PLATFORM == 'android':
            try:
                subprocess.run(["termux-volume", "music", "10"], check=False)
            except:
                speak("Use volume buttons or install Termux:API for voice control.")
        return True
        
    if "volume down" in cmd or "decrease volume" in cmd:
        speak("Decreasing volume, Boss.")
        if PLATFORM == 'nt':
            for _ in range(3):
                os.system(r'nircmd.exe changesysvolume -3000' if os.path.exists('nircmd.exe') else 'powershell -Command "(New-Object -ComObject WScript.Shell).SendKeys([char]174)"')
        elif PLATFORM == 'android':
            try:
                subprocess.run(["termux-volume", "music", "-10"], check=False)
            except:
                speak("Use volume buttons or install Termux:API for voice control.")
        return True
        
    if "mute" in cmd or "unmute" in cmd or "toggle mute" in cmd:
        speak("Toggling mute, Boss.")
        if PLATFORM == 'nt':
            os.system(r'nircmd.exe mutesysvolume 2' if os.path.exists('nircmd.exe') else 'powershell -Command "(New-Object -ComObject WScript.Shell).SendKeys([char]173)"')
        elif PLATFORM == 'android':
            speak("Mute toggle may require Termux:API, Boss.")
        return True
    
    # --- Lock Screen ---
    lock_commands = ["lock screen", "lock phone", "lock device", "lock computer"]
    if any(lock_cmd in cmd for lock_cmd in lock_commands):
        speak("Locking device, Boss.")
        if PLATFORM == 'nt':
            import ctypes
            ctypes.windll.user32.LockWorkStation()
        elif PLATFORM == 'android':
            try:
                subprocess.run(["termux-lock"], check=False)
            except:
                speak("To lock via voice, install Termux:API or use power button.")
        else:  # Linux
            os.system("gnome-screensaver-command -l 2>/dev/null || loginctl lock-session")
        return True
    
    # --- Battery Status ---
    if "battery" in cmd or "battery level" in cmd:
        if PLATFORM == 'android':
            try:
                result = subprocess.run(["termux-battery-status"], capture_output=True, text=True, check=False)
                if result.stdout:
                    import json
                    battery_info = json.loads(result.stdout)
                    percent = battery_info.get('percentage', 'Unknown')
                    status = battery_info.get('status', 'Unknown')
                    speak(f"Battery is at {percent} percent and {status}, Boss.")
                else:
                    speak("Battery info not available, Boss.")
            except:
                speak("Battery info requires Termux:API on Android.")
        else:
            try:
                import psutil
                battery = psutil.sensors_battery()
                if battery:
                    percent = battery.percent
                    plugged = "plugged in" if battery.power_plugged else "on battery"
                    speak(f"Battery is at {percent} percent and {plugged}, Boss.")
                else:
                    speak("Battery sensor not found, Boss.")
            except:
                speak("Cannot check battery on this device, Boss.")
        return True
    
    # --- Brightness Control ---
    if "brightness" in cmd:
        if "increase" in cmd or "up" in cmd:
            speak("Increasing brightness, Boss.")
            if PLATFORM == 'android':
                try:
                    subprocess.run(["termux-brightness", "100"], check=False)
                except:
                    speak("Brightness control requires Termux:API.")
            else:
                speak("Brightness control not available on computer, Boss.")
            return True
        elif "decrease" in cmd or "down" in cmd:
            speak("Decreasing brightness, Boss.")
            if PLATFORM == 'android':
                try:
                    subprocess.run(["termux-brightness", "30"], check=False)
                except:
                    speak("Brightness control requires Termux:API.")
            else:
                speak("Brightness control not available on computer, Boss.")
            return True
    
    return False

# ==============================================
# 7. Advanced Features
# ==============================================
def advanced_features(command):
    cmd = command.lower()
    
    # --- Take Photo ---
    if "take photo" in cmd or "capture photo" in cmd or "take picture" in cmd:
        if PLATFORM == 'android':
            speak("Taking photo in 3 seconds, Boss. Say cheese!")
            time.sleep(3)
            try:
                filename = f"photo_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                subprocess.run(["termux-camera-photo", filename], check=False)
                speak(f"Photo saved as {filename}, Boss.")
            except:
                speak("Camera requires Termux:API and camera permission, Boss.")
        else:
            speak("Camera only works on Android with Termux:API, Boss.")
        return True
    
    # --- Flashlight ---
    if "flashlight" in cmd or "torch" in cmd:
        if PLATFORM == 'android':
            if "on" in cmd:
                try:
                    subprocess.run(["termux-torch", "on"], check=False)
                    speak("Flashlight turned on, Boss.")
                except:
                    speak("Flashlight requires Termux:API, Boss.")
            elif "off" in cmd:
                try:
                    subprocess.run(["termux-torch", "off"], check=False)
                    speak("Flashlight turned off, Boss.")
                except:
                    speak("Flashlight requires Termux:API, Boss.")
            else:
                speak("Say 'flashlight on' or 'flashlight off', Boss.")
        else:
            speak("Flashlight only works on Android, Boss.")
        return True
    
    # --- Calculator ---
    if "calculate" in cmd:
        try:
            # Extract calculation expression
            expr = cmd.replace("calculate", "").replace("what is", "").strip()
            expr = expr.replace("plus", "+").replace("minus", "-")
            expr = expr.replace("times", "*").replace("multiply by", "*")
            expr = expr.replace("divided by", "/").replace("divide by", "/")
            expr = expr.replace("x", "*")  # Handle 'x' as multiplication
            
            # Remove non-math words
            import re
            expr = re.sub(r'[^0-9+\-*/(). ]', '', expr).strip()
            
            if expr:
                result = eval(expr)
                speak(f"The result is {result}, Boss.")
                print(f"🧮 Calculation: {expr} = {result}")
            else:
                speak("I need a mathematical expression to calculate, Boss.")
        except:
            speak("Could not calculate that, Boss. Please try a simpler expression.")
        return True
    
    # --- Search Web ---
    if "search for" in cmd or "google" in cmd:
        search_query = cmd.replace("search for", "").replace("google", "").strip()
        if search_query:
            encoded_query = search_query.replace(" ", "+")
            url = f"https://www.google.com/search?q={encoded_query}"
            speak(f"Searching for {search_query}, Boss.")
            webbrowser.open(url)
        else:
            speak("What would you like me to search for, Boss?")
        return True
    
    # --- Weather ---
    if "weather" in cmd:
        speak("Checking weather, Boss.")
        webbrowser.open("https://weather.com")
        return True
    
    # --- News ---
    if "news" in cmd:
        speak("Showing latest news, Boss.")
        webbrowser.open("https://news.google.com")
        return True
    
    # --- Open Multiple Tabs ---
    if "open all social" in cmd:
        speak("Opening all social media, Boss.")
        social_sites = [
            "https://facebook.com",
            "https://twitter.com",
            "https://instagram.com",
            "https://linkedin.com"
        ]
        for site in social_sites:
            webbrowser.open_new_tab(site)
            time.sleep(0.5)
        return True
    
    # --- Open Shopping Sites ---
    if "open shopping" in cmd or "open stores" in cmd:
        speak("Opening shopping websites, Boss.")
        shopping_sites = [
            "https://amazon.com",
            "https://flipkart.com",
            "https://myntra.com"
        ]
        for site in shopping_sites:
            webbrowser.open_new_tab(site)
            time.sleep(0.5)
        return True
    
    return False

# ==============================================
# 8. Basic Commands
# ==============================================
def basic_commands(command):
    cmd = command.lower()
    
    # Time and Date
    if "time" in cmd:
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The time is {current_time}, Boss.")
        return True
        
    if "date" in cmd or "today" in cmd:
        current_date = datetime.datetime.now().strftime("%A, %B %d, %Y")
        speak(f"Today is {current_date}, Boss.")
        return True
    
    # Greetings
    greetings = ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"]
    if any(greeting in cmd for greeting in greetings):
        responses = [
            "Hello Boss! How can I assist you today?",
            "Hi Boss! What can I do for you?",
            "Hey Boss! Ready to work.",
            "At your service, Boss!"
        ]
        speak(random.choice(responses))
        return True
    
    # Identity
    if "your name" in cmd or "who are you" in cmd:
        speak("I am JARVIS-Lite, your personal voice assistant, Boss.")
        return True
    
    # Jokes
    if "joke" in cmd or "tell me a joke" in cmd:
        jokes = [
            "Why did the smartphone go to school? To improve its communication skills, Boss!",
            "What do you call a computer that sings? A Dell, Boss!",
            "Why don't scientists trust atoms? Because they make up everything, Boss!",
            "I would tell you a joke about UDP, but you might not get it, Boss.",
            "Why did the developer go broke? Because he used up all his cache, Boss!"
        ]
        speak(random.choice(jokes))
        return True
    
    # Thanks
    if "thank you" in cmd or "thanks" in cmd:
        responses = [
            "You're welcome, Boss!",
            "Always happy to help, Boss!",
            "My pleasure, Boss!",
            "Anytime, Boss!"
        ]
        speak(random.choice(responses))
        return True
    
    # Help
    if "help" in cmd or "what can you do" in cmd:
        show_help_menu()
        return True
    
    return False

# ==============================================
# 9. Help Menu
# ==============================================
def show_help_menu():
    help_text = """
╔══════════════════════════════════════════════════════════╗
║                    JARVIS-LITE HELP MENU                 ║
╠══════════════════════════════════════════════════════════╣
║                                                          ║
║  📱 VOICE COMMANDS:                                     ║
║    • Say "Boss" then your command                       ║
║    • Example: "Boss open instagram"                     ║
║                                                          ║
║  🌐 OPEN WEBSITES/APPS:                                 ║
║    • "Open instagram/facebook/twitter"                  ║
║    • "Open flipkart/myntra/amazon"                      ║
║    • "Open whatsapp/gmail/youtube"                      ║
║    • "Open linkedin/github/netflix"                     ║
║                                                          ║
║  🔧 SYSTEM CONTROL:                                     ║
║    • "Volume up/down/mute"                              ║
║    • "Lock screen/phone"                                ║
║    • "Battery level"                                    ║
║    • "Take photo" (Android only)                        ║
║    • "Flashlight on/off" (Android only)                 ║
║                                                          ║
║  📊 INFORMATION:                                        ║
║    • "What time is it?"                                 ║
║    • "What's the date today?"                           ║
║    • "Calculate [expression]"                           ║
║    • "Search for [anything]"                            ║
║                                                          ║
║  🎯 QUICK COMMANDS:                                     ║
║    • "Open all social" - Opens all social media         ║
║    • "Open shopping" - Opens shopping sites             ║
║    • "Tell me a joke" - For entertainment               ║
║    • "Help" - Shows this menu                           ║
║    • "Exit" or "Goodbye" - Closes JARVIS                ║
║                                                          ║
║  💡 TIP: You can also type commands if voice fails     ║
╚══════════════════════════════════════════════════════════╝
"""
    print(help_text)
    speak("I've displayed the help menu, Boss. Here's what I can do for you.")

# ==============================================
# 10. Main Command Processor
# ==============================================
def execute_command(raw_command):
    if not raw_command:
        return False
    
    print(f"🔄 Executing: {raw_command}")
    
    # Check for exit command
    exit_words = ["exit", "quit", "goodbye", "bye", "close"]
    if any(exit_word in raw_command.lower() for exit_word in exit_words):
        speak("Goodbye, Boss. Shutting down.")
        return "EXIT"
    
    # Try different command categories in order
    if basic_commands(raw_command):
        return True
    
    if open_website_or_app(raw_command):
        return True
    
    if cross_platform_system_control(raw_command):
        return True
    
    if advanced_features(raw_command):
        return True
    
    # If nothing matched
    speak(f"I didn't understand '{raw_command}'. Boss, say 'help' to see what I can do.")
    return False

# ==============================================
# 11. Main Program Loop
# ==============================================
def main():
    simple_startup()
    speak("System ready. I'm listening for your commands, Boss.")
    
    command_count = 0
    session_start = datetime.datetime.now()
    
    while True:
        command_count += 1
        
        # Show session info every 10 commands
        if command_count % 10 == 0:
            elapsed = datetime.datetime.now() - session_start
            minutes = elapsed.seconds // 60
            seconds = elapsed.seconds % 60
            print(f"\n📊 Session: {command_count} commands | Time: {minutes}:{seconds:02d}")
        
        print(f"\n{'='*50}")
        print(f"🎯 COMMAND #{command_count}")
        print("📢 Say: 'Boss' then command")
        print("   (Type 'exit' or press Ctrl+C to quit)")
        print('='*50)
        
        # Listen for wake word
        user_command = listen_for_wake_word()
        
        # Text input fallback
        if user_command is None:
            user_input = input("\n⌨️  Type command (or 'exit' to quit): ").strip().lower()
            if user_input:
                user_command = user_input
            else:
                continue
        
        if user_command:
            result = execute_command(user_command)
            if result == "EXIT":
                break
        
        time.sleep(0.5)

# ==============================================
# 12. Setup Check
# ==============================================
def check_dependencies():
    print("🔍 Checking dependencies...")
    required = ["speechrecognition", "pyttsx3"]
    
    for package in required:
        try:
            if package == "speechrecognition":
                import speech_recognition
            elif package == "pyttsx3":
                import pyttsx3
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} missing")
            print(f"     Install: pip install {package}")
            return False
    
    print(f"\n🌐 Platform: {PLATFORM.upper()}")
    
    if PLATFORM == 'android':
        print("📱 Android detected")
        print("💡 For full features, install Termux:API from F-Droid")
        print("   It enables: Camera, Flashlight, Battery, Volume control")
    
    return True

# ==============================================
# 13. Entry Point
# ==============================================
if __name__ == "__main__":
    print("🚀 JARVIS-Lite v3.0 - Cross-Platform Assistant")
    print("="*50)
    
    if check_dependencies():
        print(f"\n{'='*50}")
        print("✅ All systems ready")
        print("💡 Remember: Always start commands with 'Boss'")
        print("="*50)
        time.sleep(2)
        
        try:
            main()
            speak("Session ended. Goodbye, Boss.")
        except KeyboardInterrupt:
            print("\n\n👋 Session interrupted by user")
            speak("Interrupted. Shutting down, Boss.")
        except Exception as e:
            print(f"\n💥 Critical error: {e}")
            speak("Fatal error detected. Emergency shutdown, Boss.")
    else:
        print("\n❌ Missing dependencies. Please install required packages.")
        if PLATFORM == 'android':
            print("📱 On Android/Termux, run:")
            print("   pkg update && pkg upgrade")
            print("   pkg install python")
            print("   pip install speechrecognition pyttsx3")
        input("\nPress Enter to exit...")