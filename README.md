# Customer Support AI Agent

A robust, enterprise-ready customer support agent built with LangChain, LangGraph, and Google Gemini. This project migrates a complex n8n workflow into a maintainable Python codebase with a local vector database for knowledge retrieval and a lightweight Gradio interface.

## Overview

The Customer Support AI Agent is designed to handle technical queries, diagnose device issues (mobiles, tablets, smartwatches), provide repair quotes, and manage appointments. It leverages advanced Retrieval-Augmented Generation (RAG) to provide accurate information based on internal store policies and stock availability.

## Technical Stack

- **Core Framework**: LangChain and LangGraph for agentic orchestration.
- **Large Language Model**: Google Gemini (Flash/Pro) for high-performance reasoning.
- **Vector Database**: ChromaDB for persistence and efficient document retrieval.
- **Interface**: Gradio ChatInterface for a clean, browser-based user experience.
- **Memory**: Persistent thread-based memory using LangGraph MemorySaver.

## Project Architecture

The system is modularized into four primary components:

- **Agent Core (`agent.py`)**: Orchestrates the ReAct logic, binds tools, and manages the system persona.
- **UI Layer (`app.py`)**: Provides the web-based chat interface.
- **Tool Suite (`tools.py`)**: Contains deterministic logic for calculations, API mocks for appointments, and backorders.
- **Knowledge Base (`chroma_db_setup.py`)**: Manages document embeddings and the RAG retrieval tool.

## Installation

### Prerequisites

- Python 3.10+
- Google Gemini API Key

### Setup

1. Clone the repository and navigate to the directory.
2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Configure environment variables:
   Create a `.env` file based on `.env.example`:
   ```bash
   cp .env.example .env
   ```
   Provide your `GEMINI_API_KEY` in the newly created file.

## Usage

### Initializing the Knowledge Base

To populate the local vector store with initial store data:
```bash
python3 chroma_db_setup.py
```

### Running the Application

Launch the Gradio web interface:
```bash
python3 app.py
```
By default, the interface will be accessible at `http://localhost:7860`.

## Available Tools

The agent is equipped with several specialized tools:

- **Quotes Engine**: Diagnoses device faults and returns repair costs.
- **Appointment Sub-agent**: Manages the logic for scheduling confirmed slots.
- **Knowledge Retrieval**: Queries the local ChromaDB for store hours, locations, and warranties.
- **Backorder Management**: Processes orders for out-of-stock components.
- **Calculator**: Accurately sums multiple repair costs with applicable volume discounts.

## License

This project is intended for internal use at Santifer iRepair.
