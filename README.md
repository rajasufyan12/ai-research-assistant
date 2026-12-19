# ai-research-assistant
AI-powered research assistant using Gemini, Tavily and Streamlit
=======
# 🔎 AI Research Assistant

An AI-powered research assistant built with Python, Google Gemini, Tavily, and Streamlit.

The application allows users to enter a research question, search the web for relevant information, and generate structured research reports with citations. It also checks whether generated claims are supported by the collected sources and attempts to correct unreliable content.

## ✨ Features

- **AI-Powered Research:** Generates structured research reports using Google Gemini.
- **Web Search:** Retrieves relevant web information using Tavily.
- **Source Filtering:** Filters search results based on relevance scores.
- **Citation Validation:** Checks whether report citations reference valid source IDs.
- **Source Verification:** Evaluates claims as supported, unsupported, or contradicted using Gemini.
- **Automatic Correction:** Attempts to correct invalid citations and unsupported claims.
- **Web Interface:** Provides a user-friendly research interface built with Streamlit.
- **Source References:** Displays collected sources with clickable links to original websites.

## 🛠️ Technologies Used

- Python
- Google Gemini API (`google-genai`)
- Tavily Search API (`tavily-python`)
- Streamlit
- python-dotenv
- JSON
- Regular Expressions

## 📁 Project Structure

```text
ai-research-assistant/
│
├── main.py
├── app.py
├── agents.py
├── gemini.py
├── tools.py
├── test_validator.py
├── .env
├── .gitignore
└── README.md
```

### File Responsibilities

| File | Responsibility |
|---|---|
| `main.py` | Terminal-based application entry point |
| `app.py` | Streamlit web interface |
| `agents.py` | Research workflow, prompts, citation validation, and source verification |
| `gemini.py` | Gemini client setup and response generation |
| `tools.py` | Tavily web search integration |
| `test_validator.py` | Citation validator testing |

## ⚙️ How It Works

The application follows this workflow:

1. The user enters a research question.
2. Tavily searches the web for relevant information.
3. Search results are filtered using relevance scores.
4. Relevant sources are collected and assigned source IDs.
5. Gemini generates a structured research report using the collected sources.
6. The citation validator checks whether citations use valid source IDs.
7. Gemini evaluates whether factual claims are supported by the collected sources.
8. If invalid citations or unsupported claims are detected, the application attempts to correct the report.
9. The validated research report and source links are displayed to the user.

## 🚀 Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd ai-research-assistant
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install google-genai python-dotenv tavily-python streamlit
```

### 4. Configure API Keys

Create a `.env` file in the project root directory:

```env
GEMINI_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Get your API keys:

- Google Gemini: https://aistudio.google.com/apikey
- Tavily: https://tavily.com/

**Important:** Never upload your `.env` file or expose your API keys publicly.

### 5. Run the Application

To launch the web interface:

```bash
streamlit run app.py
```

To run the terminal version:

```bash
python main.py
```

## 💡 Example Research Questions

- What is Agentic AI?
- How do large language models work?
- What are the applications of AI agents?
- How is RAG different from fine-tuning?

## 📚 Learning Outcomes

Through this project, I practiced:

- Integrating external APIs with Python.
- Managing API keys using environment variables.
- Organizing Python applications into reusable modules.
- Working with JSON data and regular expressions.
- Handling API errors.
- Building an AI-powered research workflow.
- Validating AI-generated citations.
- Evaluating AI-generated claims against source material.
- Implementing automatic correction workflows.
- Building a web interface using Streamlit.

## 🔮 Future Improvements

- PDF report export.
- Improved source verification.
- Research history and saved reports.
- More advanced research and analysis capabilities.

## ⚠️ Disclaimer

AI-generated reports and source evaluations may contain errors. Citation validation checks source IDs, while source verification is performed by an AI model and does not guarantee factual accuracy. Always review important information against the original sources.

## 👨‍💻 Author

Built as part of my hands-on learning journey in **Agentic AI and AI Engineering**.
