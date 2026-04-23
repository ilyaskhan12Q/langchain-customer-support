import os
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

@app.get("/webhook")
async def verify_webhook(request: Request):
    """
    Handles the verification challenge from Meta during webhook setup.
    """
    params = request.query_params
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        print("Webhook verified successfully.")
        return Response(content=challenge, media_type="text/plain")
    else:
        raise HTTPException(status_code=403, detail="Verification token mismatch")

@app.post("/webhook")
async def handle_webhook(request: Request):
    """
    Receives incoming WhatsApp messages and processes them through the AI agent.
    """
    body = await request.json()
    
    # Check if this is a message event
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
                    text_body = msg.get("text", {}).get("body")
                    
                    if text_body:
                        # Process message with LangChain agent
                        # We use the phone number as the thread_id to persist memory per user
                        config = {"configurable": {"thread_id": f"wa_{from_number}"}}
                        
                        print(f"Received message from {from_number}: {text_body}")
                        
                        response = agent_executor.invoke(
                            {"messages": [("user", text_body)]},
                            config=config,
                        )
                        
                        # Extract agent's last message
                        agent_response = response["messages"][-1].content
                        
                        # Send response back to WhatsApp
                        send_whatsapp_message(from_number, agent_response)
                        
        return {"status": "success"}
    except Exception as e:
        print(f"Error processing webhook: {e}")
        return {"status": "error", "message": str(e)}

def send_whatsapp_message(to_number: str, text: str):
    """
    Sends a message back to the user via the WhatsApp Cloud API.
    """
    url = f"https://graph.facebook.com/v17.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "text",
        "text": {"body": text},
    }
    
    response = requests.post(url, json=payload, headers=headers)
    if response.status_code != 200:
        print(f"Failed to send message: {response.text}")
    else:
        print(f"Message sent to {to_number}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
