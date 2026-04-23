# Customer Support AI Agent

This document provides a comprehensive technical guide to the architecture, implementation, and deployment of the Customer Support AI Agent, an autonomous system built to manage retail interactions for electronic repair services.

## Table of Contents

- [Introduction](#introduction)
- [Functional Goal](#functional-goal)
- [Core Logic and Control Flow](#core-logic-and-control-flow)
- [Integration and Tools](#integration-and-tools)
- [Knowledge Base (RAG)](#knowledge-base-rag)
- [Technical Stack](#technical-stack)
- [Installation Guide](#installation-guide)
- [Configuration](#configuration)
- [Execution and Deployment](#execution-and-deployment)
- [WhatsApp Integration](#whatsapp-integration)
- [Future Roadmap](#future-roadmap)

## Introduction

The Customer Support AI Agent is a sophisticated, standalone automation system designed to handle the lifecycle of customer inquiries for Santifer iRepair. By leveraging state-of-the-art language models and graph-based orchestration, the agent provides a human-like assistance experience that transitions smoothly between problem diagnosis and transactional conversion.

## Functional Goal

The primary objective of the system is to assist users in identifying device failures across mobiles, tablets, and smartwatches. Beyond simple interaction, the agent is programmed to drive business conversion by:
- Identifying specific device models and symptoms.
- Providing accurate, real-time repair estimations.
- Facilitating appointment scheduling or component backordering based on stock availability.
- Maintaining a professional, empathetic, and decisive tone.

## Core Logic and Control Flow

The system logic is managed via a directed graph architecture (LangGraph). This allows for a reactive control flow where the agent can:
- Reason about the user's intent.
- Call specialized tools to gather necessary data.
- Loop back for clarification if parameters (like model name) are missing.
- Persist state across turns to ensure continuity in complex diagnostic threads.

## Integration and Tools

The agent is equipped with a suite of deterministic tools that bridge the gap between LLM reasoning and business logic:
- **Price Engine**: A simulated version of the Airtable backend that returns pricing and metadata.
- **Calculator**: A utility to handle bundled repair discounts.
- **Communication Bridge**: A slack-based notification tool for escalating unresolved issues to human staff.
- **Order Management**: Logic to handle part reservations and registration.

## Knowledge Base (RAG)

To provide accurate operational data, the system utilizes Retrieval-Augmented Generation. Local store policies, warranty details, and shop locations are indexed in a ChromaDB vector store.
- **Ingestion**: Documents are chunked and converted to embeddings using Google's embedding models.
- **Retrieval**: The agent uses a top-k similarity search to ground its responses in factual store data, preventing hallucinations regarding operational hours or guarantees.

## Technical Stack

- **Large Language Model**: Google Gemini Flash (Latest), optimized for low-latency tool calling.
- **Agent Framework**: LangChain / LangGraph.
- **Vector Database**: ChromaDB (local persistence).
- **Interface Layer**: Gradio Framework for the web UI.
- **Environment Management**: Python 3.10+ with standard virtual environment isolation.

## Installation Guide

To set up the development environment:
1. Clone the repository to your local machine.
2. Initialize the virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

System behavior is controlled via environment variables. Create a `.env` file in the root directory:
```env
GEMINI_API_KEY=your_key_here
```
Note: Ensure `.env` is never committed to version control; a template is provided in `.env.example`.

## Execution and Deployment

### Data Ingestion
Before running the agent, initialize the local vector database:
```bash
python3 chroma_db_setup.py
```

### Starting the Service
Run the main application entry point:
```bash
python3 app.py
```
Connectivity will be established on port 7860. The system is designed to be easily containerized for cloud deployment.

## WhatsApp Integration

The project includes a standalone WhatsApp webhook server built with FastAPI. It handles incoming messages via the Meta WhatsApp Cloud API and routes them through the AI agent.

### Configuration

To get your credentials, follow these steps in the [Meta for Developers Portal](https://developers.facebook.com/):

1.  **Create an App**: Choose the **Other** type, then select **Business**.
2.  **Add WhatsApp**: Find the WhatsApp product and click **Set up**.
3.  **Get IDs (API Setup tab)**:
    -   **Phone Number ID**: Found under the "Step 1: Select phone numbers" section.
    -   **Temporary Access Token**: Found at the top of the same page (valid for 24 hours). For production, use a **System User Access Token**.
4.  **Set Webhook (Configuration tab)**:
    -   **Callback URL**: Your public server URL + `/webhook` (e.g., `https://your-tunnel.ngrok-free.app/webhook`).
    -   **Verify Token**: A string **you create** (e.g., `my_secure_token`). You must add this same string to your `.env` file as `VERIFY_TOKEN`.
    -   **Webhooks Fields**: Click **Manage** and subscribe to **messages**.

### Environment Variables

Configure these in your `.env` file:
- `WHATSAPP_TOKEN`: Your access token (Temporary or System User).
- `WHATSAPP_PHONE_NUMBER_ID`: The specific ID for your sending number.
- `VERIFY_TOKEN`: The matching string you entered in the Meta dashboard.

### Running the WhatsApp Server

Launch the server using Uvicorn:
```bash
python3 whatsapp_server.py
```
The server will be available on port 8000. For local development, use a tunnel like Ngrok to expose the environment.

## Future Roadmap

Planned enhancements for subsequent versions include:
- Integration with live Airtable and Slack APIs.
- Multi-modal support for analyzing photos of device damage.
- Expansion of the knowledge base to include technical repair manuals.
- Voice-to-text integration for phone-based support.
