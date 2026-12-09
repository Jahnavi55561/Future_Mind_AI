# IRA FutureMind AI
### An AI-Powered Smart School Management & Student Learning Platform

<p align="center">
  <b>Every Child Has a Spark. Let's Make It Shine.</b>
</p>

<p align="center">
  A smart digital school ecosystem designed to connect students, parents, and teachers through academic management, interactive learning, and AI-powered educational experiences.
</p>
https://future-mind-ai.onrender.com
---

## 📌 Table of Contents

- [Overview](#-overview)
- [Problem Statement](#-problem-statement)
- [Project Objectives](#-project-objectives)
- [Key Features](#-key-features)
- [Platform Modules](#-platform-modules)
- [Technology Stack](#-technology-stack)
- [System Architecture](#-system-architecture)
- [Project Structure](#-project-structure)
- [Installation and Setup](#-installation-and-setup)
- [Demo Accounts](#-demo-accounts)
- [Application Workflow](#-application-workflow)
- [Future Scope](#-future-scope)
- [Security and Privacy](#-security-and-privacy)
- [Current Project Status](#-current-project-status)
- [Contributing](#-contributing)
- [Author](#-author)

---

## 🌟 Overview

**IRA FutureMind AI** is a web-based smart school management and student development platform designed to modernize the educational experience.

The platform provides separate portals for students, parents, and teachers, allowing each user to access relevant academic information and educational services.

It combines school management functionality with interactive learning modules and AI-assisted educational features.

The vision is to create an integrated educational ecosystem that supports academic progress, creativity, critical thinking, communication skills, and future-ready learning.

**Project:** IRA International School – FutureMind AI  
**Location:** Hukumpeta, Rajahmundry, Andhra Pradesh, India  
**Project Type:** AI-Powered Educational Technology Platform  
**Current Version:** Prototype / Development Stage

---

## 🎯 Problem Statement

Traditional school management systems often maintain academic records, attendance, parent communication, and learning activities across separate systems.

This can create challenges such as:

- Limited visibility into individual student progress.
- Delayed communication between parents and teachers.
- Manual academic record management.
- Limited access to interactive learning activities.
- Difficulty identifying individual learning needs.
- Lack of centralized student development information.

IRA FutureMind AI aims to address these challenges through a unified digital platform.

---

## 🎯 Project Objectives

1. Develop a centralized school management platform.
2. Provide role-based access for students, parents, and teachers.
3. Improve communication between parents and teachers.
4. Digitize academic performance and attendance records.
5. Encourage interactive and self-paced learning.
6. Introduce AI-assisted educational experiences.
7. Support holistic student development beyond academics.
8. Build a foundation for future intelligent school management.

---

## 🚀 Key Features

### 1. Role-Based Authentication

Separate login experiences for:

- Student Portal
- Parent Portal
- Teacher Portal

Each role receives access to its relevant dashboard.

### 2. Student Portal

Students can access their academic information and learning activities.

Planned and implemented dashboard capabilities include:

- Student profile information.
- Academic performance overview.
- Assessment records.
- Attendance information.
- Teacher feedback.
- BrainBoost learning activities.

### 3. Parent Portal

Parents can monitor their children's academic progress.

Features:

- Student profile information.
- Academic performance overview.
- Assessment history.
- Attendance records.
- Teacher feedback.
- Connect another student using a student ID and school-provided link code.

### 4. Teacher Portal

Teachers can access student records through a centralized dashboard.

Current dashboard features:

- View registered students.
- View student IDs.
- View class and section details.
- View average academic scores.
- View assessment counts.
- View attendance record counts.
- View teacher feedback counts.

### 5. BrainBoost Zone

An interactive learning environment designed to encourage students to develop different skills.

Learning modules include:

- Brain games.
- Chess with AI opponent.
- Online assessments.
- Mathematics practice.
- Science learning.
- English practice.
- General knowledge.
- Verbal communication activities.
- Student progress tracking.
- Teacher feedback.

### 6. Chess AI Learning

An interactive chess experience where students can practice against an AI opponent.

Technology:

- JavaScript chess library.
- Stockfish chess engine.
- Browser-based interaction.

### 7. AI Educational Assistant

An AI-assisted school information and educational support experience.

The assistant is designed to help users access school-related information and explore educational topics.

### 8. Admission Enquiry

A digital admission enquiry form allows prospective parents to submit their details through the school website.

Enquiry information is handled through the Flask backend and database.

### 9. Responsive School Website

The public-facing website introduces:

- School vision.
- Academics.
- Activities.
- Future skills.
- Holistic growth.
- BrainBoost Zone.
- Parent Connect.
- Admissions.

---

## 🧩 Platform Modules

| Module | Purpose |
|---|---|
| Public Website | School information and admissions |
| AI Assistant | Educational and school information support |
| Student Portal | Academic information and learning |
| Parent Portal | Student progress monitoring |
| Teacher Portal | Student academic overview |
| BrainBoost Zone | Interactive learning |
| Chess AI | Chess-based logical thinking practice |
| Admission Enquiry | Digital enquiry management |

---

## 💻 Technology Stack

### Backend

- Python
- Flask
- Flask-SQLAlchemy
- SQLite

### Frontend

- HTML5
- CSS3
- JavaScript
- Responsive UI

### AI and Learning

- AI-assisted educational features
- JavaScript-based chess integration
- Stockfish chess engine
- Interactive assessment modules

### Development Tools

- Visual Studio Code
- Git
- GitHub
- Python Virtual Environment

---

## 🏗️ System Architecture

The platform follows a web application architecture.

```text
             USERS
               |
      +--------+--------+
      |        |        |
    Student  Parent   Teacher
      |        |        |
      +--------+--------+
               |
        FLASK WEB SERVER
               |
      +--------+---------+
      |        |         |
 Authentication APIs   AI Assistant
      |        |         |
      +--------+---------+
               |
       APPLICATION LOGIC
               |
       FLASK-SQLALCHEMY
               |
          SQLITE DB
               |
       Student Academic Data
       Attendance Records
       Assessment Scores
       Teacher Feedback
       Admission Enquiries
```

---

## 📁 Project Structure

```text
IRA-FUTUREMIND-AI/
│
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── instance/
│
├── static/
│   ├── css/
│   │   ├── style.css
│   │   └── brainboost.css
│   │
│   ├── js/
│   │   ├── script.js
│   │   ├── brainboost.js
│   │   └── chess.min.js
│   │
│   └── engine/
│       ├── stockfish-19-lite-single.js
│       └── stockfish-19-lite-single.wasm
│
└── templates/
    ├── index.html
    ├── detail.html
    │
    ├── auth/
    │   ├── login.html
    │   ├── student_login.html
    │   ├── parent_login.html
    │   └── teacher_login.html
    │
    └── dashboards/
        ├── student_dashboard.html
        ├── parent_dashboard.html
        └── teacher_dashboard.html
```

---

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.10 or later recommended.
- Git.
- Visual Studio Code or another code editor.
- A modern web browser.

### Step 1: Clone the Repository

```bash
git clone https://github.com/Jahnavi55561/Future_Mind_AI.git
```

### Step 2: Navigate to the Project

```bash
cd Future_Mind_AI
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Environment

**Windows CMD:**

```cmd
venv\Scripts\activate
```

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
python app.py
```

### Step 7: Open in Browser

```text
http://127.0.0.1:5000/
```

---

## 🔐 Demo Accounts

The current development prototype includes demonstration accounts.

| Role | Username | Password |
|---|---|---|
| Student | IRA1001 | Student@123 |
| Parent | parent1@ira.demo | Parent@123 |
| Teacher | teacher@ira.demo | Teacher@123 |

Additional demo student IDs:

- IRA1002
- IRA1003

**Note:** These are development-only demonstration credentials, not real school accounts. Do not reuse them in production.

---

## 🔄 Application Workflow

1. Users open the school website.
2. Users select their respective portal.
3. The application authenticates the submitted credentials.
4. The Flask backend identifies the user's role.
5. The appropriate dashboard is displayed.
6. Academic information is retrieved from the database.
7. Students and parents can access relevant learning and progress information.
8. Teachers can access student academic records.

---

## 🔮 Future Scope

IRA FutureMind AI is envisioned as a scalable intelligent education ecosystem. The following features are planned enhancements and are not represented as fully implemented functionality.

### 1. AI-Powered Personalized Learning

- Personalized learning recommendations.
- Adaptive question difficulty.
- Identification of learning gaps.
- Individual learning paths.
- AI-generated practice activities.
- Progress-based learning suggestions.

### 2. Advanced AI Tutor

- Subject-wise AI tutor.
- Interactive doubt clarification.
- Step-by-step educational explanations.
- Multilingual learning assistance.
- Age-appropriate learning support.
- Voice-based educational interaction.

### 3. Advanced Parent Dashboard

- Real-time attendance notifications.
- Weekly and monthly performance reports.
- Learning progress visualization.
- Homework and assignment tracking.
- Parent-teacher meeting scheduling.
- Student achievement notifications.

### 4. Advanced Teacher Dashboard

- Student performance analytics.
- Automated report generation.
- Assignment creation and evaluation.
- Class-wise performance comparison.
- Learning gap identification.
- Personalized feedback recommendations.

### 5. AI-Based Student Performance Analytics

- Identify academic improvement trends.
- Detect subjects where students need support.
- Generate progress summaries.
- Recommend suitable practice activities.
- Visualize individual and class-level performance.

### 6. Smart Attendance Management

- QR-based attendance.
- Secure digital attendance records.
- Parent notifications for attendance updates.
- Monthly attendance reports.
- Attendance analytics.

### 7. Future Skills Development

Expand BrainBoost Zone with:

- Coding for children.
- Robotics learning.
- AI fundamentals.
- Computational thinking.
- Creative problem-solving.
- Entrepreneurship activities.
- Communication and leadership activities.

### 8. Gamified Learning Ecosystem

- Learning points and achievements.
- Educational challenges.
- Skill-based badges.
- Learning milestones.
- Age-appropriate competitions.
- Interactive educational games.

### 9. Cloud-Based Deployment

- Cloud-hosted application.
- Managed database services.
- Secure cloud storage.
- Automated backups.
- Scalable application infrastructure.
- Improved availability and performance.

### 10. Mobile Application

Develop dedicated Android and iOS applications for:

- Students.
- Parents.
- Teachers.
- School administrators.

### 11. Digital Learning Resources

- Online study materials.
- Video-based learning.
- Digital homework submission.
- Online examinations.
- E-learning resources.
- Student learning portfolios.

### 12. School Administration and Analytics

- Student admission management.
- Staff management.
- Timetable management.
- Academic calendar.
- School-wide performance reports.
- Administrative dashboards.

### 13. Responsible and Safe AI

- Age-appropriate AI responses.
- Student data privacy protection.
- Role-based data access.
- Human oversight for important educational decisions.
- Responsible AI recommendations.
- Transparent AI-assisted assessment processes.

---

## 🔒 Security and Privacy

Security is an important part of the platform's development.

Planned and current development considerations include:

- Role-based authentication.
- Password hashing.
- Session management.
- Controlled access to student information.
- Secure handling of application secrets.
- Input validation.
- Database protection.
- HTTPS deployment.

Production deployment requires additional security testing, secure configuration, authorization checks on every sensitive API, CSRF protection, and privacy safeguards.

---

## 📊 Current Project Status

**Development Stage: Working Prototype**

| Component | Status |
|---|---|
| Public School Website | Implemented |
| Student Login | Implemented |
| Parent Login | Implemented |
| Teacher Login | Implemented |
| Student Dashboard | Implemented |
| Parent Dashboard | Implemented |
| Teacher Dashboard | Implemented |
| Student Academic Overview | Implemented |
| Parent Student Linking | Prototype implementation |
| BrainBoost Zone | Implemented modules |
| Chess AI | Working |
| Admission Enquiry | Implemented |
| Advanced AI Analytics | Planned |
| Mobile Application | Planned |
| Cloud Deployment | Planned |

---

## 🤝 Contributing

Contributions, ideas, and suggestions are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Test your implementation.
5. Submit a pull request.

For major changes, please open an issue first to discuss the proposed improvements.

---

## 👩‍💻 Author

**Jahnavi Varma**

B.Tech – Computer Science and Engineering (AI & ML)

GitHub: [Jahnavi55561](https://github.com/Jahnavi55561)

Project Repository: [Future_Mind_AI](https://github.com/Jahnavi55561/Future_Mind_AI)

---

## 🌱 Vision

> Building more than a school management system — creating an intelligent learning environment where every child can discover their potential, develop future-ready skills, and grow with confidence.

**IRA International School | FutureMind AI**

*Every Child Has a Spark. Let's Make It Shine.*
