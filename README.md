# 🔬 AI Research Agent

An autonomous **ReAct (Reasoning + Acting) research agent** built with **LangGraph** and **Groq Llama 3.3 70B**. Ask any research question and the agent independently reasons about what information it needs, calls web search and Wikipedia tools, synthesizes findings, and saves a structured research report — all in one shot.

---

## ✨ Features

- **ReAct Agentic Loop** — The agent reasons step-by-step, decides which tools to call, observes results, and continues until it has a complete answer.
- **Autonomous Tool Selection** — Independently decides whether to search the web, query Wikipedia, or both based on the question.
- **Structured Output** — Every response is validated by a **Pydantic schema** containing topic, summary, sources, and tools used.
- **Auto-Save to File** — Research results are automatically appended to `research_output.txt` with timestamps via the `save_tool`.
- **Conversation Memory** — `MemorySaver` with `thread_id` enables multi-turn session context — the agent remembers what was discussed.
- **Three Built-in Tools** — Web search (DuckDuckGo), Wikipedia lookup, and file persistence.
- **No Web Scraping Costs** — DuckDuckGo search runs without an API key.

---

## 🏗️ Architecture

```
User Input (via terminal)
          │
          ▼
┌─────────────────────────────────────────────────────────┐
│          LangGraph ReAct Agent (create_react_agent)     │
│                                                         │
│  System Prompt: "You are a research assistant..."       │
│  Model: ChatGroq (llama-3.3-70b-versatile)              │
│  Memory: MemorySaver (thread_id: session_1)             │
│                                                         │
│  ┌─────────────────────────────────────────────────┐   │
│  │               ReAct Loop                       │   │
│  │                                                 │   │
│  │  1. REASON  → What do I need to answer this?   │   │
│  │  2. ACT     → Call the right tool              │   │
│  │  3. OBSERVE → Read tool result                 │   │
│  │  4. REPEAT  → Until answer is complete         │   │
│  └──────────────────┬──────────────────────────────┘   │
│                     │ Tool Calls                        │
│          ┌──────────┼──────────┐                        │
│          ▼          ▼          ▼                        │
│    search_tool  wiki_tool  save_tool                    │
│    (DuckDuckGo) (Wikipedia) (File I/O)                  │
└─────────────────────────────────────────────────────────┘
          │
          ▼
PydanticOutputParser validates response into ResearchResponse
          │
          ▼
┌─────────────────────────────────┐
│  ResearchResponse               │
│  ├── topic: str                 │
│  ├── summary: str               │
│  ├── sources: list[str]         │
│  └── tools_used: list[str]      │
└─────────────────────────────────┘
          │
          ▼
research_output.txt (auto-saved with timestamp)
```

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Language** | Python 3.11+ | Core application language |
| **LLM** | Groq — `llama-3.3-70b-versatile` | Reasoning engine for the ReAct agent |
| **LLM Client** | `langchain-groq` | LangChain wrapper for Groq API |
| **Agent Framework** | LangGraph `create_react_agent` | ReAct agentic loop with tool calling |
| **Memory** | LangGraph `MemorySaver` | In-memory session history via thread_id |
| **Web Search Tool** | `DuckDuckGoSearchRun` | Real-time web search — no API key needed |
| **Wikipedia Tool** | `WikipediaQueryRun` + `WikipediaAPIWrapper` | Encyclopedic knowledge lookup |
| **Save Tool** | Custom `@tool` — file append with timestamp | Persist research results locally |
| **Output Validation** | Pydantic `BaseModel` + `PydanticOutputParser` | Enforce structured JSON schema on LLM output |
| **Prompt Engineering** | `ChatPromptTemplate` + format instructions | Inject Pydantic schema into system prompt |
| **Config** | python-dotenv | Load `GROQ_API_KEY` from `.env` |

---

## 📁 Project Structure

```
ai-research-agent/
├── main.py                # ReAct agent setup — LLM, memory, Pydantic schema, agent loop
├── tools.py               # Three @tool functions: search_tool, wiki_tool, save_tool
├── research_output.txt    # Auto-generated: appended research results with timestamps
├── requirements.txt       # Python dependencies
├── .gitignore
├── LICENSE                # Apache-2.0
└── README.md
```

---

## 🤖 Structured Output Schema

Every response from the agent is validated against this Pydantic model:

```python
class ResearchResponse(BaseModel):
    topic: str           # The research topic addressed
    summary: str         # Synthesized findings and key insights
    sources: list[str]   # URLs or source names used
    tools_used: list[str]# Which tools the agent invoked
```

The `PydanticOutputParser` injects the schema format instructions directly into the system prompt, ensuring the LLM always returns a parseable structured response.

---

## 🔧 Agent Tools

### `search_tool` — Web Search
```python
@tool
def search_tool(query: str) -> str:
    """Search the web for information."""
    return DuckDuckGoSearchRun().run(query)
```
Searches the live web via DuckDuckGo. No API key required.

---

### `wiki_tool` — Wikipedia Lookup
```python
@tool
def wiki_tool(query: str) -> str:
    """Search Wikipedia for information about a topic."""
    return WikipediaAPIWrapper(top_k_results=1, doc_content_chars_max=100).run(query)
```
Returns the top Wikipedia result (max 100 chars preview) for focused, encyclopedic context.

---

### `save_tool` — File Persistence
```python
@tool
def save_tool(data: str) -> str:
    """Saves structured research data to a text file."""
    return save_to_txt(data)
```
Appends research output to `research_output.txt` with a timestamp. Automatically called by the agent when it has a complete answer.

**Output format:**
```
--- Research Output ---
Timestamp: 2025-05-04 14:32:01

{structured research summary}
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.11+
- A [Groq API key](https://console.groq.com/) (free tier available)

### 1. Clone the Repository

```bash
git clone https://github.com/janvipatel23/ai-research-agent.git
cd ai-research-agent
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

### 4. Run the Agent

```bash
python main.py
```

You'll be prompted:
```
What can I help you with research
```

Type your research question and press Enter.

---

## 💬 Example Session

**Input:**
```
What can I help you with research
> What are the latest breakthroughs in quantum computing in 2025?
```

**Agent ReAct Process (internal):**
```
REASON: I need current information about quantum computing breakthroughs in 2025.
ACT: search_tool("quantum computing breakthroughs 2025")
OBSERVE: [DuckDuckGo results about recent quantum milestones...]

REASON: I should also get foundational context from Wikipedia.
ACT: wiki_tool("quantum computing")
OBSERVE: [Wikipedia summary of quantum computing...]

REASON: I have enough information. Let me synthesize and save.
ACT: save_tool({structured response})
OBSERVE: Data successfully saved to research_output.txt

REASON: Task complete. Format final response.
```

**Structured Output:**
```python
ResearchResponse(
    topic="Quantum Computing Breakthroughs 2025",
    summary="In 2025, several major milestones were reached...",
    sources=["https://...", "Wikipedia: Quantum computing"],
    tools_used=["search_tool", "wiki_tool", "save_tool"]
)
```

---

## ⚙️ Configuration Reference

| Parameter | Value | Description |
|---|---|---|
| LLM model | `llama-3.3-70b-versatile` | Groq model powering the agent |
| Agent type | `create_react_agent` | LangGraph prebuilt ReAct agent |
| Memory | `MemorySaver` | In-process session memory |
| Thread ID | `session_1` | Conversation thread identifier |
| Wikipedia results | `top_k_results=1` | Max Wikipedia articles returned |
| Wikipedia preview | `doc_content_chars_max=100` | Max chars per Wikipedia result |
| Output file | `research_output.txt` | Append-mode save target |

---

## 🔄 How ReAct Works

The **ReAct (Reasoning + Acting)** pattern is what makes this an *agent* rather than a simple LLM call:

```
Standard LLM call:         ReAct Agent:
─────────────────          ──────────────────────────
Question                   Question
    ↓                           ↓
  LLM                       REASON: what do I need?
    ↓                           ↓
 Answer                       ACT: call tool
(one shot,                      ↓
 no tools)                  OBSERVE: read result
                                ↓
                            REASON: is this enough?
                                ↓ (loop if not)
                            Final synthesized answer
```

The agent autonomously decides how many tool calls to make and in what order — you never have to specify which tools to use.

---

## 📦 Dependencies

```
langchain
wikipedia
langchain-community
langchain-openai
langchain-anthropic
python-dotenv
pydantic
duckduckgo-search
```

Install:
```bash
pip install -r requirements.txt
```

> **Note:** `langchain-openai` and `langchain-anthropic` are included for flexibility to swap LLM providers. The current implementation uses Groq via `langchain-groq` (install separately if not already included).

---

## 🤝 Contributing

Contributions, bug reports, and feature requests are welcome! Feel free to open a pull request or issue on [GitHub](https://github.com/janvipatel23/ai-research-agent).

---

## 📄 License

This project is licensed under the **Apache-2.0 License**. See the [LICENSE](./LICENSE) file for details.