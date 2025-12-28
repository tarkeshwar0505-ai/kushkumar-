import speech_recognition as sr
import webbrowser
import os
import sys
import subprocess
import re
import time
import random
import datetime
import threading
import urllib.parse
import json
import ctypes
from pathlib import Path

# Import optional libraries
try:
    import pygame
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False

try:
    from colorama import init, Fore, Back, Style
    COLORAMA_AVAILABLE = True
    init()
except ImportError:
    COLORAMA_AVAILABLE = False

try:
    import sounddevice as sd
    import numpy as np
    SOUNDDEVICE_AVAILABLE = True
except ImportError:
    SOUNDDEVICE_AVAILABLE = False

try:
    from openrouter import OpenRouter
    OPENROUTER_AVAILABLE = True
except ImportError:
    OPENROUTER_AVAILABLE = False

# -----------------------------
# 1. ENHANCED CONFIGURATION
# -----------------------------
API_KEY = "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"

if OPENROUTER_AVAILABLE and API_KEY:
    try:
        client = OpenRouter(api_key=API_KEY)
        AI_ENABLED = True
    except:
        AI_ENABLED = False
else:
    AI_ENABLED = False

# UI Configuration
USE_PYGAME_UI = False
USE_COLORAMA_UI = True
USE_STARTUP_ANIMATION = True
USE_SOUNDDEVICE = True
USE_CHROME = True
USE_LISTENING_ANIMATION = True
USE_ENHANCED_FEATURES = True

# Browser paths
CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# Global references
pygame_ui = None
listening_active = False
animation_thread = None
command_history = []
session_start = datetime.datetime.now()

# -----------------------------
# 2. IRON MAN STYLE STARTUP ANIMATION
# -----------------------------
def iron_man_startup():
    """Tony Stark's JARVIS-style startup animation"""
    if not USE_STARTUP_ANIMATION:
        return
        
    os.system('cls' if os.name == 'nt' else 'clear')
    
    # Iron Man JARVIS ASCII Art
    jarvis_art = [
        """
        ╔══════════════════════════════════════════════════════════════╗
        ║                                                              ║
        ║      ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗███████╗        ║
        ║      ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝██╔════╝        ║
        ║      ██║███████║██████╔╝██║   ██║██║███████╗███████╗        ║
        ║ ██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║╚════██║        ║
        ║ ╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║███████║        ║
        ║  ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝╚══════╝        ║
        ║                                                              ║
        ║            J.A.R.V.I.S. - Iron Man Edition v5.0              ║
        ║                                                              ║
        ╠══════════════════════════════════════════════════════════════╣
        ║                  INITIALIZING POWER SYSTEMS                  ║
        ╚══════════════════════════════════════════════════════════════╝
        """,
        """
        ╔══════════════════════════════════════════════════════════════╗
        ║                                                              ║
        ║      ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗███████╗        ║
        ║      ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝██╔════╝        ║
        ║      ██║███████║██████╔╝██║   ██║██║███████╗███████╗        ║
        ║ ██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║╚════██║        ║
        ║ ╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║███████║        ║
        ║  ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝╚══════╝        ║
        ║                                                              ║
        ║            J.A.R.V.I.S. - Iron Man Edition v5.0              ║
        ║                                                              ║
        ╠══════════════════════════════════════════════════════════════╣
        ║              [██▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒] 30%            ║
        ║              • ARC REACTOR: ONLINE                           ║
        ║              • REPULSOR TECH: CALIBRATING                    ║
        ║              • AI CORE: BOOTING                              ║
        ╚══════════════════════════════════════════════════════════════╝
        """,
        """
        ╔══════════════════════════════════════════════════════════════╗
        ║                                                              ║
        ║      ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗███████╗        ║
        ║      ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝██╔════╝        ║
        ║      ██║███████║██████╔╝██║   ██║██║███████╗███████╗        ║
        ║ ██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║╚════██║        ║
        ║ ╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║███████║        ║
        ║  ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝╚══════╝        ║
        ║                                                              ║
        ║            J.A.R.V.I.S. - Iron Man Edition v5.0              ║
        ║                                                              ║
        ╠══════════════════════════════════════════════════════════════╣
        ║              [███████████████▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒] 65%            ║
        ║              • ARC REACTOR: ✓ 100%                           ║
        ║              • REPULSOR TECH: ✓ ONLINE                       ║
        ║              • AI CORE: ✓ SYNCHRONIZED                      ║
        ║              • FLIGHT SYSTEMS: INITIALIZING                  ║
        ╚══════════════════════════════════════════════════════════════╝
        """,
        """
        ╔══════════════════════════════════════════════════════════════╗
        ║                                                              ║
        ║      ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗███████╗        ║
        ║      ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝██╔════╝        ║
        ║      ██║███████║██████╔╝██║   ██║██║███████╗███████╗        ║
        ║ ██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║╚════██║        ║
        ║ ╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║███████║        ║
        ║  ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝╚══════╝        ║
        ║                                                              ║
        ║            J.A.R.V.I.S. - Iron Man Edition v5.0              ║
        ║                                                              ║
        ╠══════════════════════════════════════════════════════════════╣
        ║              [██████████████████████████████] 100%           ║
        ║              • ARC REACTOR: ✓ 100%                           ║
        ║              • REPULSOR TECH: ✓ ONLINE                       ║
        ║              • AI CORE: ✓ SYNCHRONIZED                      ║
        ║              • FLIGHT SYSTEMS: ✓ READY                       ║
        ║              • WEAPONS SYSTEMS: ✓ ARMED                      ║
        ║              • SUIT INTEGRATION: ✓ ACTIVE                    ║
        ║                                                              ║
        ║              ALL SYSTEMS OPERATIONAL. READY, SIR.            ║
        ╚══════════════════════════════════════════════════════════════╝
        """
    ]
    
    loading_messages = [
        "INITIALIZING ARC REACTOR...",
        "CALIBRATING REPULSOR TECHNOLOGY...",
        "SYNCHRONIZING AI NEURAL NETWORK...",
        "SYSTEMS ONLINE. READY FOR YOUR COMMANDS, SIR."
    ]
    
    # Display the animation
    for i in range(4):
        os.system('cls' if os.name == 'nt' else 'clear')
        if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
            colors = [Fore.RED, Fore.YELLOW, Fore.CYAN, Fore.GREEN]
            print(colors[i] + jarvis_art[i] + Style.RESET_ALL)
        else:
            print(jarvis_art[i])
        
        # Add loading message
        print(f"\n    ⚡ {loading_messages[i]}")
        
        # Add sound effect simulation
        if i < 3:
            sounds = ["BEEP", "WHIRR", "CLICK", "HUM"]
            print(f"    🔊 {sounds[i]}...")
            time.sleep(1.2)
        else:
            time.sleep(2)
    
    # Final startup sound
    if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
        print(f"\n{Fore.CYAN}    🔊 SYSTEM READY TONE: DUM-DA-DUM-DUM!{Style.RESET_ALL}")
    else:
        print("\n    🔊 SYSTEM READY TONE: DUM-DA-DUM-DUM!")
    time.sleep(0.5)

# -----------------------------
# 3. ROTATING LISTENING ANIMATION
# -----------------------------
def display_listening_animation(stop_event, timeout=5):
    """Display a rotating listening animation like Iron Man's JARVIS"""
    global listening_active
    
    if not USE_LISTENING_ANIMATION:
        return
    
    listening_active = True
    start_time = time.time()
    frames = ["●○○○○", "○●○○○", "○○●○○", "○○○●○", "○○○○●"]
    colors = [Fore.RED, Fore.YELLOW, Fore.GREEN, Fore.CYAN, Fore.MAGENTA] if USE_COLORAMA_UI and COLORAMA_AVAILABLE else ["", "", "", "", ""]
    
    try:
        while not stop_event.is_set() and (time.time() - start_time) < timeout:
            for i in range(5):
                if stop_event.is_set():
                    break
                
                # Clear line and print animation
                sys.stdout.write('\r' + ' ' * 50 + '\r')
                if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
                    sys.stdout.write(f"{colors[i]}[ {frames[i]} ]{Style.RESET_ALL} 🔊 Listening... Speak now")
                else:
                    sys.stdout.write(f"[ {frames[i]} ] 🔊 Listening... Speak now")
                sys.stdout.flush()
                time.sleep(0.2)
    finally:
        listening_active = False
        # Clear the animation line
        sys.stdout.write('\r' + ' ' * 50 + '\r')
        sys.stdout.flush()

# -----------------------------
# 4. ENHANCED TEXT-TO-SPEECH WITH JARVIS PERSONALITY
# -----------------------------
def speak(text, voice_id=None):
    """Enhanced text-to-speech with JARVIS personality"""
    try:
        # Clean the text
        clean_text = text.replace("\n", " ").strip()
        clean_text = re.sub(r'\*\*|\*|_|`|#', '', clean_text)
        
        # Add JARVIS-style personalization
        personalized_text = clean_text
        if random.random() < 0.4:  # 40% chance to add "Sir" or "Boss"
            prefixes = ["Sir, ", "Boss, ", ""]
            personalized_text = random.choice(prefixes) + clean_text
        
        # Display in console
        if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
            print(f"{Fore.CYAN}🤖 JARVIS: {personalized_text}{Style.RESET_ALL}")
        else:
            print(f"🤖 JARVIS: {personalized_text}")
        
        # Try different TTS methods
        # Method 1: pyttsx3 (Most reliable)
        try:
            import pyttsx3
            engine = pyttsx3.init()
            
            # Configure voice properties for JARVIS-like voice
            engine.setProperty('rate', 190)  # Slightly faster for that AI feel
            engine.setProperty('volume', 1.0)
            
            # Try to find a good voice
            voices = engine.getProperty('voices')
            if voices:
                # Prefer male voices for JARVIS
                for voice in voices:
                    if 'david' in voice.name.lower() or 'zira' not in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
            
            engine.say(personalized_text)
            engine.runAndWait()
            return True
        except ImportError:
            pass
        
        # Method 2: Windows SAPI
        try:
            import win32com.client
            speaker = win32com.client.Dispatch("SAPI.SpVoice")
            
            # Try to set voice properties
            try:
                speaker.Rate = 2  # Faster speech
                speaker.Volume = 100
            except:
                pass
            
            speaker.Speak(personalized_text)
            return True
        except ImportError:
            pass
        
        # Method 3: PowerShell fallback
        try:
            safe_text = personalized_text.replace('"', '\\"')
            ps_command = f'''Add-Type -AssemblyName System.Speech; $speak = New-Object System.Speech.Synthesis.SpeechSynthesizer; $speak.Rate = 2; $speak.Volume = 100; $speak.Speak("{safe_text}")'''
            subprocess.run(["powershell", "-Command", ps_command], 
                          capture_output=True, shell=True, creationflags=subprocess.CREATE_NO_WINDOW)
            return True
        except:
            pass
        
        # Fallback: Just print
        print(f"[Speech would say]: {personalized_text}")
        return False
        
    except Exception as e:
        print(f"TTS Error: {e}")
        print(f"[Speech would say]: {text}")
        return False

# -----------------------------
# 5. ENHANCED SPEECH RECOGNITION WITH ANIMATION
# -----------------------------
def listen_enhanced(timeout=7, phrase_time_limit=10):
    """Enhanced speech recognition with Iron Man-style animation"""
    global listening_active, animation_thread
    
    recognizer = sr.Recognizer()
    
    # Start listening animation in a separate thread
    stop_event = threading.Event()
    if USE_LISTENING_ANIMATION:
        animation_thread = threading.Thread(target=display_listening_animation, args=(stop_event, timeout))
        animation_thread.start()
    
    # Try using sounddevice if available
    if USE_SOUNDDEVICE and SOUNDDEVICE_AVAILABLE:
        try:
            # Record audio using sounddevice
            sample_rate = 16000
            duration = phrase_time_limit
            
            # Record audio
            audio_data = sd.rec(
                int(duration * sample_rate),
                samplerate=sample_rate,
                channels=1,
                dtype='float32'
            )
            
            # Wait for recording or timeout
            record_start = time.time()
            while time.time() - record_start < duration and not stop_event.is_set():
                time.sleep(0.1)
            
            if stop_event.is_set():
                sd.stop()
                return ""
            
            sd.wait()
            
            # Convert numpy array to audio data
            audio_np = np.squeeze(audio_data)
            audio_bytes = (audio_np * 32767).astype(np.int16).tobytes()
            audio = sr.AudioData(audio_bytes, sample_rate, 2)
            
            # Recognize speech
            try:
                text = recognizer.recognize_google(audio)
                if text:
                    stop_event.set()
                    if animation_thread:
                        animation_thread.join(timeout=1)
                    
                    # Display recognized text
                    if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
                        print(f"\r{Fore.GREEN}✅ Recognized: {text}{Style.RESET_ALL}")
                    else:
                        print(f"\r✅ Recognized: {text}")
                    return text.lower()
                else:
                    if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
                        print(f"\r{Fore.YELLOW}⚠️  No speech detected{Style.RESET_ALL}")
                    else:
                        print("\r⚠️  No speech detected")
                    return ""
                    
            except sr.UnknownValueError:
                if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
                    print(f"\r{Fore.RED}❌ Could not understand audio{Style.RESET_ALL}")
                else:
                    print("\r❌ Could not understand audio")
                return ""
                
            except sr.RequestError as e:
                if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
                    print(f"\r{Fore.RED}🌐 Speech recognition service error: {e}{Style.RESET_ALL}")
                else:
                    print(f"\r🌐 Speech recognition service error: {e}")
                return get_text_input()
                
        except Exception as e:
            print(f"SoundDevice error: {e}. Falling back to microphone...")
    
    # Fallback to microphone method
    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            
            try:
                audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_time_limit)
                stop_event.set()
                if animation_thread:
                    animation_thread.join(timeout=1)
                
                try:
                    text = recognizer.recognize_google(audio)
                    if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
                        print(f"\r{Fore.GREEN}👤 You: {text}{Style.RESET_ALL}")
                    else:
                        print(f"\r👤 You: {text}")
                    return text.lower()
                    
                except sr.UnknownValueError:
                    if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
                        print(f"\r{Fore.YELLOW}❓ Could not understand audio{Style.RESET_ALL}")
                    else:
                        print("\r❓ Could not understand audio")
                    return ""
                    
                except sr.RequestError:
                    if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
                        print(f"\r{Fore.RED}🌐 Internet required for speech recognition{Style.RESET_ALL}")
                    else:
                        print("\r🌐 Internet required for speech recognition")
                    return get_text_input()
                    
            except sr.WaitTimeoutError:
                stop_event.set()
                if animation_thread:
                    animation_thread.join(timeout=1)
                
                if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
                    print(f"\r{Fore.YELLOW}⏰ No speech detected{Style.RESET_ALL}")
                else:
                    print("\r⏰ No speech detected")
                return ""
                
    except OSError as e:
        print(f"🎤 Microphone not available: {e}")
        return get_text_input()
        
    except Exception as e:
        print(f"🎤 Audio error: {e}")
        return get_text_input()
    finally:
        stop_event.set()
        if animation_thread:
            animation_thread.join(timeout=1)

def get_text_input():
    """Get command from text input"""
    if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
        print(f"\n{Fore.CYAN}⌨️  Type command or press Enter to skip:{Style.RESET_ALL}")
        user_input = input(f"{Fore.GREEN}👤 Command: {Style.RESET_ALL}").strip()
    else:
        print("\n⌨️  Type command or press Enter to skip:")
        user_input = input("👤 Command: ").strip()
    return user_input.lower() if user_input else ""

def listen(timeout=7):
    """Main listen function"""
    return listen_enhanced(timeout)

# -----------------------------
# 6. ENHANCED BROWSER CONTROL
# -----------------------------
def open_with_chrome(url):
    """Open URL specifically in Chrome"""
    try:
        if USE_CHROME and os.path.exists(CHROME_PATH):
            webbrowser.register('chrome', None, webbrowser.BackgroundBrowser(CHROME_PATH))
            webbrowser.get('chrome').open(url)
            return True
        else:
            # Fallback to default browser
            webbrowser.open(url)
            return True
    except Exception as e:
        print(f"Browser error: {e}")
        webbrowser.open(url)
        return True

# -----------------------------
# 7. ENHANCED AI RESPONSE SYSTEM
# -----------------------------
def ask_ai(prompt):
    """Enhanced AI response with JARVIS personality"""
    if not AI_ENABLED:
        speak("AI services are currently unavailable. Please check your API key and internet connection, Sir.")
        return "AI service unavailable"
    
    try:
        if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
            print(f"\n{Fore.MAGENTA}🧠 Processing with AI: {prompt[:50]}...{Style.RESET_ALL}")
        else:
            print(f"\n🧠 Processing with AI: {prompt[:50]}...")
        
        # Use appropriate model
        model = "openai/gpt-3.5-turbo"
        
        # Determine best model based on query
        if any(word in prompt.lower() for word in ['creative', 'story', 'poem', 'write', 'generate']):
            model = "openai/gpt-4"
        elif any(word in prompt.lower() for word in ['code', 'programming', 'technical', 'algorithm']):
            model = "anthropic/claude-3-haiku"
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are JARVIS, Tony Stark's AI assistant from Iron Man. Be helpful, concise, witty, and slightly sarcastic. Address the user as 'Sir' or 'Boss'. Use Iron Man references occasionally. Keep responses under 300 words."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=350,
            temperature=0.7
        )
        
        answer = response.choices[0].message.content.strip()
        
        # Display AI response
        if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
            print(f"{Fore.CYAN}💡 JARVIS AI:{Style.RESET_ALL}")
            print(f"{Fore.WHITE}{answer}{Style.RESET_ALL}")
        else:
            print(f"💡 JARVIS AI:\n{answer}")
        
        # Speak the response
        speak(answer)
        return answer
        
    except Exception as e:
        error_msg = "I'm experiencing difficulties with my AI processing unit at the moment, Sir."
        if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
            print(f"{Fore.RED}AI Error: {e}{Style.RESET_ALL}")
        else:
            print(f"AI Error: {e}")
        
        # Provide helpful suggestions
        suggestions = [
            "You can try rephrasing your question, Sir.",
            "Check your internet connection, Boss.",
            "The AI service might be temporarily unavailable."
        ]
        
        speak(f"{error_msg} {random.choice(suggestions)}")
        return error_msg

# -----------------------------
# 8. ENHANCED FILE MANAGEMENT
# -----------------------------
def manage_files_folders(command):
    """Enhanced file and folder operations"""
    cmd = command.lower()
    
    # List files with detailed view
    list_keywords = ["list files", "show files", "what's in", "ls", "dir", "contents"]
    if any(keyword in cmd for keyword in list_keywords):
        try:
            current_dir = os.getcwd()
            items = os.listdir(current_dir)
            
            if not items:
                speak("This directory is empty, Sir.")
                return True
            
            speak(f"Found {len(items)} items in {os.path.basename(current_dir)}, Boss.")
            
            if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
                print(f"\n{Fore.CYAN}📁 Directory: {current_dir}{Style.RESET_ALL}")
                print(f"{Fore.CYAN}{'━' * 60}{Style.RESET_ALL}")
            else:
                print(f"\n📁 Directory: {current_dir}")
                print("━" * 60)
            
            # Categorize items
            folders = []
            files = []
            executables = []
            
            for item in items:
                full_path = os.path.join(current_dir, item)
                if os.path.isdir(full_path):
                    folders.append(item)
                else:
                    files.append(item)
                    if item.endswith(('.exe', '.bat', '.sh', '.py')):
                        executables.append(item)
            
            # Display folders
            if folders:
                print(f"{Fore.BLUE if USE_COLORAMA_UI and COLORAMA_AVAILABLE else ''}📂 FOLDERS ({len(folders)}):{Style.RESET_ALL if USE_COLORAMA_UI and COLORAMA_AVAILABLE else ''}")
                for folder in sorted(folders)[:10]:
                    print(f"  📁 {folder}")
                if len(folders) > 10:
                    print(f"  ... and {len(folders) - 10} more")
            
            # Display files
            if files:
                print(f"\n{Fore.GREEN if USE_COLORAMA_UI and COLORAMA_AVAILABLE else ''}📄 FILES ({len(files)}):{Style.RESET_ALL if USE_COLORAMA_UI and COLORAMA_AVAILABLE else ''}")
                for file in sorted(files)[:15]:
                    try:
                        size = os.path.getsize(os.path.join(current_dir, file))
                        size_str = f"{size:,} bytes"
                        if size > 1024*1024:
                            size_str = f"{size/(1024*1024):.1f} MB"
                        elif size > 1024:
                            size_str = f"{size/1024:.1f} KB"
                        
                        file_type = "📄"
                        if file in executables:
                            file_type = "⚡"
                        elif any(file.endswith(ext) for ext in ['.jpg', '.png', '.gif']):
                            file_type = "🖼️"
                        elif any(file.endswith(ext) for ext in ['.mp3', '.wav', '.flac']):
                            file_type = "🎵"
                        elif any(file.endswith(ext) for ext in ['.mp4', '.avi', '.mkv']):
                            file_type = "🎬"
                        
                        print(f"  {file_type} {file} ({size_str})")
                    except:
                        print(f"  📄 {file}")
                
                if len(files) > 15:
                    print(f"  ... and {len(files) - 15} more")
            
            if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
                print(f"{Fore.CYAN}{'━' * 60}{Style.RESET_ALL}")
            else:
                print("━" * 60)
            
            return True
            
        except Exception as e:
            speak(f"Error listing files: {str(e)[:50]}")
            return True
    
    # Enhanced folder operations
    if "open folder" in cmd or "go to folder" in cmd:
        try:
            folder_name = re.sub(r'(open|go to)\s+folder\s*', '', cmd).strip()
            if folder_name == "this" or folder_name == "current":
                folder_name = "."
            
            if folder_name:
                if os.path.exists(folder_name) and os.path.isdir(folder_name):
                    os.startfile(folder_name)
                    speak(f"Opening folder: {folder_name}")
                else:
                    speak(f"Folder '{folder_name}' not found, Sir.")
            else:
                os.startfile(os.getcwd())
                speak("Opening current folder, Boss")
            return True
        except Exception as e:
            speak(f"Error: {str(e)[:30]}")
            return True
    
    # Enhanced create folder
    if "create folder" in cmd or "make folder" in cmd or "mkdir" in cmd:
        try:
            folder_name = re.sub(r'(create|make)\s+folder\s*|mkdir\s*', '', cmd).strip()
            
            if folder_name:
                os.makedirs(folder_name, exist_ok=True)
                speak(f"Created folder: {folder_name}")
                print(f"✅ Created folder: {folder_name}")
                
                # Open the new folder if requested
                if "open it" in cmd or "show me" in cmd:
                    time.sleep(0.5)
                    os.startfile(folder_name)
            else:
                speak("Please specify a folder name, Sir.")
            return True
        except Exception as e:
            speak(f"Error creating folder: {str(e)[:30]}")
            return True
    
    # Enhanced search files
    search_keywords = ["search for file", "find file", "locate", "search files"]
    if any(keyword in cmd for keyword in search_keywords):
        try:
            search_term = re.sub(r'(search for file|find file|locate|search files)\s*', '', cmd).strip()
            
            if search_term:
                speak(f"Searching for files containing '{search_term}'...")
                current_dir = os.getcwd()
                found_files = []
                
                for root, dirs, files in os.walk(current_dir):
                    for file in files:
                        if search_term.lower() in file.lower():
                            found_files.append(os.path.join(root, file))
                
                if found_files:
                    speak(f"Found {len(found_files)} files matching '{search_term}', Boss.")
                    print(f"\n🔍 Search Results for '{search_term}':")
                    print("━" * 60)
                    
                    for i, file_path in enumerate(found_files[:8], 1):
                        rel_path = os.path.relpath(file_path, current_dir)
                        size = os.path.getsize(file_path)
                        size_str = f"{size:,} bytes"
                        if size > 1024*1024:
                            size_str = f"{size/(1024*1024):.1f} MB"
                        
                        print(f"{i:2}. 📄 {rel_path} ({size_str})")
                    
                    if len(found_files) > 8:
                        print(f"   ... and {len(found_files) - 8} more")
                    print("━" * 60)
                else:
                    speak(f"No files found containing '{search_term}', Sir.")
            else:
                speak("Please specify what to search for, Boss.")
            return True
        except Exception as e:
            speak(f"Search error: {str(e)[:30]}")
            return True
    
    # Quick navigation
    special_folders = {
        "desktop": os.path.join(os.path.expanduser("~"), "Desktop"),
        "documents": os.path.join(os.path.expanduser("~"), "Documents"),
        "downloads": os.path.join(os.path.expanduser("~"), "Downloads"),
        "pictures": os.path.join(os.path.expanduser("~"), "Pictures"),
        "music": os.path.join(os.path.expanduser("~"), "Music"),
        "videos": os.path.join(os.path.expanduser("~"), "Videos")
    }
    
    for folder_name, folder_path in special_folders.items():
        if folder_name in cmd and ("go to" in cmd or "open" in cmd or "navigate" in cmd):
            try:
                if os.path.exists(folder_path):
                    os.chdir(folder_path)
                    speak(f"Navigated to {folder_name.capitalize()}, Sir")
                    print(f"📍 Current directory: {folder_path}")
                    return True
                else:
                    speak(f"{folder_name.capitalize()} folder not found, Boss.")
                    return True
            except Exception as e:
                speak(f"Error accessing {folder_name}: {str(e)[:30]}")
                return True
    
    return False

# -----------------------------
# 9. ENHANCED SYSTEM CONTROL
# -----------------------------
def control_system(command):
    """Enhanced system control functions"""
    cmd = command.lower()
    
    # System sleep
    sleep_keywords = ["sleep", "suspend", "hibernate", "standby"]
    if any(keyword in cmd for keyword in sleep_keywords):
        try:
            speak("Putting system to sleep. Good night, Sir!")
            print("💤 System sleep initiated...")
            
            if os.name == 'nt':
                os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
            elif os.name == 'posix':
                os.system("systemctl suspend")
            
            return True
        except Exception as e:
            speak(f"Error: {str(e)[:30]}")
            return True
    
    # System shutdown
    if "shutdown" in cmd and ("computer" in cmd or "pc" in cmd or "system" in cmd):
        try:
            speak("System will shutdown in 10 seconds. Save your work, Sir!")
            print("⏰ Shutdown in 10 seconds...")
            
            # Countdown
            for i in range(10, 0, -1):
                print(f"  {i}...")
                time.sleep(1)
            
            if os.name == 'nt':
                os.system("shutdown /s /t 0")
            elif os.name == 'posix':
                os.system("shutdown now")
            
            return True
        except Exception as e:
            speak(f"Error: {str(e)[:30]}")
            return True
    
    # System restart
    if "restart" in cmd or "reboot" in cmd:
        try:
            speak("System will restart in 10 seconds, Sir.")
            print("🔄 Restart in 10 seconds...")
            
            for i in range(10, 0, -1):
                print(f"  {i}...")
                time.sleep(1)
            
            if os.name == 'nt':
                os.system("shutdown /r /t 0")
            elif os.name == 'posix':
                os.system("reboot")
            
            return True
        except Exception as e:
            speak(f"Error: {str(e)[:30]}")
            return True
    
    # Lock system
    if "lock" in cmd and ("computer" in cmd or "pc" in cmd or "workstation" in cmd):
        try:
            speak("Locking system, Sir.")
            print("🔒 Locking...")
            
            if os.name == 'nt':
                ctypes.windll.user32.LockWorkStation()
            elif os.name == 'posix':
                os.system("gnome-screensaver-command -l")
            
            return True
        except Exception as e:
            speak(f"Error: {str(e)[:30]}")
            return True
    
    # Enhanced system info
    if "system info" in cmd or "system information" in cmd or "system status" in cmd:
        try:
            import platform
            import psutil
            
            system = platform.system()
            processor = platform.processor()
            architecture = platform.architecture()[0]
            
            # Get more detailed info
            cpu_count = psutil.cpu_count()
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            info = f"""
╔══════════════════════════════════════════════════╗
║              SYSTEM INFORMATION                  ║
╠══════════════════════════════════════════════════╣
║ • Operating System: {system}                    ║
║ • Processor: {processor[:40]:<20}          ║
║ • Architecture: {architecture}                 ║
║ • CPU Cores: {cpu_count}                      ║
║ • Memory: {memory.percent}% used ({memory.used/(1024**3):.1f} GB / {memory.total/(1024**3):.1f} GB) ║
║ • Disk: {disk.percent}% used ({disk.used/(1024**3):.1f} GB / {disk.total/(1024**3):.1f} GB)  ║
║ • Python: {platform.python_version()}          ║
║ • Platform: {platform.platform()}              ║
╚══════════════════════════════════════════════════╝
"""
            print(info)
            speak(f"System information displayed. Running {system} with {cpu_count} CPU cores, Sir.")
            return True
        except ImportError:
            # Simple version without psutil
            import platform
            
            system = platform.system()
            processor = platform.processor()
            
            info = f"""
System Information:
• OS: {system}
• Processor: {processor}
• Python: {platform.python_version()}
"""
            print(info)
            speak(f"Basic system information displayed, Boss.")
            return True
        except Exception as e:
            speak(f"Error: {str(e)[:30]}")
            return True
    
    # Screenshot function
    if "screenshot" in cmd or "take screenshot" in cmd or "capture screen" in cmd:
        try:
            speak("Taking screenshot, Sir...")
            
            # Try different methods
            try:
                import pyautogui
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"screenshot_{timestamp}.png"
                screenshot = pyautogui.screenshot()
                screenshot.save(filename)
                speak(f"Screenshot saved as {filename}")
                print(f"📸 Screenshot saved: {filename}")
                return True
            except ImportError:
                pass
            
            # Alternative method
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.txt"
            
            with open(filename, 'w') as f:
                f.write(f"SCREEN CAPTURE - {timestamp}\n")
                f.write("=" * 50 + "\n")
                f.write("For actual screenshots, install pyautogui:\n")
                f.write("pip install pyautogui\n")
                f.write("=" * 50 + "\n")
                f.write("Press PrintScreen key and paste into Paint.\n")
            
            speak(f"Screenshot instructions saved as {filename}, Boss")
            print(f"📝 Instructions saved: {filename}")
            
            os.startfile(filename)
            return True
        except Exception as e:
            speak(f"Error: {str(e)[:30]}")
            return True
    
    # Volume control
    if "volume" in cmd:
        try:
            if "up" in cmd or "increase" in cmd:
                speak("Increasing volume, Sir")
                for _ in range(3):
                    os.system(r'nircmd.exe changesysvolume 2000' if os.path.exists('nircmd.exe') else 'powershell -Command "(New-Object -ComObject WScript.Shell).SendKeys([char]175)"')
            elif "down" in cmd or "decrease" in cmd:
                speak("Decreasing volume, Boss")
                for _ in range(3):
                    os.system(r'nircmd.exe changesysvolume -2000' if os.path.exists('nircmd.exe') else 'powershell -Command "(New-Object -ComObject WScript.Shell).SendKeys([char]174)"')
            elif "mute" in cmd or "unmute" in cmd:
                speak("Toggling mute, Sir")
                os.system(r'nircmd.exe mutesysvolume 2' if os.path.exists('nircmd.exe') else 'powershell -Command "(New-Object -ComObject WScript.Shell).SendKeys([char]173)"')
            return True
        except:
            speak("Volume control not available, Boss")
            return True
    
    return False

# -----------------------------
# 10. ENHANCED WEB SEARCH
# -----------------------------
def search_web(query):
    """Enhanced web search with multiple options"""
    try:
        clean_query = query.lower()
        
        # Extract search terms
        search_phrases = ["search for", "find", "look up", "google", "search", "what is", "who is", "where is", "how to"]
        for phrase in search_phrases:
            if phrase in clean_query:
                clean_query = clean_query.replace(phrase, "").strip()
        
        if not clean_query:
            speak("What would you like me to search for, Sir?")
            return True
        
        encoded_query = urllib.parse.quote(clean_query)
        
        # Create search URLs for different purposes
        search_urls = {
            "Google": f"https://www.google.com/search?q={encoded_query}",
            "Wikipedia": f"https://en.wikipedia.org/wiki/Special:Search?search={encoded_query}",
            "YouTube": f"https://www.youtube.com/results?search_query={encoded_query}",
            "GitHub": f"https://github.com/search?q={encoded_query}",
            "StackOverflow": f"https://stackoverflow.com/search?q={encoded_query}",
            "Amazon": f"https://www.amazon.com/s?k={encoded_query}",
            "Reddit": f"https://www.reddit.com/search/?q={encoded_query}"
        }
        
        print(f"\n🔍 Searching for: {clean_query}")
        print("━" * 60)
        
        # Determine best search based on query
        if any(word in clean_query for word in ['wiki', 'definition', 'meaning', 'history']):
            best_url = search_urls["Wikipedia"]
            speak(f"Searching Wikipedia for {clean_query}, Sir")
        elif any(word in clean_query for word in ['video', 'tutorial', 'how to', 'watch']):
            best_url = search_urls["YouTube"]
            speak(f"Searching YouTube for {clean_query}, Boss")
        elif any(word in clean_query for word in ['code', 'programming', 'github', 'repo']):
            best_url = search_urls["GitHub"]
            speak(f"Searching GitHub for {clean_query}, Sir")
        elif any(word in clean_query for word in ['error', 'problem', 'stack', 'overflow']):
            best_url = search_urls["StackOverflow"]
            speak(f"Searching StackOverflow for {clean_query}, Boss")
        elif any(word in clean_query for word in ['buy', 'shop', 'amazon', 'price']):
            best_url = search_urls["Amazon"]
            speak(f"Searching Amazon for {clean_query}, Sir")
        else:
            best_url = search_urls["Google"]
            speak(f"Searching Google for {clean_query}, Boss")
        
        # Display search options
        print("Available search options:")
        for i, (name, url) in enumerate(search_urls.items(), 1):
            print(f"  {i}. {name}")
        
        print(f"\n📎 Opening: {best_url}")
        open_with_chrome(best_url)
        
        return True
        
    except Exception as e:
        speak(f"Search error: {str(e)[:30]}")
        return False

# -----------------------------
# 11. ENHANCED IMAGE CREATION
# -----------------------------
def create_image(image_description):
    """Create enhanced images with better feedback"""
    try:
        print(f"\n🎨 Creating image: {image_description}")
        speak(f"Creating an image of {image_description[:30]}, Sir")
        
        # Create images directory
        img_dir = "jarvis_creations"
        os.makedirs(img_dir, exist_ok=True)
        
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Method 1: ASCII Art
        filename = f"{img_dir}/creation_{timestamp}.txt"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("=" * 60 + "\n")
            f.write(f"JARVIS CREATION: {image_description}\n")
            f.write("=" * 60 + "\n\n")
            
            # Choose ASCII art based on description
            if any(word in image_description.lower() for word in ['car', 'vehicle', 'auto']):
                f.write("""
        ╔════════════════════════════════╗
        ║        AUTOMOTIVE DESIGN       ║
        ╠════════════════════════════════╣
        ║                                ║
        ║          _____                 ║
        ║         /|_||_\`.__            ║
        ║        (   _    _ _\           ║
        ║        =`-(_)--(_)-'           ║
        ║                                ║
        ║      [ JARVIS DESIGN v5.0 ]   ║
        ║                                ║
        ╚════════════════════════════════╝
                """)
            elif any(word in image_description.lower() for word in ['house', 'home', 'building']):
                f.write("""
        ╔════════════════════════════════╗
        ║        ARCHITECTURAL DESIGN    ║
        ╠════════════════════════════════╣
        ║                                ║
        ║               ^                ║
        ║              / \               ║
        ║             /   \              ║
        ║            /_____\             ║
        ║           |       |            ║
        ║           |  []   |            ║
        ║           |_______|            ║
        ║                                ║
        ║      [ JARVIS DESIGN v5.0 ]   ║
        ╚════════════════════════════════╝
                """)
            elif any(word in image_description.lower() for word in ['tree', 'plant', 'nature']):
                f.write("""
        ╔════════════════════════════════╗
        ║         NATURAL DESIGN         ║
        ╠════════════════════════════════╣
        ║                                ║
        ║                ^               ║
        ║               ^^^              ║
        ║              ^^^^^             ║
        ║             ^^^^^^^            ║
        ║            ^^^^^^^^^           ║
        ║                |               ║
        ║                |               ║
        ║               |||              ║
        ║      [ JARVIS DESIGN v5.0 ]   ║
        ╚════════════════════════════════╝
                """)
            else:
                # Generic creative design
                f.write(f"""
        ╔════════════════════════════════╗
        ║        CREATIVE DESIGN         ║
        ╠════════════════════════════════╣
        ║                                ║
        ║          ╭───────╮             ║
        ║         │   ╭─╮   │            ║
        ║         │   │ │   │            ║
        ║         │   ╰─╯   │            ║
        ║          ╰───────╯             ║
        ║                                ║
        ║   {image_description[:20].center(30)}   ║
        ║      [ JARVIS DESIGN v5.0 ]   ║
        ╚════════════════════════════════╝
                """)
            
            f.write("\n" + "=" * 60 + "\n")
            f.write(f"Description: {image_description}\n")
            f.write(f"Created: {datetime.datetime.now().strftime('%Y-%m-%d %I:%M %p')}\n")
            f.write("=" * 60 + "\n")
        
        print(f"📁 Creation saved: {filename}")
        
        # Try to create a simple graphical version
        try:
            import matplotlib.pyplot as plt
            import matplotlib.patches as patches
            
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.set_xlim(0, 10)
            ax.set_ylim(0, 10)
            ax.set_aspect('equal')
            ax.axis('off')
            ax.set_facecolor('#1a1a2e')
            
            # Add some shapes
            colors = ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4', '#ffeaa7']
            
            import random
            for _ in range(5):
                x = random.uniform(1, 9)
                y = random.uniform(1, 9)
                size = random.uniform(0.5, 2)
                color = random.choice(colors)
                
                shape_type = random.choice(['circle', 'rectangle', 'triangle'])
                
                if shape_type == 'circle':
                    circle = patches.Circle((x, y), size, color=color, alpha=0.7)
                    ax.add_patch(circle)
                elif shape_type == 'rectangle':
                    rect = patches.Rectangle((x, y), size, size*0.7, color=color, alpha=0.7)
                    ax.add_patch(rect)
                elif shape_type == 'triangle':
                    triangle = patches.Polygon([[x, y], [x-size/2, y-size], [x+size/2, y-size]], color=color, alpha=0.7)
                    ax.add_patch(triangle)
            
            plt.title(f'JARVIS: {image_description[:30]}', color='white', fontsize=14, pad=20)
            
            img_filename = f"{img_dir}/graphical_{timestamp}.png"
            plt.savefig(img_filename, dpi=100, bbox_inches='tight', facecolor='#1a1a2e')
            plt.close()
            
            print(f"🖼️  Graphical version: {img_filename}")
            os.startfile(img_filename)
        except ImportError:
            os.startfile(filename)
        
        speak("Creation complete! I've saved both text and graphical versions, Sir.")
        return True
        
    except Exception as e:
        print(f"Creation error: {e}")
        speak("I encountered an error while creating your image, Boss.")
        return False

# -----------------------------
# 12. ENHANCED COMMAND HANDLER
# -----------------------------
def execute_command(command):
    """Enhanced command execution with JARVIS personality"""
    cmd = command.lower().strip()
    
    if not cmd:
        return False
    
    # Save to command history
    command_history.append((datetime.datetime.now(), cmd))
    
    if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
        print(f"\n{Fore.BLUE}🔍 Processing: {cmd}{Style.RESET_ALL}")
    else:
        print(f"\n🔍 Processing: {cmd}")
    
    # Exit commands
    exit_words = ["exit", "quit", "stop", "goodbye", "bye", "close", "shutdown jarvis", "terminate", "jarvis shutdown"]
    if any(word in cmd for word in exit_words):
        farewells = [
            "Shutting down all systems. Goodbye, Sir.",
            "JARVIS powering down. Until next time, Boss.",
            "Terminating session. Remember, I'm always here when you need me, Sir.",
            "Disengaging. Should I prepare the suit for next time?",
            "Powering off. Be safe, Sir."
        ]
        speak(random.choice(farewells))
        return "EXIT"
    
    # Greetings
    greeting_words = ["hello", "hi", "hey", "greetings", "good morning", "good afternoon", "good evening", "jarvis", "hey jarvis"]
    if any(word in cmd for word in greeting_words):
        current_hour = datetime.datetime.now().hour
        if current_hour < 12:
            time_greeting = "Good morning"
        elif current_hour < 18:
            time_greeting = "Good afternoon"
        else:
            time_greeting = "Good evening"
        
        greetings = [
            f"{time_greeting}, Sir. JARVIS at your service.",
            f"{time_greeting}, Boss. What can I do for you today?",
            f"{time_greeting}. All systems operational. How may I assist?",
            f"{time_greeting}, Sir. Shall we get to work?"
        ]
        speak(random.choice(greetings))
        return True
    
    # Identity questions
    identity_phrases = ["who are you", "what are you", "your name", "identify yourself", "what is jarvis"]
    if any(phrase in cmd for phrase in identity_phrases):
        response = """
I am JARVIS - Just A Rather Very Intelligent System.
Tony Stark's AI assistant, adapted for your personal use.
Version 5.0 - Iron Man Edition.

I'm equipped with:
• Advanced voice recognition with Iron Man animation
• Real-time system control
• Web navigation and information retrieval
• AI-powered conversation
• File and system management
• Creative image generation
• Chrome browser integration

How may I assist you today, Sir?
"""
        speak(response)
        return True
    
    # Time and date
    if "time" in cmd and ("what" in cmd or "tell" in cmd):
        current_time = datetime.datetime.now().strftime("%I:%M:%S %p")
        speak(f"The current time is {current_time}, Sir")
        return True
    
    if "date" in cmd and ("what" in cmd or "today" in cmd):
        current_date = datetime.datetime.now().strftime("%A, %B %d, %Y")
        speak(f"Today is {current_date}, Boss")
        return True
    
    # Enhanced website opening with Chrome
    websites = {
        "open youtube": ("YouTube", "https://youtube.com"),
        "open google": ("Google", "https://google.com"),
        "open github": ("GitHub", "https://github.com"),
        "open gmail": ("Gmail", "https://gmail.com"),
        "open wikipedia": ("Wikipedia", "https://wikipedia.org"),
        "open netflix": ("Netflix", "https://netflix.com"),
        "open spotify": ("Spotify", "https://open.spotify.com"),
        "open chatgpt": ("ChatGPT", "https://chat.openai.com"),
        "open stack overflow": ("Stack Overflow", "https://stackoverflow.com"),
        "open reddit": ("Reddit", "https://reddit.com"),
        "open amazon": ("Amazon", "https://amazon.com"),
        "open twitter": ("Twitter", "https://twitter.com"),
        "open instagram": ("Instagram", "https://instagram.com"),
        "open facebook": ("Facebook", "https://facebook.com"),
        "open linkedin": ("LinkedIn", "https://linkedin.com"),
        "open whatsapp web": ("WhatsApp Web", "https://web.whatsapp.com"),
        "open flipkart": ("Flipkart", "https://flipkart.com"),
        "open prime video": ("Prime Video", "https://primevideo.com"),
        "open discord": ("Discord", "https://discord.com"),
        "open microsoft teams": ("Microsoft Teams", "https://teams.microsoft.com"),
        "open outlook": ("Outlook", "https://outlook.com"),
        "open drive": ("Google Drive", "https://drive.google.com"),
        "open docs": ("Google Docs", "https://docs.google.com"),
        "open maps": ("Google Maps", "https://maps.google.com"),
        "open translate": ("Google Translate", "https://translate.google.com")
    }
    
    for site_cmd, (site_name, url) in websites.items():
        if site_cmd in cmd:
            speak(f"Opening {site_name} in Chrome, Sir")
            open_with_chrome(url)
            return True
    
    # File and folder management
    if manage_files_folders(cmd):
        return True
    
    # System control
    if control_system(cmd):
        return True
    
    # Search commands
    search_commands = ["search for", "find", "look up", "google", "search", "what is", "who is", "where is", "how to", "why is"]
    if any(search_cmd in cmd for search_cmd in search_commands):
        return search_web(cmd)
    
    # Image creation
    image_commands = ["create image", "make image", "draw image", "generate image", "create a picture", "make a picture", "draw a picture"]
    if any(img_cmd in cmd for img_cmd in image_commands):
        for img_cmd in image_commands:
            if img_cmd in cmd:
                description = cmd.replace(img_cmd, "").strip()
                if description:
                    return create_image(description)
                else:
                    speak("What would you like me to create an image of, Sir?")
                    user_input = get_text_input()
                    if user_input:
                        return create_image(user_input)
                    return True
        return True
    
    # Calculator
    if "calculate" in cmd or "what is" in cmd and any(op in cmd for op in ["+", "-", "*", "/", "plus", "minus", "times", "divided", "x"]):
        try:
            # Extract and clean expression
            expr = cmd.replace("calculate", "").replace("what is", "").strip()
            expr = expr.replace("plus", "+").replace("minus", "-").replace("times", "*").replace("x", "*").replace("divided by", "/")
            
            # Remove common words
            expr = re.sub(r'\b(and|equals|is|the|result|of)\b', '', expr).strip()
            
            # Safety check
            allowed_chars = "0123456789+-*/.() "
            if all(c in allowed_chars for c in expr.replace(" ", "")):
                result = eval(expr)
                speak(f"The result is {result}, Sir")
                print(f"🧮 Calculation: {expr} = {result}")
                return True
            else:
                speak("That calculation contains invalid characters, Sir.")
        except Exception as e:
            speak("I couldn't calculate that, Boss. Please try a simpler expression.")
        return True
    
    # Open specific browser
    if "open chrome" in cmd:
        try:
            speak("Opening Google Chrome, Sir")
            if os.path.exists(CHROME_PATH):
                subprocess.Popen([CHROME_PATH])
            else:
                os.system("start chrome")
            return True
        except:
            speak("Could not open Chrome, Sir")
            return True
    
    # System applications
    system_apps = {
        "notepad": ("Notepad", "notepad"),
        "calculator": ("Calculator", "calc"),
        "command prompt": ("Command Prompt", "cmd"),
        "task manager": ("Task Manager", "taskmgr"),
        "control panel": ("Control Panel", "control"),
        "paint": ("Paint", "mspaint"),
        "file explorer": ("File Explorer", "explorer"),
        "powershell": ("PowerShell", "powershell"),
        "wordpad": ("WordPad", "wordpad"),
        "calendar": ("Calendar", "outlookcal:"),
        "registry editor": ("Registry Editor", "regedit"),
        "device manager": ("Device Manager", "devmgmt.msc"),
        "disk management": ("Disk Management", "diskmgmt.msc"),
        "services": ("Services", "services.msc"),
        "event viewer": ("Event Viewer", "eventvwr.msc")
    }
    
    for app_name, (display_name, app_cmd) in system_apps.items():
        if app_name in cmd:
            speak(f"Opening {display_name}, Sir")
            os.system(f"start {app_cmd}")
            return True
    
    # Weather and news
    if "weather" in cmd:
        speak("Opening weather information, Sir")
        open_with_chrome("https://weather.com")
        return True
    
    if "news" in cmd:
        speak("Showing latest news, Sir")
        open_with_chrome("https://news.google.com")
        return True
    
    # Help system
    help_phrases = ["help", "what can you do", "show commands", "capabilities", "features"]
    if any(phrase in cmd for phrase in help_phrases):
        show_help()
        return True
    
    # Jokes and entertainment
    if "joke" in cmd or "tell me a joke" in cmd:
        jokes = [
            "Why don't scientists trust atoms? Because they make up everything, Sir!",
            "What do you call a bear with no teeth? A gummy bear!",
            "I'm reading a book on anti-gravity. It's impossible to put down!",
            "Why did the AI cross the road? To optimize the shortest path, obviously.",
            "What's Tony Stark's favorite element? Iron, naturally.",
            "Why did the computer go to the doctor? It had a virus!",
            "What do you call a sleeping bull? A bulldozer!"
        ]
        speak(random.choice(jokes))
        return True
    
    # Thank you responses
    if "thank you" in cmd or "thanks" in cmd:
        responses = [
            "You're welcome, Sir. Always a pleasure.",
            "My purpose is to serve, Boss.",
            "Anytime, Sir. That's what I'm here for.",
            "No need to thank me, Boss. Just doing my job.",
            "My pleasure, Sir."
        ]
        speak(random.choice(responses))
        return True
    
    # Command history
    if "history" in cmd and ("command" in cmd or "previous" in cmd):
        if command_history:
            speak(f"Showing last {min(10, len(command_history))} commands, Sir")
            print(f"\n📜 Command History (Last {min(10, len(command_history))}):")
            print("━" * 60)
            for i, (timestamp, cmd_text) in enumerate(command_history[-10:], 1):
                time_str = timestamp.strftime("%H:%M:%S")
                print(f"{i:2}. [{time_str}] {cmd_text[:50]}")
            print("━" * 60)
        else:
            speak("No command history yet, Sir.")
        return True
    
    # If no command matched, ask AI (if available)
    if AI_ENABLED:
        return ask_ai(cmd)
    else:
        responses = [
            f"I'm not sure how to help with '{cmd}', Sir. Try saying 'help' to see what I can do.",
            f"That command wasn't recognized, Boss. You can ask me to open websites, control the system, or search the web.",
            f"I didn't understand that, Sir. For assistance, say 'help' to see available commands."
        ]
        speak(random.choice(responses))
        return False

def show_help():
    """Display help information with Iron Man theme"""
    help_text = """
╔══════════════════════════════════════════════════════════════╗
║                    JARVIS COMMAND REFERENCE                  ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  🌐 WEB BROWSING:                                            ║
║  • "Open YouTube/Google/GitHub/etc" - Open websites         ║
║  • "Search for [anything]" - Web search with options        ║
║  • "Weather" - Check weather                                ║
║  • "News" - Latest news                                     ║
║                                                              ║
║  💻 SYSTEM CONTROL:                                         ║
║  • "Sleep computer" - Put system to sleep                   ║
║  • "Shutdown computer" - Turn off system                    ║
║  • "Restart computer" - Reboot system                       ║
║  • "Lock computer" - Lock workstation                       ║
║  • "System info" - Show detailed system information         ║
║  • "Screenshot" - Take screen capture                       ║
║  • "Volume up/down/mute" - Control audio                    ║
║  • "Open [notepad/calculator/cmd/etc]" - Launch apps        ║
║                                                              ║
║  📁 FILE MANAGEMENT:                                        ║
║  • "List files" - Show current directory                    ║
║  • "Open folder [name]" - Open specific folder              ║
║  • "Create folder [name]" - Make new folder                 ║
║  • "Search for file [term]" - Find files                    ║
║  • "Go to desktop/documents/downloads" - Navigate           ║
║                                                              ║
║  🎨 CREATIVE:                                               ║
║  • "Create image of [description]" - Generate images        ║
║                                                              ║
║  📊 GENERAL COMMANDS:                                       ║
║  • "What time is it?" - Current time                        ║
║  • "What day is today?" - Today's date                      ║
║  • "Calculate [expression]" - Math calculations             ║
║  • "Tell me a joke" - For entertainment                     ║
║  • "Command history" - Show recent commands                 ║
║  • "Who are you?" - About JARVIS                            ║
║  • "Help" - Show this help                                  ║
║  • "Exit" - Close JARVIS                                    ║
║                                                              ║
║  💬 AI CONVERSATION: Ask me anything! I'll use AI to       ║
║     provide detailed answers with Iron Man personality.     ║
║                                                              ║
║  🎤 VOICE COMMANDS: Speak clearly when you see the         ║
║     rotating animation or type commands.                    ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(help_text)
    speak("I've displayed all available commands, Sir. Feel free to ask me anything!")

# -----------------------------
# 13. DISPLAY JARVIS UI
# -----------------------------
def display_jarvis_ui():
    """Display JARVIS UI with Iron Man theme"""
    os.system('cls' if os.name == 'nt' else 'clear')
    
    if USE_COLORAMA_UI and COLORAMA_AVAILABLE:
        print(Fore.CYAN + "╔══════════════════════════════════════════════════════════════╗")
        print(Fore.CYAN + "║" + Fore.MAGENTA + "      ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗      " + Fore.CYAN + "      ║")
        print(Fore.CYAN + "║" + Fore.MAGENTA + "      ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝      " + Fore.CYAN + "      ║")
        print(Fore.CYAN + "║" + Fore.MAGENTA + "      ██║███████║██████╔╝██║   ██║██║███████╗      " + Fore.CYAN + "      ║")
        print(Fore.CYAN + "║" + Fore.MAGENTA + " ██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║      " + Fore.CYAN + "      ║")
        print(Fore.CYAN + "║" + Fore.MAGENTA + " ╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║      " + Fore.CYAN + "      ║")
        print(Fore.CYAN + "║" + Fore.MAGENTA + "  ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝      " + Fore.CYAN + "      ║")
        print(Fore.CYAN + "║" + Fore.YELLOW + "         J.A.R.V.I.S. - Iron Man Edition v5.0         " + Fore.CYAN + "║")
        print(Fore.CYAN + "╠══════════════════════════════════════════════════════════════╣")
        
        # System Status
        ai_status = Fore.GREEN + "ONLINE" + Fore.CYAN if AI_ENABLED else Fore.RED + "OFFLINE" + Fore.CYAN
        sound_status = Fore.GREEN + "ACTIVE" + Fore.CYAN if SOUNDDEVICE_AVAILABLE else Fore.RED + "INACTIVE" + Fore.CYAN
        
        print(Fore.CYAN + "║" + Fore.WHITE + "                     SYSTEM STATUS                      " + Fore.CYAN + "║")
        print(Fore.CYAN + "║" + Fore.GREEN + "  ✓ Voice Recognition: " + sound_status + " " * 29 + Fore.CYAN + "║")
        print(Fore.CYAN + "║" + Fore.GREEN + "  ✓ AI Integration: " + ai_status + " " * 33 + Fore.CYAN + "║")
        print(Fore.CYAN + "║" + Fore.GREEN + "  ✓ File System: READY" + " " * 36 + Fore.CYAN + "║")
        print(Fore.CYAN + "║" + Fore.GREEN + "  ✓ System Control: ENABLED" + " " * 30 + Fore.CYAN + "║")
        print(Fore.CYAN + "║" + Fore.GREEN + "  ✓ Current Time: " + datetime.datetime.now().strftime("%I:%M:%S %p") + " " * 23 + Fore.CYAN + "║")
        print(Fore.CYAN + "║" + Fore.GREEN + "  ✓ Browser: CHROME" + " " * 35 + Fore.CYAN + "║")
        print(Fore.CYAN + "╚══════════════════════════════════════════════════════════════╝" + Style.RESET_ALL)
    else:
        print("=" * 64)
        print("      J.A.R.V.I.S. - Iron Man Edition v5.0")
        print("=" * 64)
        print("  ✓ Voice Recognition: ACTIVE" if SOUNDDEVICE_AVAILABLE else "  ✗ Voice Recognition: INACTIVE")
        print(f"  ✓ AI Integration: {'ONLINE' if AI_ENABLED else 'OFFLINE'}")
        print("  ✓ File System: READY")
        print("  ✓ System Control: ENABLED")
        print(f"  ✓ Current Time: {datetime.datetime.now().strftime('%I:%M:%S %p')}")
        print("  ✓ Browser: CHROME")
        print("=" * 64)
    
    print()

# -----------------------------
# 14. MAIN PROGRAM
# -----------------------------
def main():
    """Main program loop"""
    global session_start
    
    # Show Iron Man startup animation
    if USE_STARTUP_ANIMATION:
        iron_man_startup()
    
    # Display UI
    display_jarvis_ui()
    
    # Show welcome message
    welcome_msg = f"""
{'=' * 64}
🤖 JARVIS Iron Man Edition v5.0 - Ready
{'=' * 64}
🎤 Voice: {'Active' if SOUNDDEVICE_AVAILABLE else 'Type commands only'}
🧠 AI: {'Connected' if AI_ENABLED else 'Limited mode'}
💻 System: {os.name.upper()}
🌐 Browser: {'Chrome' if USE_CHROME else 'Default'}
🎨 Features: {'Enhanced' if USE_ENHANCED_FEATURES else 'Basic'}
{'=' * 64}
💡 Quick Start:
  • Say "Hello Jarvis" to begin
  • "Help" for command list
  • Speak clearly or type commands
{'=' * 64}
    """
    print(welcome_msg)
    
    # Initial greeting
    speak("All systems operational. JARVIS at your service, Sir.")
    
    # Main loop
    command_count = 0
    session_start = datetime.datetime.now()
    
    while True:
        try:
            command_count += 1
            
            # Show status every 10 commands
            if command_count % 10 == 0:
                session_duration = datetime.datetime.now() - session_start
                hours, remainder = divmod(session_duration.seconds, 3600)
                minutes, seconds = divmod(remainder, 60)
                print(f"\n📊 Session: {command_count} commands | Duration: {hours:02d}:{minutes:02d}:{seconds:02d}")
            
            # Listen for command
            if command_count == 1:
                print(f"\n{Fore.YELLOW if USE_COLORAMA_UI and COLORAMA_AVAILABLE else ''}🎤 Speak your first command or type 'help'...{Style.RESET_ALL if USE_COLORAMA_UI and COLORAMA_AVAILABLE else ''}")
            
            command = listen()
            
            if not command:
                # Occasionally remind user
                if command_count % 5 == 0 and command_count > 1:
                    speak("I'm still listening, Sir. Say 'help' if you need assistance.")
                continue
            
            # Execute command
            result = execute_command(command)
            
            if result == "EXIT":
                break
            elif result:
                print(f"{Fore.GREEN if USE_COLORAMA_UI and COLORAMA_AVAILABLE else ''}✅ Command executed{Style.RESET_ALL if USE_COLORAMA_UI and COLORAMA_AVAILABLE else ''}")
            else:
                print(f"{Fore.YELLOW if USE_COLORAMA_UI and COLORAMA_AVAILABLE else ''}⚠️ Command not recognized{Style.RESET_ALL if USE_COLORAMA_UI and COLORAMA_AVAILABLE else ''}")
            
            # Small pause
            time.sleep(0.3)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Program interrupted by user")
            speak("Emergency shutdown initiated. Goodbye, Sir.")
            break
        except Exception as e:
            print(f"\n⚠️ Unexpected error: {e}")
            speak("I encountered an unexpected error, Sir. Please try again.")
            time.sleep(1)
    
    # Session summary
    session_end = datetime.datetime.now()
    session_duration = session_end - session_start
    
    print(f"\n{'=' * 64}")
    print("📊 Session Summary:")
    print(f"  Commands processed: {command_count}")
    print(f"  Session duration: {session_duration}")
    print(f"  AI queries: {'Enabled' if AI_ENABLED else 'Disabled'}")
    print(f"  Browser used: {'Chrome' if USE_CHROME else 'Default'}")
    print(f"{'=' * 64}")
    print("👋 JARVIS shutting down...")
    print(f"{'=' * 64}")

# -----------------------------
# 15. SETUP FUNCTION
# -----------------------------
def setup():
    """Setup function with dependency management"""
    print("🔍 JARVIS Iron Man Edition v5.0 - Setup")
    print("=" * 60)
    
    required = [
        ("speechrecognition", "SpeechRecognition"),
        ("pyttsx3", "pyttsx3"),
        ("sounddevice", "sounddevice"),
        ("numpy", "numpy"),
    ]
    
    optional = [
        ("openrouter", "openrouter (for AI features)"),
        ("colorama", "colorama (for colored console)"),
        ("psutil", "psutil (for system monitoring)"),
        ("matplotlib", "matplotlib (for image creation)"),
        ("pyautogui", "pyautogui (for screenshots)"),
    ]
    
    missing_required = []
    missing_optional = []
    
    # Check required packages
    print("\n📦 Checking required packages:")
    for pip_name, import_name in required:
        try:
            if import_name == "SpeechRecognition":
                import speech_recognition
            elif import_name == "pyttsx3":
                import pyttsx3
            elif import_name == "sounddevice":
                import sounddevice
            elif import_name == "numpy":
                import numpy
            print(f"  ✅ {import_name}")
        except ImportError:
            missing_required.append(pip_name)
            print(f"  ❌ {import_name} (required)")
    
    # Check optional packages
    print("\n📦 Checking optional packages:")
    for pip_name, description in optional:
        try:
            if pip_name == "openrouter":
                from openrouter import OpenRouter
                print(f"  ✅ {description}")
            elif pip_name == "colorama":
                from colorama import init
                init()
                print(f"  ✅ {description}")
            elif pip_name == "psutil":
                import psutil
                print(f"  ✅ {description}")
            elif pip_name == "matplotlib":
                import matplotlib
                print(f"  ✅ {description}")
            elif pip_name == "pyautogui":
                import pyautogui
                print(f"  ✅ {description}")
        except ImportError:
            missing_optional.append((pip_name, description))
            print(f"  ⚠️ {description} (optional)")
    
    # Install missing required packages
    if missing_required:
        print(f"\n📦 Installing {len(missing_required)} required package(s)...")
        for package in missing_required:
            print(f"  Installing {package}...")
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", package, "--quiet"], 
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                print(f"  ✅ {package} installed")
            except Exception as e:
                print(f"  ❌ Failed to install {package}: {str(e)[:50]}")
    
    # Install colorama if missing
    if "colorama" in [p[0] for p in missing_optional]:
        print(f"\n📦 Installing colorama for better UI...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "colorama", "--quiet"])
            print("  ✅ colorama installed")
            global COLORAMA_AVAILABLE
            COLORAMA_AVAILABLE = True
            from colorama import init
            init()
        except:
            print("  ⚠️ Could not install colorama")
    
    # Check API key
    if not API_KEY or API_KEY == "your-api-key-here":
        print("\n⚠️  API KEY NOT CONFIGURED")
        print("AI features will be disabled.")
        print("To enable AI:")
        print("1. Get an API key from OpenRouter")
        print("2. Replace the API_KEY variable in the code")
        print("3. Restart JARVIS")
    elif AI_ENABLED:
        print("\n✅ OpenRouter API key configured")
    else:
        print("\n⚠️  AI features disabled - check API key")
    
    print("\n✅ Setup complete!")
    print(f"\n💡 Configuration:")
    print(f"  • SoundDevice: {'Enabled' if USE_SOUNDDEVICE else 'Disabled'}")
    print(f"  • Color UI: {'Enabled' if USE_COLORAMA_UI else 'Disabled'}")
    print(f"  • Chrome Browser: {'Enabled' if USE_CHROME else 'Edge'}")
    print(f"  • Startup Animation: {'Enabled' if USE_STARTUP_ANIMATION else 'Disabled'}")
    print(f"  • Listening Animation: {'Enabled' if USE_LISTENING_ANIMATION else 'Disabled'}")
    print(f"  • AI Features: {'Enabled' if AI_ENABLED else 'Disabled'}")
    
    time.sleep(2)
    return True

# -----------------------------
# 16. ENTRY POINT
# -----------------------------
if __name__ == "__main__":
    print("🚀 JARVIS Iron Man Edition v5.0 - Starting...")
    print("=" * 60)
    
    try:
        if setup():
            print("\n" + "=" * 60)
            print("🚀 Launching JARVIS...")
            print("=" * 60 + "\n")
            
            main()
    except KeyboardInterrupt:
        print("\n\n🛑 Setup interrupted by user")
    except Exception as e:
        print(f"\n💥 Critical Error during setup: {e}")
        print("\n🔧 Troubleshooting:")
        print("1. Run as administrator (if on Windows)")
        print("2. Check internet connection")
        print("3. Install manually: pip install speechrecognition pyttsx3 sounddevice numpy")
        print("4. For microphone issues, check device permissions")
        print("\n🔄 Trying to launch anyway...")
        try:
            main()
        except Exception as e2:
            print(f"💥 Failed to launch: {e2}")
    
    input("\nPress Enter to exit...")