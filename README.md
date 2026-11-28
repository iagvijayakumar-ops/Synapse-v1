<div align="center">

# 🧠⚡ SYNAPSE v1
### **AI-Powered Adaptive Learning & Dynamic Skill-Tree Engine**

[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Groq](https://img.shields.io/badge/Groq-Llama_3.3_70B-F55036?style=for-the-badge&logo=lightning&logoColor=white)](https://groq.com)
[![Render](https://img.shields.io/badge/Render-Deployed-46E3B7?style=for-the-badge&logo=render&logoColor=black)](https://render.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](https://opensource.org/licenses/MIT)

<p align="center">
  <b>Transform complex topics and dense PDF syllabi into living, adaptive knowledge graphs.</b><br/>
  Featuring instant micro-lessons, active recall quizzes, intelligent reasoning diagnostics, and automatic foundation bridge nodes.
</p>

---

[🚀 Features](#-key-features) • [🏛️ Architecture](#%EF%B8%8F-architecture) • [⚡ Quickstart](#-quickstart) • [📡 API Reference](#-api-endpoints) • [☁️ Deployment](#%EF%B8%8F-render-deployment) • [🤝 Frontend Setup](#-frontend-integration)

---

</div>

## ✨ Key Features

```
                      ┌──────────────────────┐
                      │  Topic or PDF Syllabus│
                      └──────────┬───────────┘
                                 │
                                 ▼
                     ┌────────────────────────┐
                     │ Groq Llama-3.3-70B DAG │
                     └──────────┬─────────────┘
                                 │
       ┌─────────────────────────┴────────────────────────┐
       ▼                                                   ▼
┌──────────────┐                                   ┌──────────────┐
│ Micro-Lesson │                                   │ Adaptive MCQ │
│  (150 words) │                                   │ & Reasoning  │
└──────────────┘                                   └──────┬───────┘
                                                          │
                                ┌─────────────────────────┴───────────────┐
                                ▼                                         ▼
                        [ ✅ Passed ]                             [ ❌ 3x Failed ]
                   Unlocks Dependent Nodes                   Spawns Adaptive Bridge Node
```

- 🌳 **Autonomous DAG Generation**: Builds a fully structured Directed Acyclic Graph (8–15 concepts) from any subject prompt or PDF syllabus.
- ⚡ **Ultra-Fast LLM Inference**: Powered by Groq's high-speed LPU running `llama-3.3-70b-versatile`.
- 📖 **150-Word Micro-Lessons**: Bite-sized, contextual lessons with real-world analogies designed for deep retention.
- 🎯 **Reasoning-Aware Evaluations**: Evaluates both option correctness and the user's semantic explanation ($1-5$ reasoning score).
- 🌉 **Self-Healing Bridge Nodes**: Stalled after 3 failures? Synapse automatically creates a foundational bridge concept and inserts it as a prerequisite.
- 📄 **Zero-Leak In-Memory PDF Processing**: Extracts syllabi directly from memory buffers using `pdfplumber` without disk clutter.
- 🛡️ **Production-Hardened for Render**: Features `/health` probes, configurable CORS, and clean Pydantic V2 validation.

---

## 🏛️ System Architecture

```text
Synapse-v1/
├── 📁 models/               # Pydantic schemas & data contracts
│   ├── skill_tree.py       # DAG Nodes, Edges, States (LOCKED, ACTIVE, MASTERED)
│   ├── lesson.py           # Micro-lesson & MCQ Quiz definitions
│   └── evaluation.py       # Evaluation request & reasoning response contracts
├── 📁 routers/              # Clean REST API endpoints
│   ├── tree_router.py      # /tree (Generate, PDF upload, Retrieve, Delete)
│   ├── node_router.py      # /node (Lessons, Evaluations, Bridge Nodes)
│   └── session_router.py   # /session (Progress, Mastery metrics)
├── 📁 services/             # Core business & AI logic
│   ├── ai_service.py       # Groq client, prompts, JSON parsing & guardrails
│   ├── graph_service.py    # DAG traversal, topological unlocks & bridge node injection
│   ├── pdf_service.py      # In-memory PDF text extraction
│   └── session_service.py  # Thread-safe in-memory session manager
├── config.py               # Production environment & CORS configuration
├── main.py                 # FastAPI application, lifespan & health checks
├── render.yaml             # Render Blueprint infrastructure-as-code
└── requirements.txt        # Pinned production dependencies
```

---

## ⚡ Quickstart

### 1. Clone the repository
```bash
git clone https://github.com/iagvijayakumar-ops/Synapse-v1.git
cd Synapse-v1
```

### 2. Create and activate a virtual environment
```bash
# Linux / macOS
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
.\venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure your environment variables
Copy the `.env.example` file:
```bash
cp .env.example .env
```
Edit `.env` and provide your Groq API key:
```env
GROQ_API_KEY=gsk_your_groq_api_key_here
PORT=8000
ENVIRONMENT=development
ALLOWED_ORIGINS=*
```

### 5. Launch the server
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
- 🌐 **API Base:** `http://localhost:8000`
- 📑 **Swagger Interactive Docs:** `http://localhost:8000/docs`
- 🩺 **Health Check:** `http://localhost:8000/health`

---

## 📡 API Endpoints

### 🩺 System & Health
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Production JSON probe returning server & Groq status |
| `GET` | `/` | Root service metadata |

### 🌳 Tree Operations (`/tree`)
| Method | Endpoint | Request Payload / Params | Response |
| :--- | :--- | :--- | :--- |
| `POST` | `/tree/generate` | `{"topic": "Quantum Computing"}` | Complete `SkillTree` with `session_id` |
| `POST` | `/tree/generate-from-pdf` | `multipart/form-data` with `file` (.pdf) | `SkillTree` generated from syllabus text |
| `GET` | `/tree/{session_id}` | Path parameter: `session_id` | Latest graph state with all nodes & edges |
| `DELETE` | `/tree/{session_id}` | Path parameter: `session_id` | Deletes the active learning session |

### 🎯 Node & Learning Operations (`/node`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/node/{session_id}/{node_id}/lesson` | Fetches 150-word lesson and 4-option quiz for an `ACTIVE` node |
| `POST` | `/node/{session_id}/{node_id}/evaluate` | Evaluates selected answer and AI-scores user reasoning (1-5) |

<details>
<summary><b>🔍 Sample Evaluation Request & Response</b></summary>

**POST** `/node/{session_id}/{node_id}/evaluate`
```json
{
  "session_id": "9b1deb4d-3b7d-4bad-9bdd-2b0d7b3dcb6d",
  "node_id": "node_1",
  "selected_option_id": "B",
  "correct_option_id": "B",
  "question": "What is the primary difference between a qubit and a classical bit?",
  "node_label": "Qubits and Superposition",
  "reasoning": "A classical bit can only be 0 or 1, whereas a qubit can exist in a superposition of both states simultaneously."
}
```

**Response (`200 OK`):**
```json
{
  "correct": true,
  "reasoning_score": 5,
  "reasoning_feedback": "Excellent explanation highlighting the principle of quantum superposition.",
  "nodes_unlocked": ["node_2", "node_3"],
  "bridge_node_created": null,
  "message": "Correct! Well done."
}
```
</details>

### 📊 Progress Tracking (`/session`)
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/session/{session_id}/progress` | Mastered, Active, and Locked count with overall completion % |

---

## ☁️ Render Deployment

Synapse includes a built-in [`render.yaml`](./render.yaml) blueprint for one-click deployment.

### Option A: Using Render Blueprint
1. Push this repository to your GitHub account.
2. In [Render Dashboard](https://dashboard.render.com), click **New +** ➡️ **Blueprint**.
3. Select your repository. Render automatically reads `render.yaml`.
4. Enter your `GROQ_API_KEY` under the service environment settings.

### Option B: Manual Web Service
| Setting | Value |
| :--- | :--- |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install --upgrade pip && pip install -r requirements.txt` |
| **Start Command** | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| **Health Check Path** | `/health` |

#### Required Environment Variables on Render:
- `PYTHON_VERSION` = `3.12.3`
- `GROQ_API_KEY` = `gsk_your_groq_key`
- `ALLOWED_ORIGINS` = `*` (or your frontend domain)
- `ENVIRONMENT` = `production`

---

## 🤝 Frontend Integration

Synapse backend integrates seamlessly with React, Next.js, Vue, or mobile apps:

```javascript
// src/api/synapse.js
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'https://synapse-api.onrender.com';

export const SynapseAPI = {
  // Check backend health
  checkHealth: () => fetch(`${API_BASE_URL}/health`).then(res => res.json()),

  // Generate learning tree
  generateTree: (topic) => 
    fetch(`${API_BASE_URL}/tree/generate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ topic })
    }).then(res => res.json()),

  // Upload PDF Syllabus
  generateFromPdf: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return fetch(`${API_BASE_URL}/tree/generate-from-pdf`, {
      method: 'POST',
      body: formData
    }).then(res => res.json());
  },

  // Get lesson & quiz
  getLesson: (sessionId, nodeId) =>
    fetch(`${API_BASE_URL}/node/${sessionId}/${nodeId}/lesson`).then(res => res.json()),

  // Submit quiz answer and reasoning
  evaluate: (payload) =>
    fetch(`${API_BASE_URL}/node/${payload.session_id}/${payload.node_id}/evaluate`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    }).then(res => res.json()),

  // Session progress stats
  getProgress: (sessionId) =>
    fetch(`${API_BASE_URL}/session/${sessionId}/progress`).then(res => res.json()),
};
```

---

<div align="center">

Made with ❤️ by [Vijayakumar I A G](https://github.com/iagvijayakumar-ops)

</div>
