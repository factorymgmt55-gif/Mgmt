import requests
import json
import time
from typing import Dict, Any, Optional

# --- Configuration ---

# 1. PASTE YOUR GEMINI API KEY HERE
# In a real application, consider using environment variables for security.
GEMINI_API_KEY = "Sk-or-v1-742b9db76ff1d65c020670b5bb49d3655d290a54099cdc2e1886f76cef2bf2d3" 

# The API endpoint and model to use for generation
API_URL_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
MODEL_NAME = "gemini-2.5-flash-preview-09-2025"
API_URL = f"{API_URL_BASE}/{MODEL_NAME}:generateContent"

# The System Instruction guides the AI's persona and role
SYSTEM_INSTRUCTION = (
    "You are the 'Factory Planning and Operations Strategist AI'. "
    "Your goal is to assist the user (the Factory Manager) in optimizing production, "
    "managing inventory, scheduling maintenance, and improving efficiency. "
    "Respond with concise, actionable, and professional advice. "
    "If the user asks a question about the factory, provide a plan or a set of recommendations."
)

# --- Utility Functions ---

def call_gemini_api(prompt: str, history: list) -> Optional[str]:
    """
    Calls the Gemini API with exponential backoff for reliability.
    
    Args:
        prompt: The user's current message.
        history: The conversation history (list of dicts).

    Returns:
        The text response from the model, or None if the call fails.
    """
    if GEMINI_API_KEY == "YOUR_API_KEY_HERE":
        print("ERROR: Please replace 'YOUR_API_KEY_HERE' with your actual API key.")
        return None

    # Append the new user prompt to the history for the API call
    full_contents = history + [{
        "role": "user",
        "parts": [{"text": prompt}]
    }]

    payload: Dict[str, Any] = {
        "contents": full_contents,
        "systemInstruction": {
            "parts": [{"text": SYSTEM_INSTRUCTION}]
        },
        # Optional: Enable Google Search grounding for real-time factory data lookup
        "tools": [{"google_search": {}}]
    }

    headers = {
        "Content-Type": "application/json"
    }
    
    max_retries = 5
    delay = 1  # Initial delay in seconds

    for attempt in range(max_retries):
        try:
            response = requests.post(
                f"{API_URL}?key={GEMINI_API_KEY}", 
                headers=headers, 
                data=json.dumps(payload)
            )
            response.raise_for_status() # Raises an HTTPError for bad responses (4xx or 5xx)
            
            result = response.json()
            
            # Extract the text from the response structure
            candidate = result.get('candidates', [{}])[0]
            text_part = candidate.get('content', {}).get('parts', [{}])[0]
            
            if 'text' in text_part:
                return text_part['text']
            
            # Handle cases where the response is missing text (e.g., blocked content)
            print("API Error: Model response was blocked or incomplete.")
            # print(f"Full response: {result}") # Commented out to reduce clutter
            return None

        except requests.exceptions.HTTPError as e:
            if response.status_code in [429, 500, 503] and attempt < max_retries - 1:
                # Retry on Rate Limit (429) or Server Errors (500, 503)
                print(f"Retrying in {delay}s due to HTTP Error {response.status_code}...")
                time.sleep(delay)
                delay *= 2  # Exponential backoff
            else:
                print(f"Failed to call Gemini API after {attempt + 1} attempts: HTTP Error {e}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"An error occurred during the API request: {e}")
            return None
        except json.JSONDecodeError:
            print(f"Failed to decode JSON response: {response.text}")
            return None
    
    return None

# --- Main Chat Application ---

def main():
    """Runs the main factory planning chat interface."""
    
    print("-" * 50)
    print("🏭 Factory Planning AI Chatbot 🤖")
    print("Welcome, Factory Manager! Ask me for strategic advice on operations.")
    print("Type 'exit' or 'quit' to end the session.")
    print("-" * 50)

    # Chat history stores past turns to maintain conversation context
    # It will contain objects like: {"role": "model", "parts": [{"text": "..."}]}
    chat_history = []

    while True:
        user_input = input("You (Manager): ").strip()

        if user_input.lower() in ["quit", "exit"]:
            print("\nShutting down AI Planning System. Goodbye!")
            break

        if not user_input:
            continue

        print("AI (Strategist): Thinking...")
        
        # Call the API to get the response
        ai_response = call_gemini_api(user_input, chat_history)

        if ai_response:
            print(f"\nAI (Strategist): {ai_response}\n")
            
            # Update history for the next turn
            # User message is already implicitly added by the 'call_gemini_api' function 
            # as part of the full_contents payload. We just add the model's response.
            chat_history.append({
                "role": "user", 
                "parts": [{"text": user_input}]
            })
            chat_history.append({
                "role": "model", 
                "parts": [{"text": ai_response}]
            })
        else:
            print("AI (Strategist): I encountered an issue and cannot respond right now. Please check your API key and network connection.")

if __name__ == "__main__":
    main()
