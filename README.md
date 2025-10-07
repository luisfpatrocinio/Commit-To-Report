# **Commit-To-Report**

## **🚀 Overview**

The **Commit-To-Report** is a Python command-line utility designed to automate the painful process of compiling daily development reports.

It intelligently reads recent **Git commit history** (handling weekend breaks automatically), combines this data with **manual team input** (Custom Advances, Focus, Blockers), and uses the **Gemini AI** model to summarize everything into a single, concise, and structured team report.

### **Key Features**

- **AI Summarization:** Uses Google's **Gemini-2.5-Flash** to convert raw commit messages and manual input into a single, structured, and concise report.
- **Intelligent Date Filtering:** Automatically collects commits from the last 2 days, or the last **3 days (Friday, Saturday, Sunday)** if executed on a **Monday**.
- **User Input Integration:** Allows manual input of **Custom Advances**, **Focus**, and **Blockers** to be included in the AI prompt.
- **Multi-Language Support:** Configure the output language (English or Portuguese) directly in settings.json.
- **Customizable Output:** Uses settings.json for fine-tuning display (e.g., showing commit hashes, console colors, and debug mode).
- **Presentation Ready:** Clears the console, displays a clean, centered header, and copies the final report directly to your clipboard.

## **⚙️ Installation & Setup**

### **1\. Prerequisites**

- **Python 3.8+**
- **Git** installed and accessible in your system's PATH.

### **2\. Dependencies**

Install the required Python packages using pip:

pip install \-r requirements.txt

### **3\. API Key Configuration**

To use the automated report generation, you must configure your Gemini API Key.

1. Get your key from Google AI Studio.
2. Create a file named **.env** in the same directory as the script (get_commit_messages.py).
3. Add your key to the file in the following format:

GEMINI_API_KEY="YOUR_API_KEY_HERE"

## **🏃 How to Run**

1. Navigate to the **root directory** of your Git repository in the terminal.
2. Execute the script:

python get_commit_messages.py

### **Command Flow**

The script will guide you through the process:

1. **Commit Fetch:** Automatically fetches commits from the relevant period (Today/Yesterday or Weekend).
2. **Input:** Prompts you to manually enter **Custom Advances** (work not covered by commits), **Focus for Today**, and **Blockers**.
3. **AI Generation:** Sends the structured data to the Gemini model for summarization and formatting.
4. **Output:** Displays the final, formatted report and copies it to your clipboard instantly.
5. **Confirmation:** Asks if you want to save the final report to daily_report.txt and optionally edit it in your text editor.

## **🎨 Configuration (settings.json)**

The settings.json file is generated on first run and allows you to customize core features, including internationalization and console appearance.

| Setting                 | Default    | Description                                                                                                      |
| :---------------------- | :--------- | :--------------------------------------------------------------------------------------------------------------- |
| **report_language**     | "English"  | Sets the language for the final report. Supported: "English" / "Portuguese".                                     |
| **show_hashes**         | true       | If true, includes the commit hash and timestamp in the raw data sent to the AI (recommended for better context). |
| **show_debug_messages** | false      | If **true**, displays detailed logs of the script's execution and internal steps.                                |
| **colors**              | _(Object)_ | Defines the HEX colors for the console output (mapped to ANSI codes).                                            |
