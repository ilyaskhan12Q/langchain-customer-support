import os
import re
import requests
from fastapi import FastAPI, Request, Response, HTTPException
from agent import get_agent
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# Configuration from environment
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN")
PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")

# Initialize the agent
agent_executor = get_agent()

@app.get("/")
async def health_check():
    return {"status": "online", "message": "WhatsApp Webhook Server is running. Use /webhook for Meta configuration."}

def parse_suggestions(text):
    """
    Extracts suggestions from the agent's output.
    Format: [SUGGESTIONS: Q1 | Q2 | Q3]
    """
    pattern = r"\[SUGGESTIONS: (.*?)\]"
    match = re.search(pattern, text)
    if match:
        suggestions_str = match.group(1)
        suggestions = [s.strip()[:20] for s in suggestions_str.split("|")] # Max 20 chars for WA buttons
        clean_text = re.sub(pattern, "", text).strip()
        return clean_text, suggestions
    return text, []

@app.get("/webhook")
async def verify_webhook(request: Request):
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        return Response(content=challenge, media_type="text/plain")
    else:
        raise HTTPException(status_code=403, detail="Verification token mismatch")

@app.post("/webhook")
async def handle_webhook(request: Request):
    body = await request.json()
    try:
        entries = body.get("entry", [])
        for entry in entries:
            changes = entry.get("changes", [])
            for change in changes:
                value = change.get("value", {})
                messages = value.get("messages", [])
                if messages:
                    msg = messages[0]
                    from_number = msg.get("from")
                    
                    # Handle text messages
                    text_body = msg.get("text", {}).get("body")
                    
                    # Handle button responses (Interactive messages)
                    if msg.get("type") == "interactive":
                        text_body = msg.get("interactive", {}).get("button_reply", {}).get("title")
                    
                    if text_body:
                        config = {"configurable": {"thread_id": f"wa_{from_number}"}}
                        response = agent_executor.invoke(
                            {"messages": [("user", text_body)]},
                            config=config,
                        )
                        
                        agent_response = response["messages"][-1].content
                        clean_text, suggestions = parse_suggestions(agent_response)
                        
                        if suggestions:
                            send_whatsapp_buttons(from_number, clean_text, suggestions)
                        else:
                            send_whatsapp_message(from_number, clean_text)
                        
        return {"status": "success"}
    except Exception as e:
        print(f"Error processing webhook: {e}")
        return {"status": "error", "message": str(e)}

def send_whatsapp_message(to_number: str, text: str):
    url = f"https://graph.facebook.com/v17.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    
    # Ensure no '+' in phone number
    to_number = to_number.replace("+", "")
    
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "text",
        "text": {"body": text},
    }
    response = requests.post(url, json=payload, headers=headers)
    if response.status_code != 200:
        print(f"FAILED to send text: {response.status_code} - {response.text}")
    else:
        print(f"SUCCESS sending text to {to_number}")

def send_whatsapp_buttons(to_number: str, text: str, suggestions: list):
    """
    Sends an Interactive Button message via WhatsApp Cloud API.
    """
    url = f"https://graph.facebook.com/v17.0/{PHONE_NUMBER_ID}/messages"
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}", "Content-Type": "application/json"}
    
    # Ensure no '+' in phone number
    to_number = to_number.replace("+", "")
    
    buttons = []
    for i, s in enumerate(suggestions[:3]): # Max 3 buttons
        buttons.append({
            "type": "reply",
            "reply": {
                "id": f"suggestion_{i}",
                "title": s
            }
        })
    
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": text},
            "action": {"buttons": buttons}
        }
    }
    
    response = requests.post(url, json=payload, headers=headers)
    if response.status_code != 200:
        print(f"FAILED to send buttons: {response.status_code} - {response.text}")
    else:
        print(f"SUCCESS sending buttons to {to_number}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
