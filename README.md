# AI-First CRM: HCP Interaction Module 🩺🤖

An intelligent, chat-driven Customer Relationship Management (CRM) module tailored for the pharmaceutical and life sciences industry. 

Instead of forcing field representatives to manually fill out complex, multi-page compliance forms, this application uses a **LangGraph-powered AI Agent** to extract structured data from natural conversation. Reps can simply type what happened during their meeting, and the AI will automatically log the interaction, match database records, track physical drug samples, and generate follow-up tasks.

## ✨ Key Features

### The LangGraph AI Agent (5 Specialized Tools)
1. **`search_hcp_directory`**: Cross-references conversational names (e.g., "Smith") with a mock database to ensure data integrity (e.g., "Dr. John Smith, MD").
2. **`log_interaction`**: The core NLP extraction engine that identifies the date, key topics discussed, and infers the HCP's sentiment (Positive/Neutral/Negative).
3. **`generate_follow_up_actions`**: A smart advisor that listens for specific clinical keywords (like "efficacy") to automatically suggest actionable next steps.
4. **`log_sample_distribution`**: A compliance tracker that explicitly extracts quantities and names of physical drug samples left with the HCP.
5. **`edit_interaction`**: A precision auto-correction tool that allows users to modify a single field (e.g., "Change sentiment to neutral") without hallucinating or erasing the rest of the form.

### Enterprise Features
* **Real-Time State Sync**: The React frontend uses Redux Toolkit to seamlessly mirror the LangGraph `StateGraph`, updating the read-only UI instantly as the AI processes information.
* **Secure Authentication**: Protected by a JWT (JSON Web Token) login system with bcrypt password hashing.
* **Cloud Database**: Fully integrated with a serverless Neon PostgreSQL database via SQLAlchemy to permanently and securely store interaction logs.

---

## 🛠️ Tech Stack

**Frontend:**
* React (Vite)
* Redux Toolkit (State Management)
* Axios
* Pure CSS (Flexbox, Inter Font)

**Backend:**
* Python & FastAPI
* LangGraph & LangChain
* Groq API (LLM Engine)
* PostgreSQL (Neon Cloud)
* SQLAlchemy (ORM)
* PyJWT & Bcrypt (Security)

---

## 🚀 How to Run the Project Locally

### 1. Clone the Repository
```bash
git clone [https://github.com/Parasgera5/AI-CRM.git](https://github.com/Parasgera5/AI-CRM.git)
cd your-repo-name

cd crm-backend

# Create a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate

# Install dependencies
pip install fastapi uvicorn langchain-core langchain-groq langgraph pydantic sqlalchemy psycopg2-binary passlib bcrypt pyjwt python-dotenv

# Set up Environment Variables
# Create a .env file in the crm-backend folder and add your Groq API Key:
# GROQ_API_KEY=your_api_key_here

# Run the server
uvicorn main:app --reload

cd crm-frontend

# Install dependencies
npm install
npm install @reduxjs/toolkit react-redux axios

# Run the development server
npm run dev