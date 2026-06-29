# 🤖 Multi-Agent AI Recruiter Platform
**Powered by Google Gemini AI**

## 🚀 Quick Start (3 steps)

### Step 1 – Install
```bash
cd ai-recruiter
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### Step 2 – Run
```bash
python run.py
```

### Step 3 – Open
Go to: **http://localhost:5000**
Login: `admin@recruiter.com` / `admin123`

---

## ✅ Your Gemini API Key is Pre-Configured
The key `AIzaSyBINeGnj1tS8hn3xoUQzcXWarASuPGBmuE` is already set in `.env`.
No extra setup needed.

---

## 🤖 7 AI Agents

| Agent | Role |
|-------|------|
| **Agent 1 – JD Understanding** | Extracts skills, requirements from job descriptions |
| **Agent 2 – Resume Analysis** | Parses PDF/DOCX, extracts all candidate data |
| **Agent 3 – Semantic Matching** | Vector embeddings for deep similarity |
| **Agent 4 – Behavioral Intel** | Detects leadership, teamwork, ownership signals |
| **Agent 5 – Ranking** | 40% Semantic + 25% Skills + 15% Exp + 10% Edu + 10% Behavioral |
| **Agent 6 – Interview Gen** | Generates tailored technical + behavioral questions |
| **Agent 7 – Chat Assistant** | Natural language candidate search |

---

## 📋 How to Use

1. **Create a Job** → Jobs → New Job → paste any job description → Gemini analyzes it
2. **Upload Resumes** → Candidates → Upload Resume → PDF or DOCX
3. **Run Ranking** → Jobs → click ▶ Rank button → AI scores all candidates
4. **View Results** → Rankings page with scores, explanation, status management
5. **Generate Interview Qs** → Click "Interview Qs" on any ranked candidate
6. **Chat Query** → AI Assistant → "Show top Python developers"

---

## 🗂️ Project Structure
```
ai-recruiter/
├── run.py                    ← Entry point
├── .env                      ← Gemini API key (pre-configured)
├── requirements.txt
├── app/
│   ├── agents/
│   │   ├── gemini_client.py  ← Centralized Gemini AI client
│   │   ├── jd_agent.py       ← Job Description Understanding
│   │   ├── resume_agent.py   ← Resume Parsing (PDF/DOCX)
│   │   ├── semantic_agent.py ← Embeddings
│   │   ├── behavioral_agent.py
│   │   ├── ranking_agent.py
│   │   ├── interview_agent.py
│   │   └── chat_agent.py
│   ├── api/                  ← Flask REST API blueprints
│   ├── models/               ← SQLAlchemy database models
│   └── templates/            ← HTML pages (Tailwind CSS)
```

## 🐳 Docker
```bash
docker-compose up --build
```
