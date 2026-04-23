import gradio as gr
import re
from agent import get_agent

# Initialize the LangGraph Agent global instance
agent_executor = get_agent()

def parse_suggestions(text):
    """
    Extracts suggestions from the agent's output.
    Expected format: [SUGGESTIONS: Q1 | Q2 | Q3]
    """
    pattern = r"\[SUGGESTIONS: (.*?)\]"
    match = re.search(pattern, text)
    if match:
        suggestions_str = match.group(1)
        suggestions = [s.strip() for s in suggestions_str.split("|")]
        # Remove the suggestions block from the display text
        clean_text = re.sub(pattern, "", text).strip()
        return clean_text, suggestions
    return text, []

def respond(message, history):
    config = {"configurable": {"thread_id": "gradio_session_1"}}
    
    # Send the user message to the agent executing loop
    result = agent_executor.invoke(
        {"messages": [("user", message)]},
        config=config,
    )
    
    final_message = result["messages"][-1].content
    clean_text, suggestions = parse_suggestions(final_message)
    
    # Update history
    history.append((message, clean_text))
    
    # Pad suggestions to always have 3 elements
    while len(suggestions) < 3:
        suggestions.append("")
        
    return "", history, gr.update(value=suggestions[0], visible=bool(suggestions[0])), \
                      gr.update(value=suggestions[1], visible=bool(suggestions[1])), \
                      gr.update(value=suggestions[2], visible=bool(suggestions[2]))

with gr.Blocks(theme="soft", title="Customer support - Santifer iRepair") as demo:
    gr.Markdown("# Customer support - Santifer iRepair")
    gr.Markdown("Virtual assistant for the Santifer iRepair shop. Can provide quotes, check stock, and schedule appointments.")
    
    chatbot = gr.Chatbot()
    msg = gr.Textbox(placeholder="Ask me anything...", label="Your Message")
    
    with gr.Row():
        btn1 = gr.Button("", visible=False)
        btn2 = gr.Button("", visible=False)
        btn3 = gr.Button("", visible=False)
    
    clear = gr.ClearButton([msg, chatbot, btn1, btn2, btn3])

    def btn_click(btn_val, history):
        return respond(btn_val, history)

    # Handlers
    msg.submit(respond, [msg, chatbot], [msg, chatbot, btn1, btn2, btn3])
    btn1.click(btn_click, [btn1, chatbot], [msg, chatbot, btn1, btn2, btn3])
    btn2.click(btn_click, [btn2, chatbot], [msg, chatbot, btn1, btn2, btn3])
    btn3.click(btn_click, [btn3, chatbot], [msg, chatbot, btn1, btn2, btn3])

if __name__ == "__main__":
    demo.launch(share=False, server_name="0.0.0.0", server_port=7860)
