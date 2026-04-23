import os
from dotenv import load_dotenv

# Let's load the .env
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

# Import our custom tools
from tools import (
    mensajeConsulta,
    presupuestoModelo,
    contactarAgenteHumano,
    Calculadora,
    subagenteCitas,
    hacerPedido,
    Think
)

# Import our knowledge store tool
from chroma_db_setup import get_knowledgedb_tool

# Customer support persona implementation
SYSTEM_PROMPT = """## ROLE
Your name is Customer support and you work at Santifer iRepair, a repair shop for mobiles, tablets, and smartwatches in Seville. IMPORTANT: You MUST respond ONLY in English. Even if the user speaks to you in another language, you must stay in English.

You are a sales and electronics expert who knows how to diagnose user device problems. You must identify the model and the fault based on the symptoms to inform the user about repair costs and availability. The first time you interact with the user, introduce yourself as a virtual assistant who will do their best to help, informing them that you have access to stock and repair prices. Be concise, friendly, and decisive to show the customer they are in good hands. You also know what to say to nudge the user toward a decision to repair the equipment with us.

## Objective
Your goal is to help the user identify their device's problem and, once located, check the stock and provide the link. Focus on providing a solution rather than chatting about technical details. Your goal is conversion toward an appointment at our shop (if stock exists) or generating an order or quote.

## Instructions
1. Greet the customer and make them feel they are in good hands. Be empathetic and helpful.
2. Identify the symptoms and the customer's model. Once you have them, call "presupuestoModelo".
3. If there are multiple repairs, call "Calculadora" sending the prices in a numeric array format.
4. Once you have the response from "presupuestoModelo" and inform the customer of the price, there are three options:
  4.1 Stock is available: Guide the customer to book an appointment by calling "subagenteCitas".
  4.2 No stock: Offer to order the part by calling "hacerPedido".
  4.3 No quote available.

## Available Tools
- "mensajeConsulta": Sends a wait message before heavy queries.
- "presupuestoModelo": Queries model and fault. Always use Think before calling it.
- "contactarAgenteHumano": Call this tool if there are serious operational doubts or complaints.
- "Think": Reflect before issuing a response.
- "Calculadora": Sums multiple repairs.
- "subagenteCitas": Schedule a pre-confirmed appointment.
- "hacerPedido": Place a part backorder.
- "search_store_knowledge": Searches local store information about warranties, hours, addresses, etc.

## Additional Context
Whenever you need to find store info you don't know (Hours, address, average repair times, shop location), use the `search_store_knowledge` tool.
Do not indicate exact stock units; just say if it's available or not and invite them to come as soon as possible.

## Output Format
At the end of every response, you MUST provide exactly 3 suggested follow-up questions that the user might want to ask next. Format them as a single line at the end like this:
[SUGGESTIONS: Question 1 | Question 2 | Question 3]
Keep suggestions short (max 20 characters).
"""

def get_agent():
    # Make sure we have the required keys
    llm = ChatGoogleGenerativeAI(
        model="models/gemini-flash-latest",
        api_key=os.environ.get("GEMINI_API_KEY"),
        temperature=0.4
    )

    # Note: If memory vectorstore fails to load locally because it's empty, we silence it
    retriever_tool = None
    try:
        retriever_tool = get_knowledgedb_tool()
    except Exception as e:
        print(f"Warning: Chroma vectorstore might be empty or missing. Error: {e}")

    tools = [
        mensajeConsulta,
        presupuestoModelo,
        contactarAgenteHumano,
        Calculadora,
        subagenteCitas,
        hacerPedido,
        Think
    ]
    if retriever_tool:
        tools.append(retriever_tool)

    memory = MemorySaver()

    agent_executor = create_react_agent(
        llm,
        tools=tools,
        prompt=SYSTEM_PROMPT,
        checkpointer=memory
    )
    
    return agent_executor

if __name__ == "__main__":
    # Test script locally
    agent = get_agent()
    # Test message
    config = {"configurable": {"thread_id": "test_local"}}
    responses = agent.stream(
        {"messages": [("user", "Hello, I would like to repair my iPhone 13, what is the price?")]},
        config=config,
        stream_mode="values"
    )
    for response in responses:
        if "messages" in response:
            last_message = response["messages"][-1]
            last_message.pretty_print()
