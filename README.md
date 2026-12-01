# 🚀 FloDesk AI – Intelligent Customer Support Platform

FloDesk AI is an AI-powered customer support and ticket management platform built using Python, Flask, and Google Gemini AI.

It helps customers submit and track support tickets while enabling administrators to manage complaints with AI-powered assistance.

## ✨ Features

### 👤 Customer Features
- User registration and login
- Create customer support tickets
- Track ticket status
- View ticket details

### 🛠️ Admin Features
- Admin dashboard
- View and manage customer tickets
- Search and filter tickets
- Update ticket status and priority

### 🤖 AI-Powered Features
- **Ticket Summarization:** Generate concise summaries of customer complaints.
- **Category Recommendation:** Suggest suitable ticket categories.
- **Priority Recommendation:** Recommend ticket priority based on complaint details.
- **AI Response Drafting:** Generate customer support response drafts for administrator review.

## 🧰 Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| Flask-SQLAlchemy | Database integration |
| SQLite | Database |
| Google Gemini AI | Generative AI |
| HTML & CSS | Frontend |
| JavaScript | Frontend interactions |
| Waitress / Gunicorn | Application serving |

## 🏗️ Project Structure

```text
FloDesk/
│
├── app.py
├── models.py
├── ai_service.py
├── create_admin.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── customer_dashboard.html
│   ├── admin_dashboard.html
│   ├── create_ticket.html
│   ├── ticket_details.html
│   ├── ai_summary.html
│   ├── ai_category.html
│   ├── ai_priority.html
│   └── ai_response.html
│
└── static/
    ├── css/
    ├── js/
    └── images/
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/DeepuKancherla/FloDesk.git
cd FloDesk
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your_secret_key
GEMINI_API_KEY=your_gemini_api_key
```

Never upload your `.env` file or expose your API keys.

### 5. Run the application

```bash
python app.py
```

Open your browser:

```text
http://127.0.0.1:5000/
```

## 🔑 Admin Setup

Run the admin creation script:

```bash
python create_admin.py
```

Follow the terminal prompts to create an administrator account.

## 🌐 Deployment

FloDesk AI is deployed using Render.

Live Demo: **[Add your Render URL here]**

## 🎯 Project Objective

The objective of FloDesk AI is to explore how Generative AI can improve customer support workflows through intelligent ticket analysis, prioritization, summarization, and response drafting.

## 👩‍💻 Developer

**DeepuKancherla**

GitHub: [DeepuKancherla](https://github.com/DeepuKancherla)

---

⭐ If you find this project interesting, consider giving the repository a star!
