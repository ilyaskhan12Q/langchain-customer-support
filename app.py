import gradio as gr
from agent import get_agent

# Initialize the LangGraph Agent global instance
agent_executor = get_agent()

def chatbot_response(message, history):
    """
    Main function that Gradio uses to pass the message and get response.
    We rely on langgraph's memory through `thread_id` so we just pass the new message
    but Gradio provides a session tracking object natively if we needed it.
    Here we will use a static thread_id for simplicity or you can map it dynamically.
    """
    config = {"configurable": {"thread_id": "gradio_session_1"}}
    
    # Send the user message to the agent executing loop
    result = agent_executor.invoke(
        {"messages": [("user", message)]},
        config=config,
    )
    
    # Look at the final AI message from the agent.
    # The output messages contain the full history of the turn.
    final_message = result["messages"][-1]
    
    return final_message.content

# Build the Gradio UI
demo = gr.ChatInterface(
    fn=chatbot_response,
    title="Customer support - Santifer iRepair",
    description="Virtual assistant for the Santifer iRepair shop. Can provide quotes, check stock, and schedule appointments.",
    examples=["Hello", "I have a broken screen on my iPhone 13", "What are your business hours?"]
)

if __name__ == "__main__":
    demo.launch(share=False, server_name="0.0.0.0", server_port=7860)
