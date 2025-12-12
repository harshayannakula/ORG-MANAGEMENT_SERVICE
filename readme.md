# 🚀 Organization Management Service

A modular, multi-tenant backend system built with **FastAPI + MongoDB**.  
Each organization gets its **own dynamically created collection**, while the **Master DB** stores metadata and admin credentials.  
The system supports **create, update, delete, and lookup** operations for organizations along with **secure JWT-based admin authentication**.

---

## 🔧 Tech Stack

- **FastAPI** – Web framework  
- **Motor** – Async MongoDB client  
- **MongoDB** – Database  
- **Pydantic** – Validation  
- **Passlib (bcrypt)** – Password hashing  
- **PyJWT** – JWT authentication  
- **Uvicorn** – ASGI server  
- **python-slugify** – Safe collection naming  

---

## 🔐 Environment Variables (`.env`)

Create a `.env` file in the **project root**:

MASTER_DB_URI=mongodb://localhost:27017
MASTER_DB_NAME=master_db
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256



---

## ▶️ How to Run the Project Locally

### **1. Clone the Repository**
```bash
git clone https://github.com/harshayannakula/ORG-MANAGEMENT_SERVICE
cd org-management-service

2. Create a Virtual Environment

python3.11 -m venv venv
source venv/bin/activate   # Mac/Linux

# OR (Windows)
venv\Scripts\activate


3. Install Dependencies

pip install -r app/requirements.txt


4. Start MongoDB

Local installation or using Docker:

docker run -d -p 27017:27017 --name mongo mongo


5. Start the FastAPI Server

⚠️ IMPORTANT: Use the venv Python to avoid subprocess issues.

python -m uvicorn app.main:app --reload --port 8000


Server will start at:

👉 http://127.0.0.1:8000

Interactive API Docs:

👉 http://127.0.0.1:8000/docs