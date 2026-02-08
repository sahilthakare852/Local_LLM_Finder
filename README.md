# Local LLM Finder

This tool analyzes your computer's hardware (CPU, RAM, GPU) and consults Google's Gemini AI to recommend the best Large Language Models (LLMs) that you can run locally on your specific machine.

## Features

- **Automatic Hardware Detection**: Scans your OS, Architecture, CPU details, RAM, and GPU information (supports macOS `system_profiler`).
- **Personalized Recommendations**: Sends your hardware specs to Gemini to get tailored advice.
- **Rich Output**: Displays recommendations in a clean, easy-to-read Markdown table directly in your terminal.
- **Smart Model Selection**: Automatically finds the best available Gemini model key to use for the analysis.

## Prerequisites

- Python 3.x
- A Google Gemini API Key (get one from [Google AI Studio](https://aistudio.google.com/))

## Installation

1.  Clone or navigate to this directory.
2.  Install the required dependencies:

    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  **Set your Gemini API Key**:
    You need to set the `GOOGLE_API_KEY` environment variable.

    ```bash
    export GOOGLE_API_KEY='your_actual_api_key_here'
    ```

2.  **Run the script**:

    ```bash
    python3 find_llm.py
    ```

## How It Works

1.  The script uses `psutil` and system commands to gather hardware specs.
2.  It constructs a prompt containing these specs.
3.  It connects to the Gemini API (defaulting to `gemini-1.5-flash` or similar).
4.  It asks Gemini to analyze the specs and recommend models (like Llama 3, Mistral, Gemma, etc.) considering quantization and inference engines (Ollama, llama.cpp, etc.).
5.  The response is rendered in the terminal using the `rich` library.
