# **Commit-To-Report**

## **🚀 Overview**

The **Commit-To-Report** is a Python command-line utility designed to automate the painful process of compiling daily development reports.

It intelligently reads **recent Git commit history**, applies **smart date filtering** (handling weekend breaks automatically), combines this data with **manual team input** (Custom Advances, Focus, Blockers), and uses the **Gemini AI** to summarize everything into a single, concise, and formatted team report ready for copying.

### **Key Features**

- **AI Summarization:** Uses Google's **Gemini-2.5-Flash** model to convert raw commit messages and manual updates into a single, structured, one-line _Advances_ summary.
- **Smart Date Filtering:** Automatically collects commits from the last 2 days (or the **last 3 days \+ Monday** if executed on a Monday).
- **Custom Input Integration:** Allows the user to input **advances not covered by commits**, **planned focus**, and **blockers** for a complete report.
- **Copy-Paste Ready:** Generates reports in a standard, copy-paste ready format (@everyone 🚀 Daily Report Time\! 🚀...).
- **Aesthetics & Usability:** Features a centralized command-line interface with customizable colors (via settings.json) and developer credits.

## **⚙️ Installation & Setup**

### **1\. Prerequisites**

- **Python 3.8+**
- **Git** installed and accessible in your system's PATH.

### **2\. Dependencies**

Install the required Python packages using pip:

pip install google-generativeai python-dotenv pyperclip

### **3\. API Key Configuration**

To use the automated report generation, you must configure your Gemini API Key.

1. Get your key from \[Google AI Studio\].
2. Create a file named **.env** in the same directory as the script (get_commit_messages.py).
3. Add your key to the file in the following format:

GEMINI_API_KEY="YOUR_API_KEY_HERE"

## **🏃 How to Run**

1. Navigate to the **root directory** of your Git repository in the terminal.
2. Execute the script:

python get_commit_messages.py

### **Command Flow**

The script will automatically initiate the report generation:

1. **Commit Fetch:** Automatically fetches commits from the relevant period (Today/Yesterday or Weekend).
2. **Input:** Prompts you to manually enter **Custom Advances**, **Focus for Today**, and **Blockers**.
3. **AI Generation:** Sends the data to Gemini for summarization.
4. **Output:** Displays the final, formatted report and **copies it to your clipboard**.
5. **Confirmation:** Asks if you want to save the final report to daily_report.txt and optionally edit it.

## **🎨 Configuration (settings.json)**

You can customize the script's behavior by modifying the settings.json file generated upon first run:

| Setting     | Default    | Description                                                                                                         |
| :---------- | :--------- | :------------------------------------------------------------------------------------------------------------------ |
| show_hashes | true       | If true, includes the commit hash and timestamp in the raw data sent to the AI (recommended for better AI context). |
| colors      | _(Object)_ | Defines the HEX colors for the console output (mapped to ANSI codes).                                               |
