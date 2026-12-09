# AI Career Co-Pilot
# 🚀 AI Career Co-Pilot

An intelligent **AI Resume & ATS Analyzer** web application built with **Flask** and **TiDB Cloud**. It evaluates resumes against job descriptions using a hybrid **TF-IDF Cosine Similarity + LLM Prediction** engine to help job seekers optimize their resumes and boost their ATS score.

---

## ✨ Key Features

- **📄 Smart Resume Parsing:** Extracts key skills, experience, and qualifications from uploaded resumes.
- **🎯 ATS Score Calculation:** Uses Hybrid TF-IDF Cosine Similarity & AI/LLM analysis to match resumes with job descriptions.
- **📊 Full-Page Report Portal:** Generates a detailed, actionable feedback report highlighting missing keywords and improvement areas.
- **☁️ Cloud Database Integration:** Powered by **TiDB Cloud** for reliable and scalable data storage.

---

## 🛠️ Tech Stack

- **Backend:** Python, Flask, Gunicorn (`wsgi.py`)
- **Frontend:** HTML5, CSS3
- **Database:** TiDB Cloud
- **AI / NLP:** TF-IDF Vectorizer, Cosine Similarity, LLM API

---

## ⚙️ Installation & Setup

Follow these steps to run the project locally on your machine:

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd AI-carrer-copilot
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Environment Variables:**
   Create a `.env` file in the root directory and add your database and API credentials:
   ```env
   DATABASE_URL=your_tidb_cloud_connection_string
   API_KEY=your_llm_api_key
   ```

4. **Run the application:**
   ```bash
   python app.py
   ```
   Open your browser and go to `http://127.0.0`.

---

## 👨‍💻 Author

**Ayush Yadav**  
- GitHub: [@Ayushyada819](https://github.com)

