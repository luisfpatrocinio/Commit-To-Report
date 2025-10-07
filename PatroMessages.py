import subprocess
import os
import pyperclip
import sys
import json
from datetime import datetime, timedelta
import re # Added for ANSI code stripping
# Gemini API library import
import google.generativeai as genai
from typing import Optional # For optional typing

# --- Added: .env import and loading ---
try:
    # Tries to load environment variables from .env
    from dotenv import load_dotenv
    load_dotenv() # Loads variables from the .env file in the script/execution folder
except ImportError:
    print("Warning: The 'python-dotenv' library is not installed. The API key will only be searched for in system environment variables.")
# ----------------------------------------------------


# Environment variable for the API key (user must configure this)
# In a real environment, the user must ensure that GEMINI_API_KEY is configured.
API_KEY = os.environ.get("GEMINI_API_KEY", "")


SETTINGS_FILE = 'settings.json'
DEFAULT_SETTINGS = {
    "show_hashes": True,
    "show_debug_messages": False, # NEW SETTING: Controls display of debug messages
    "report_language": "English",  # NEW SETTING: Sets the output language for the report
    "colors": {
        "success_hex": "#2ecc71", # Green for success
        "error_hex": "#e74c3c",   # Red for errors
        "warning_hex": "#f1c40f", # Yellow for warnings
        "header_hex": "#3498db"   # Blue for headers/info
    }
}

# --- GLOBAL COLOR CONFIGURATION (ANSI) ---
# Maps semantic colors to ANSI codes for console output.
ANSI_COLORS = {
    "SUCCESS": "\033[92m", # Light Green
    "ERROR": "\033[91m",   # Light Red
    "WARNING": "\033[93m", # Light Yellow
    "HEADER": "\033[94m",  # Light Blue
    "RESET": "\033[0m"
}
# Global dictionary that will store the Hex colors loaded from settings.json
APP_COLORS = {}
# Global variable to control debug output
DEBUG_ENABLED = False

# --- UNIFIED SYSTEM INSTRUCTION CORE (Language-Agnostic Template) ---
SYSTEM_INSTRUCTION_CORE = (
    "You are a Daily Report assistant for game development. "
    "Your task is to analyze raw commit messages, planned focus, and blockers, "
    "and generate a concise Daily Report in **{target_language}**, following the provided standard format. "
    "Summarize the advances in a single line (maximum 150 characters), maintaining objectivity and "
    "**AVOIDING ANY EMOJI in the summary text and Focus/Blocker items**."
    "The output format MUST strictly be the following, using ONLY the emojis indicated in the headers, with no additional introduction or conclusion: "
    ":white_check_mark: **Advances:** [One-line summary]\n"
    ":pencil: **Focus:** [List of focus items, starting with '*']\n"
    ":warning: **Blockers:** [Issues or N/A]"
)
# --- LANGUAGE MAPPING (Only UI/Console Strings) ---
LANG_MAPPING = {
    "English": {
        "target_lang_name": "English",
        "advances_input_header": "ADDITIONAL MANUAL ADVANCES",
        "focus_input_header": "PLANNED FOCUS FOR TODAY",
        "blocks_input_header": "BLOCKERS / ISSUES",
        "blocks_na": "N/A",
        "report_header_text": "", 
    },
    "Portuguese": {
        "target_lang_name": "Português",
        "advances_input_header": "AVANÇOS MANUAIS ADICIONAIS",
        "focus_input_header": "FOCO PLANEJADO PARA HOJE",
        "blocks_input_header": "BLOQUEIOS / PROBLEMAS",
        "blocks_na": "N/A",
        "report_header_text": "",
    }
}
# ----------------------------------------

def strip_ansi_codes(text: str) -> str:
    """Removes ANSI color codes from a string for accurate length calculation."""
    # Pattern to match ANSI escape sequences (e.g., \033[92m)
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)

def debug_print(text: str):
    """Prints a debug message only if the DEBUG_ENABLED flag is true."""
    if DEBUG_ENABLED:
        print(colorize_text(f"[DEBUG] {text}", "WARNING"))

def colorize_text(text: str, color_name: str) -> str:
    """
    Applies ANSI codes to the text to color the console output, 
    using semantic color keys (SUCCESS, ERROR, etc.).
    """
    # Note: The code uses the semantic name to get the corresponding ANSI code.
    color_code = ANSI_COLORS.get(color_name.upper(), ANSI_COLORS["RESET"])
    return f"{color_code}{text}{ANSI_COLORS['RESET']}"

# --- GLOBAL CONFIGURATION ---
# Defines the script directory and the full path to the debug file.
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEBUG_PROMPT_FILENAME = "lastPrompt.txt"  # Renamed debug file
DEBUG_PROMPT_FILE = os.path.join(SCRIPT_DIR, DEBUG_PROMPT_FILENAME)
# --------------------------


def get_lang_config(settings):
    """Retrieves the language configuration based on settings, defaulting to English."""
    lang = settings.get("report_language", "English")
    # Returns the configuration for the language, or falls back to English if the set language is not supported
    return LANG_MAPPING.get(lang, LANG_MAPPING["English"])


def display_header():
    """
    Clears the terminal and displays a centered header (modular for other projects).
    """
    # Clears the terminal for Windows/Linux/macOS
    os.system('cls' if os.name == 'nt' else 'clear')

    TITLE = "COMMIT-TO-REPORT (GEMINI-AI AUTOMATION TOOL)"
    LINE = "================================================="
    WIDTH = 65

    def center_colored_text(colored_text):
        """Centers text by calculating width without ANSI codes."""
        text_length = len(strip_ansi_codes(colored_text))
        padding = (WIDTH - text_length) // 2
        return " " * padding + colored_text
    
    # Apply color before centering
    colored_title = colorize_text(TITLE, "HEADER")
    colored_line = colorize_text(LINE, "HEADER")
    
    header_lines = [
        "",
        center_colored_text(colored_line),
        center_colored_text(colored_title),
        center_colored_text(colored_line),
        ""
    ]
    
    # Output the centered header
    print("\n".join(header_lines))


def display_credits():
    """
    Displays the developer credit message when the program ends.
    """
    WIDTH = 65
    GITHUB_URL = "https://github.com/luisfpatrocinio"
    
    # Helper to center text without counting ANSI codes
    def center_colored_text(colored_text):
        text_length = len(strip_ansi_codes(colored_text))
        padding = (WIDTH - text_length) // 2
        return " " * padding + colored_text

    
    colored_title = colorize_text('COMMIT-TO-REPORT', 'HEADER')
    colored_creator = colorize_text('Patrocinio', 'SUCCESS')
    colored_github = colorize_text(GITHUB_URL, 'SUCCESS')
    colored_thanks = colorize_text('Thank you for using it!', 'SUCCESS')
    
    credit_lines = [
        "",
        center_colored_text(colorize_text("-" * WIDTH, "HEADER")),
        center_colored_text(f"|--- {colored_title} ---|"),
        center_colored_text(f"Created by: {colored_creator}"),
        center_colored_text(f"GitHub: {colored_github}"),
        "",
        center_colored_text(colored_thanks),
        "",
        center_colored_text(colorize_text("-" * WIDTH, "HEADER")),
    ]
    
    print("\n".join(credit_lines))


def load_settings():
    """
    Loads settings from the settings.json file. Creates one if it doesn't exist.
    Initializes the global DEBUG_ENABLED flag.
    """
    global APP_COLORS, DEBUG_ENABLED

    if not os.path.exists(SETTINGS_FILE):
        print(colorize_text("Configuration file not found. Creating a new one with default settings.", "WARNING"))
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(DEFAULT_SETTINGS, f, indent=4)
        print(colorize_text("Successfully created 'settings.json'.", "SUCCESS"))
    else:
        print(colorize_text("Successfully read configurations from 'settings.json'.", "SUCCESS"))
    
    with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
        settings = json.load(f)
    
    # Stores the loaded Hex colors (only for documentation/reference)
    APP_COLORS.update(settings.get("colors", DEFAULT_SETTINGS["colors"]))

    # Initialize the global debug flag
    DEBUG_ENABLED = settings.get("show_debug_messages", False)
    debug_print(f"Debug Mode is {'ENABLED' if DEBUG_ENABLED else 'DISABLED'}")

    return settings

def get_commit_message(commit_hash):
    """
    Fetches the full commit message from its hash using the git command.
    """
    try:
        command = ['git', 'show', '--no-patch', '--no-notes', '--pretty=format:%B', commit_hash]
        result = subprocess.run(command, capture_output=True, text=True, check=True, encoding='utf-8')
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        # Common error if the script is not in the repository or the hash is invalid
        print(colorize_text(f"Error fetching commit {commit_hash}: {e.stderr.strip()}", "ERROR"), file=sys.stderr)
        return None
    except FileNotFoundError:
        print(colorize_text("Error: The 'git' command was not found. Make sure Git is installed and in your PATH.", "ERROR"), file=sys.stderr)
        return None

def get_commit_timestamp(commit_hash):
    """
    Fetches the timestamp of a commit from its hash.
    """
    try:
        # The %ad format with --date=format... returns the author date, formatted.
        command = ['git', 'show', '--no-patch', '--no-notes', '--pretty=format:%ad', '--date=format:%Y-%m-%d %H:%M:%S', commit_hash]
        result = subprocess.run(command, capture_output=True, text=True, check=True, encoding='utf-8')
        return result.stdout.strip()
    except subprocess.CalledProcessError:
        return None
    except FileNotFoundError:
        return None

def format_message(commit_hash, timestamp, message, show_hashes):
    """
    Formats the commit message based on configurations.
    """
    output = ""
    if show_hashes:
        output += f"Commit Hash: {commit_hash}\n"
    output += f"Timestamp: {timestamp}\n"
    output += f"{message}\n"
    output += "-"*50 + "\n"
    return output

def compile_messages(hashes, show_hashes):
    """
    Compiles messages, timestamps, and hashes into a single formatted string.
    """
    messages = []
    for h in hashes:
        msg = get_commit_message(h)
        timestamp = get_commit_timestamp(h)
        if msg and timestamp:
            messages.append(format_message(h, timestamp, msg, show_hashes))
    return "".join(messages)

def get_commits_by_date_range(show_hashes):
    """
    Fetches commits for the required period:
    - Monday (day 0): Takes 3 days (Fri, Sat, Sun) + Today. Total of 4 days in the filter to include 72h + Monday commits.
    - Other days: Takes 2 days (Today and Yesterday).
    """
    today = datetime.now()
    
    # 0 = Monday, 6 = Sunday
    if today.weekday() == 0:  
        # Monday: step back 3 days (to include Friday)
        days_to_look_back = 3
        debug_print("Monday detected: Setting look back to 3 days.")
        print(colorize_text("Monday detected: Fetching commits from the last 3 working days (Friday, Saturday, Sunday) + Today.", "HEADER")) 
    else:
        # Tuesday to Friday: step back 1 day (to include yesterday)
        days_to_look_back = 1
        debug_print("Weekday detected: Setting look back to 1 day.")
        print(colorize_text("Fetching commits from yesterday and today.", "HEADER"))

    # Calculates the start date (start of the day 'days_to_look_back' ago)
    since_date_dt = today - timedelta(days=days_to_look_back)
    
    # Date format for Git (YYYY-MM-DD)
    since_date = since_date_dt.strftime('%Y-%m-%d')
    until_date = (today + timedelta(days=1)).strftime('%Y-%m-%d') # Goes up to the end of today
    
    
    print(colorize_text(f"Filtering commits since {since_date} (exclusive) until {today.strftime('%Y-%m-%d')} (inclusive)...", "HEADER"))
    debug_print(f"Git log filter: --since={since_date} --until={until_date}")


    try:
        # --since and --until are used to restrict the period
        command = ['git', 'log', 
            f'--since={since_date}', 
            f'--until={until_date}',
            '--pretty=format:%H'
        ]
        result = subprocess.run(command, capture_output=True, text=True, check=True, encoding='utf-8')
        hashes = result.stdout.strip().split('\n')
        
        # Filters empty hashes that may appear if there are no commits
        valid_hashes = [h for h in hashes if h]
        
        if not valid_hashes:
            print(colorize_text("No commits found in the specified period.", "WARNING"))
            return None

        return compile_messages(valid_hashes, show_hashes)

    except subprocess.CalledProcessError as e:
        print(colorize_text(f"Error getting commits by date: {e.stderr}", "ERROR"), file=sys.stderr)
        return None


def configure_gemini_model() -> Optional[genai.GenerativeModel]:
    """
    Configures and returns the Gemini GenerativeModel instance.
    """
    global API_KEY
    if not API_KEY:
        print(colorize_text("Error: The GEMINI_API_KEY environment variable was not found.", "ERROR"), file=sys.stderr)
        print(colorize_text("Please configure it to use the automatic Daily Report mode.", "ERROR"))
        return None

    try:
        genai.configure(api_key=API_KEY)
        
        # Model configuration: Lower temperature and more tokens for stability
        config = {
            "temperature": 0.1,  # More focused on the instruction and less creative (more stable)
            "max_output_tokens": 2048 # Increased to provide processing margin
        }
        
        # Using gemini-2.5-flash
        return genai.GenerativeModel(model_name="gemini-2.5-flash", generation_config=config)
    except Exception as e:
        print(colorize_text(f"Error configuring the Gemini model: {e}", "ERROR"), file=sys.stderr)
        return None

def generate_daily_report(model: genai.GenerativeModel, raw_commits: str, custom_advances: str = "", focus: str = "", blocks: str = "", lang_config: dict = LANG_MAPPING["English"]) -> Optional[str]:
    """
    Generates the summarized Daily Report using Gemini AI in a single submission.
    Uses the language configuration provided.
    """
    
    # --- Formatting Advances using dynamic headers ---
    all_advances_input = raw_commits
    if custom_advances.strip():
        # Use the specific language header for manual advances
        all_advances_input += f"\n--- {lang_config['advances_input_header']} ---\n{custom_advances}\n"
    
    # Get the instruction core and inject the target language name
    system_instruction = SYSTEM_INSTRUCTION_CORE.format(target_language=lang_config['target_lang_name'])
    
    # Checks and formats Focus and Blockers items into lists
    if focus:
        focus_list = "\n".join([f"* {item.strip()}" for item in focus.split(',') if item.strip()])
    else:
        focus_list = f"* {lang_config['blocks_na']}"
        
    # Defines the Blockers text.
    blocks_text = lang_config['blocks_na'] if blocks.lower().strip() in ('n/a', 'none', lang_config['blocks_na'].lower(), '') else blocks

    # Prepares the prompt, ensuring the model knows its role and format
    user_prompt = (
        f"{system_instruction}\n\n" # Use the target language instruction
        f"Generate a team Daily Report based on the following information:\n\n"
        f"--- COMMIT MESSAGES AND ADVANCES ---\n{all_advances_input}\n"
        f"--- {lang_config['focus_input_header']} ---\n{focus_list}\n\n"
        f"--- {lang_config['blocks_input_header']} ---\n{blocks_text}\n\n"
        f"Generate the report now, strictly following the three-point format (Advances, Focus, Blockers) and the system instruction."
    )

    try:
        print(colorize_text("\nGenerating Daily Report with Gemini AI...", "HEADER"))
        
        # --- Prompt Size Warning ---
        prompt_size = len(user_prompt.encode('utf-8'))
        print(f"Prompt Size (in bytes): {prompt_size}")
        # -------------------------------------

        # --- Saves the prompt for debugging before calling the API ---
        try:
            with open(DEBUG_PROMPT_FILE, "w", encoding='utf-8') as f:
                f.write(user_prompt)
            print(colorize_text(f"✔ Prompt saved to '{DEBUG_PROMPT_FILENAME}' for debugging.", "SUCCESS"))
        except Exception as e:
            print(colorize_text(f"Error saving debug prompt: {e}", "ERROR"), file=sys.stderr)
        # -----------------------------------------------------------------
        
        # --- Single Submission Logic ---
        response = model.generate_content(
            contents=user_prompt
        )
        
        # Checks the validity of the response BEFORE accessing response.text
        if response.candidates and response.candidates[0].content and response.candidates[0].content.parts:
            # Success: Extracts the text
            text = response.text.strip()
            
            # Replaces the emoji markers in the output with the actual emoji for display/copy
            text = text.replace(":white_check_mark:", "✅")
            text = text.replace(":pencil:", "📝")
            text = text.replace(":warning:", "⚠️")
            return text
        else:
            # Generation failure (finish_reason)
            finish_reason = response.candidates[0].finish_reason if response.candidates and response.candidates[0].finish_reason else "UNKNOWN"
            error_message = f"Generation failed (Finish Reason: {finish_reason}). Check the file '{DEBUG_PROMPT_FILENAME}'."
            
            # If the failure is security-related (FINISH_REASON_SAFETY), adds message
            if finish_reason == 2: # 2 = FINISH_REASON_SAFETY
                error_message += " Probable cause: The prompt content violated safety policies."
                
            raise Exception(error_message)

    except Exception as e:
        print(colorize_text(f"\nError in Gemini API call: {e}", "ERROR"), file=sys.stderr)
        return None

def main():
    """
    Main function to generate the automatic Daily Report.
    """
    display_header() # New header

    settings = load_settings()
    lang_config = get_lang_config(settings) # Load language configuration
    show_hashes = settings.get("show_hashes", True)
    
    # ----------------------------------------------------------------------
    # 1. Get Commits (Automatic - 2 or 3 days)
    # ----------------------------------------------------------------------
    model = configure_gemini_model()
    if not model:
        print(colorize_text("Adjust your API Key and try again.", "ERROR"))
        return

    # Always fetches the raw data for AI analysis (with hashes)
    raw_commits = get_commits_by_date_range(show_hashes=True) 
    
    if not raw_commits:
        print(colorize_text("No commits found in the period to generate the report.", "WARNING"), file=sys.stderr)
        # Allows continuing even without commits, if there are manual advances
    
    # ----------------------------------------------------------------------
    # 2. Collect Focus, Blockers, and Manual Advances
    # ----------------------------------------------------------------------
    print(colorize_text("\n--- ADDITIONAL INFORMATION FOR THE REPORT ---", "HEADER"))
    custom_advances = input("Advances made that are NOT in the commits (or leave empty): ").strip()
    focus = input("Planned focus for today (separated by commas, e.g.: 'fix bug X, start feature Y'): ").strip()
    blocks = input(f"Blockers or issues ({lang_config['blocks_na']} if none): ").strip()
    
    # If there are NO commits NOR manual advances, exit
    if not raw_commits and not custom_advances:
        print(colorize_text("\nNo advances (commits or manual) to generate the report. Exiting.", "WARNING"), file=sys.stderr)
        return
        
    # ----------------------------------------------------------------------
    # 3. Generate Report via Gemini AI
    # ----------------------------------------------------------------------
    report = generate_daily_report(model, raw_commits, custom_advances, focus, blocks, lang_config)
    
    if not report:
        print(colorize_text("Could not generate the report. Exiting.", "ERROR"), file=sys.stderr)
        return

    # Compiles the final text (WITHOUT the header in the text body)
    compiled_text_body = report
    output_filename = "daily_report.txt"
    
    # Full header for display/copy (uses dynamic text from language config)
    # Since report_header_text is now "", full_report_text contains ONLY the AI body.
    full_report_text = lang_config['report_header_text'] + compiled_text_body


    # ----------------------------------------------------------------------
    # 4. Display, Ask for Editing, and Save
    # ----------------------------------------------------------------------
    print(colorize_text("\n" + "="*70, "HEADER"))
    print(colorize_text("GENERATED DAILY REPORT:", "HEADER"))
    print(colorize_text("="*70, "HEADER"))
    print(compiled_text_body) # Displays ONLY the body
    print(colorize_text("="*70, "HEADER"))
    
    
    # Saves the file temporarily for editing (uses the FULL text)
    with open(output_filename, "w", encoding='utf-8') as f:
        f.write(full_report_text)

    # Copies the FULL text to the clipboard
    try:
        pyperclip.copy(full_report_text)
        print(colorize_text("\n✔ Success! The report has been copied to the clipboard.", "SUCCESS"))
    except pyperclip.PyperclipException as e:
        print(colorize_text(f"\n! Warning: Could not copy to clipboard. Error: {e}", "WARNING"), file=sys.stderr)
    
    # Asks about editing
    save_choice = input("Do you want to save the report to a file? (y/n): ").strip().lower()

    if save_choice == 'y':
        edit_choice = input("Do you want to edit the report before saving permanently? (y/n): ").strip().lower()
        
        if edit_choice == 'y':
            try:
                # Tries to open the file in the default text editor
                if sys.platform == "win32":
                    os.system(f'notepad "{output_filename}"')
                elif sys.platform == "darwin":
                    os.system(f'open -e "{output_filename}"') # For macOS
                else:
                    os.system(f'nano "{output_filename}"') # For Linux/Others
                    
                # Reloads the content after editing to save
                with open(output_filename, 'r', encoding='utf-8') as f:
                    # This text (final_text) is what was edited/saved by the user.
                    final_text = f.read()
                
                print(colorize_text(f"\n✔ Report edited and permanently saved to '{output_filename}'.", "SUCCESS"))
                    
            except Exception as e:
                print(colorize_text(f"\n! Error opening the editor. The file was saved to '{output_filename}'. Error: {e}", "ERROR"), file=sys.stderr)
        else:
             # Already saved with the original AI text in the previous step
             print(colorize_text(f"\n✔ Report permanently saved to '{output_filename}'.", "SUCCESS"))

    else:
        # If not saving, removes the temporary file
        if os.path.exists(output_filename):
            os.remove(output_filename)
            print(colorize_text("\nReport not saved to file.", "WARNING"))

    # Final Credits
    display_credits()


if __name__ == "__main__":
    main()
