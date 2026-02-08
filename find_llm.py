import platform
import psutil
import subprocess
import os
import google.generativeai as genai
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel

def get_system_info():
    """Gather system information."""
    info = {}
    
    # OS Information
    info['os'] = platform.system()
    info['os_release'] = platform.release()
    info['os_version'] = platform.version()
    info['architecture'] = platform.machine()
    info['processor'] = platform.processor()
    
    # Memory Information
    vm = psutil.virtual_memory()
    info['ram_total_gb'] = round(vm.total / (1024 ** 3), 2)
    info['ram_available_gb'] = round(vm.available / (1024 ** 3), 2)
    
    # CPU Information
    info['cpu_cores_physical'] = psutil.cpu_count(logical=False)
    info['cpu_cores_logical'] = psutil.cpu_count(logical=True)
    
    # GPU Information (macOS specific)
    if info['os'] == 'Darwin':
        try:
            # Use system_profiler to get GPU details
            cmd = ["system_profiler", "SPDisplaysDataType"]
            result = subprocess.run(cmd, capture_output=True, text=True)
            info['gpu_info'] = result.stdout.strip()
            
            # Check for Apple Silicon specifically
            cmd_cpu = ["sysctl", "-n", "machdep.cpu.brand_string"]
            result_cpu = subprocess.run(cmd_cpu, capture_output=True, text=True)
            info['cpu_brand'] = result_cpu.stdout.strip()
            
        except Exception as e:
            info['gpu_info'] = f"Error retrieving GPU info: {e}"
    else:
        # Placeholder for other OSes if needed
        info['gpu_info'] = "GPU detection not implemented for non-macOS yet."

    return info

def ask_gemini(system_info):
    """Send system info to Gemini and get recommendations."""
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GOOGLE_API_KEY environment variable not set.")
        print("Please set it with: export GOOGLE_API_KEY='your_api_key'")
        return

    try:
        genai.configure(api_key=api_key)
        
        prompt = f"""
        I want to run a Large Language Model (LLM) locally on my machine using Ollama or similar tools.
        Here are my system specifications:
        
        Operating System: {system_info['os']} {system_info['os_release']}
        Architecture: {system_info['architecture']}
        Processor: {system_info.get('cpu_brand', system_info['processor'])}
        RAM: {system_info['ram_total_gb']} GB (Available: {system_info['ram_available_gb']} GB)
        CPU Cores: {system_info['cpu_cores_physical']} physical, {system_info['cpu_cores_logical']} logical
        GPU/Display Info:
        {system_info.get('gpu_info', 'N/A')}
        
        Based on this hardware, please recommend the best LLM models I can run locally.
        
        Please provide the output in a clean Markdown format with a table for model recommendations.
        Structure:
        
        # Hardware Analysis
        (Brief analysis of the hardware capability)

        # Recommended Models Table
        | Model Name | Parameters | Quantization | Est. Size (GB) | Est. Tokens/Sec |
        |---|---|---|---|---|
        | ... | ... | ... | ... | ... |

        # Detailed Recommendations
        (Bullet points explaining why these models were chosen)

        # Usage Commands
        (Example command to run the best model)
        """

        console = Console()
        print("Searching for available models...")
        available_models = []
        try:
            for m in genai.list_models():
                if 'generateContent' in m.supported_generation_methods:
                    available_models.append(m.name)
        except Exception as e:
            print(f"Error listing models: {e}")
            return
        
        if not available_models:
            print("No models found that support generateContent.")
            return

        # Priority list for models
        priority_models = ['models/gemini-1.5-flash', 'models/gemini-pro', 'models/gemini-1.5-pro']
        selected_model_name = None

        # Check for priority models first
        for priority in priority_models:
            if priority in available_models:
                selected_model_name = priority
                break
        
        # Fallback to the first available if no priority model is found
        if not selected_model_name:
            selected_model_name = available_models[0]

        print(f"Selected model: {selected_model_name}")
        
        try:
            model = genai.GenerativeModel(selected_model_name)
            response = model.generate_content(prompt)
             
            print("\n" + "="*40)
            console.print(Panel("GEMINI RECOMMENDATION", style="bold green"))
            console.print(Markdown(response.text))
            print("="*40 + "\n")
        except Exception as e:
            print(f"Error generating content with {selected_model_name}: {e}")
        
    except Exception as e:
        print(f"An error occurred while communicating with Gemini: {e}")

if __name__ == "__main__":
    print("Gathering system information...")
    sys_info = get_system_info()
    
    print(f"Detected: {sys_info['os']} with {sys_info['ram_total_gb']}GB RAM")
    if sys_info.get('cpu_brand'):
        print(f"CPU: {sys_info['cpu_brand']}")
        
    print("\nConsulting Gemini for local LLM recommendations...")
    ask_gemini(sys_info)
