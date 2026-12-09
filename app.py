import os
from datetime import datetime, date, timedelta
from functools import wraps

from flask import (
    Flask, render_template, request, jsonify,
    redirect, url_for, session, flash
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

load_dotenv()

# =========================================================
# APPLICATION CONFIGURATION
# =========================================================

app = Flask(__name__, instance_relative_config=True)
os.makedirs(app.instance_path, exist_ok=True)

app.config["SECRET_KEY"] = os.getenv(
    "SECRET_KEY",
    "ira-futuremind-demo-change-this"
)

app.config["SQLALCHEMY_DATABASE_URI"] = (
    "sqlite:///" + os.path.join(app.instance_path, "ira_futuremind.db")
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# =========================================================
# EXISTING DATABASE MODELS
# =========================================================

class AdmissionEnquiry(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    parent_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    class_name = db.Column(db.String(50), nullable=False)
    message = db.Column(db.String(1000))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class BrainBoostStudent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    display_name = db.Column(db.String(100), nullable=False)
    class_group = db.Column(db.String(30), default="Both")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class BrainBoostScore(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("brain_boost_student.id"),
        nullable=False
    )

    activity_type = db.Column(db.String(50), nullable=False)
    activity_name = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Float, nullable=False)
    max_score = db.Column(db.Float, nullable=False)
    feedback = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class BrainBoostTeacherFeedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("brain_boost_student.id"),
        nullable=False
    )

    teacher_name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    message = db.Column(db.String(1000))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# =========================================================
# NEW DATABASE MODELS - LOGIN AND SCHOOL PORTAL
# =========================================================

class UserAccount(db.Model):
    __tablename__ = "user_account"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    display_name = db.Column(db.String(100), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class SchoolStudentProfile(db.Model):
    __tablename__ = "school_student_profile"

    id = db.Column(db.Integer, primary_key=True)
    student_code = db.Column(db.String(30), unique=True, nullable=False)
    link_code = db.Column(db.String(40), unique=True, nullable=False)
    display_name = db.Column(db.String(100), nullable=False)
    class_name = db.Column(db.String(30), nullable=False)
    section = db.Column(db.String(20), default="A")

    brainboost_student_id = db.Column(
        db.Integer,
        db.ForeignKey("brain_boost_student.id"),
        unique=True
    )

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    brainboost_student = db.relationship(
        "BrainBoostStudent",
        foreign_keys=[brainboost_student_id]
    )


class ParentStudentLink(db.Model):
    __tablename__ = "parent_student_link"

    id = db.Column(db.Integer, primary_key=True)

    parent_id = db.Column(
        db.Integer,
        db.ForeignKey("user_account.id"),
        nullable=False
    )

    student_profile_id = db.Column(
        db.Integer,
        db.ForeignKey("school_student_profile.id"),
        nullable=False
    )

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    parent = db.relationship("UserAccount")
    student = db.relationship("SchoolStudentProfile")

    __table_args__ = (
        db.UniqueConstraint(
            "parent_id",
            "student_profile_id",
            name="unique_parent_student_link"
        ),
    )


class StudentAttendance(db.Model):
    __tablename__ = "student_attendance"

    id = db.Column(db.Integer, primary_key=True)

    student_profile_id = db.Column(
        db.Integer,
        db.ForeignKey("school_student_profile.id"),
        nullable=False
    )

    attendance_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False)
    remarks = db.Column(db.String(300))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    student = db.relationship("SchoolStudentProfile")

    __table_args__ = (
        db.UniqueConstraint(
            "student_profile_id",
            "attendance_date",
            name="unique_student_attendance_date"
        ),
    )


# =========================================================
# SCHOOL INFORMATION
# =========================================================

SCHOOL_INFO = {
    "name": "IRA International School",
    "location": "Hukumpeta, Rajahmundry",
    "activities": [
        "Abacus", "Chess", "Karate",
        "Dance", "Spoken English", "Creative Arts"
    ],
    "future_skills": [
        "Robotics", "Artificial Intelligence",
        "Creative Thinking", "Entrepreneurship"
    ]
}


# =========================================================
# PUBLIC WEBSITE CONTENT
# =========================================================

PUBLIC_PAGES = {
    "academics": {
        "title": "Academic Excellence",
        "subtitle": "Building Strong Foundations for Lifelong Learning",
        "description": (
            "Explore an educational experience that encourages "
            "understanding, curiosity, subject knowledge and "
            "continuous learning."
        ),
        "items": [
            {
                "title": "Curriculum & Subjects",
                "description": "Explore class-wise subjects and curriculum information approved by the school."
            },
            {
                "title": "Teaching & Learning",
                "description": "Discover learning methods that encourage understanding, participation and curiosity."
            },
            {
                "title": "Academic Progress",
                "description": "Understand student progress through verified academic records and teacher feedback."
            },
            {
                "title": "Learning Support",
                "description": "Explore ways to support students in their learning journey."
            },
            {
                "title": "Assessments",
                "description": "View approved information about assessments and academic evaluation."
            },
            {
                "title": "Parent Communication",
                "description": "Keep parents informed through authorised academic updates."
            }
        ],
        "note": (
            "Official curriculum, class details, results and "
            "academic records must be verified by the school."
        )
    },

    "activities": {
        "title": "Activities & Creative Development",
        "subtitle": "Discover Talents Beyond the Classroom",
        "description": (
            "Activities can help children explore interests, "
            "develop confidence and discover their individual talents."
        ),
        "items": [
            {
                "title": "Dance",
                "description": "Explore rhythm, movement, cultural expression and confidence."
            },
            {
                "title": "Karate",
                "description": "Develop discipline, focus, fitness and self-confidence."
            },
            {
                "title": "Chess",
                "description": "Practise strategic thinking, concentration and problem-solving."
            },
            {
                "title": "Abacus",
                "description": "Explore number skills, mental calculation and concentration."
            },
            {
                "title": "Spoken English",
                "description": "Build communication, vocabulary and presentation skills."
            },
            {
                "title": "Creative Arts",
                "description": "Encourage imagination, artistic expression and original ideas."
            }
        ],
        "note": (
            "Please confirm the currently available activities, "
            "timetables and instructors with the school."
        )
    },

    "future-skills": {
        "title": "Future Skills Academy",
        "subtitle": "Preparing Children for Tomorrow",
        "description": (
            "Introduce children to creativity, technology, "
            "innovation and practical problem-solving."
        ),
        "items": [
            {
                "title": "Robotics",
                "description": "Explore basic robotics concepts, components, building and hands-on activities."
            },
            {
                "title": "Artificial Intelligence",
                "description": "Understand age-appropriate AI concepts and real-world applications."
            },
            {
                "title": "Creative Thinking",
                "description": "Develop imagination, curiosity and different approaches to solving problems."
            },
            {
                "title": "Entrepreneurship",
                "description": "Explore ideas, teamwork, planning and simple project development."
            }
        ],
        "note": (
            "These are proposed future-skills programmes. "
            "Their availability depends on official school approval."
        )
    },

    "holistic-growth": {
        "title": "Holistic Growth & Achievements",
        "subtitle": "Every Child Has Something Special to Celebrate",
        "description": (
            "Growth includes academic learning, creativity, "
            "communication, teamwork and personal development."
        ),
        "items": [
            {
                "title": "Academic Growth",
                "description": "Recognise learning progress and academic milestones using verified records."
            },
            {
                "title": "Sports & Cultural Activities",
                "description": "Celebrate participation and achievements in approved activities."
            },
            {
                "title": "Communication & Confidence",
                "description": "Encourage speaking, presentation and self-expression."
            },
            {
                "title": "Leadership & Teamwork",
                "description": "Develop collaboration, responsibility and leadership skills."
            },
            {
                "title": "Creativity & Innovation",
                "description": "Showcase approved creative work, ideas and student projects."
            },
            {
                "title": "Certificates & Recognition",
                "description": "Celebrate verified achievements and recognition received by students."
            }
        ],
        "note": (
            "Student names, photographs, results and achievements "
            "must only be published with appropriate school approval "
            "and permissions."
        )
    }
}


# =========================================================
# BRAINBOOST QUESTION BANK
# =========================================================

BRAINBOOST_QUESTIONS = {
    "Mathematics": {
        "easy": [
            {"question": "What is 5 + 7?", "options": ["10", "12", "13", "14"], "answer": 1},
            {"question": "What is 9 × 3?", "options": ["18", "21", "27", "30"], "answer": 2},
            {"question": "What is half of 20?", "options": ["5", "10", "15", "20"], "answer": 1}
        ],
        "medium": [
            {"question": "What is 15 × 4?", "options": ["45", "50", "60", "65"], "answer": 2},
            {"question": "What is 144 ÷ 12?", "options": ["10", "11", "12", "14"], "answer": 2},
            {"question": "What is 25% of 200?", "options": ["25", "40", "50", "75"], "answer": 2}
        ],
        "hard": [
            {"question": "What is the square of 15?", "options": ["125", "200", "225", "250"], "answer": 2},
            {"question": "What is 3/4 of 80?", "options": ["40", "50", "60", "70"], "answer": 2},
            {"question": "Solve: 18 × 12", "options": ["196", "206", "216", "226"], "answer": 2}
        ]
    },

    "Science": {
        "easy": [
            {"question": "Which planet do we live on?", "options": ["Mars", "Earth", "Venus", "Jupiter"], "answer": 1},
            {"question": "Which gas do plants absorb?", "options": ["Oxygen", "Nitrogen", "Carbon dioxide", "Hydrogen"], "answer": 2},
            {"question": "What is the boiling point of water at sea level?", "options": ["50°C", "75°C", "100°C", "150°C"], "answer": 2}
        ],
        "medium": [
            {"question": "Which organ pumps blood?", "options": ["Lungs", "Heart", "Brain", "Kidney"], "answer": 1},
            {"question": "What is the centre of an atom called?", "options": ["Electron", "Nucleus", "Cell", "Molecule"], "answer": 1},
            {"question": "Which force pulls objects towards Earth?", "options": ["Friction", "Magnetism", "Gravity", "Pressure"], "answer": 2}
        ],
        "hard": [
            {"question": "What is the chemical symbol for sodium?", "options": ["S", "So", "Na", "N"], "answer": 2},
            {"question": "Which part of a cell contains genetic material?", "options": ["Nucleus", "Membrane", "Cytoplasm", "Ribosome"], "answer": 0},
            {"question": "Which energy is stored in a stretched spring?", "options": ["Sound", "Elastic potential", "Light", "Thermal"], "answer": 1}
        ]
    },

    "English": {
        "easy": [
            {"question": "Choose the plural of 'child'.", "options": ["Childs", "Children", "Childes", "Childrens"], "answer": 1},
            {"question": "Choose the opposite of 'hot'.", "options": ["Warm", "Cold", "Heat", "Fire"], "answer": 1},
            {"question": "Which is a noun?", "options": ["Run", "Beautiful", "Teacher", "Quickly"], "answer": 2}
        ],
        "medium": [
            {"question": "Choose the correct sentence.", "options": ["She go to school.", "She goes to school.", "She going school.", "She gone school."], "answer": 1},
            {"question": "What is a synonym of 'happy'?", "options": ["Sad", "Angry", "Joyful", "Tired"], "answer": 2},
            {"question": "Choose the past tense of 'write'.", "options": ["Written", "Wrote", "Writing", "Writes"], "answer": 1}
        ],
        "hard": [
            {"question": "Identify the adjective: 'The clever student answered.'", "options": ["The", "Clever", "Student", "Answered"], "answer": 1},
            {"question": "Choose the correct passive voice.", "options": ["The ball kicked the boy.", "The ball was kicked by the boy.", "The boy was kicked.", "The ball is kicking."], "answer": 1},
            {"question": "What does 'reluctant' mean?", "options": ["Unwilling", "Excited", "Careless", "Certain"], "answer": 0}
        ]
    },

    "GK": {
        "easy": [
            {"question": "What is the capital of India?", "options": ["Mumbai", "New Delhi", "Chennai", "Hyderabad"], "answer": 1},
            {"question": "How many days are there in a week?", "options": ["5", "6", "7", "8"], "answer": 2},
            {"question": "Which is the national animal of India?", "options": ["Lion", "Tiger", "Elephant", "Peacock"], "answer": 1}
        ],
        "medium": [
            {"question": "Which is the largest ocean?", "options": ["Atlantic", "Indian", "Arctic", "Pacific"], "answer": 3},
            {"question": "Who wrote the Indian national anthem?", "options": ["Mahatma Gandhi", "Rabindranath Tagore", "Jawaharlal Nehru", "Sarojini Naidu"], "answer": 1},
            {"question": "Which is the smallest continent?", "options": ["Europe", "Australia", "Africa", "South America"], "answer": 1}
        ],
        "hard": [
            {"question": "Which is the largest planet in our solar system?", "options": ["Earth", "Saturn", "Jupiter", "Neptune"], "answer": 2},
            {"question": "What is the currency of Japan?", "options": ["Yuan", "Won", "Yen", "Ringgit"], "answer": 2},
            {"question": "Which gas is most abundant in Earth's atmosphere?", "options": ["Oxygen", "Nitrogen", "Carbon dioxide", "Hydrogen"], "answer": 1}
        ]
    },

    "Verbal": {
        "easy": [
            {"question": "Bird is to fly as fish is to...", "options": ["Run", "Swim", "Walk", "Climb"], "answer": 1},
            {"question": "Choose the opposite of 'begin'.", "options": ["Start", "Open", "End", "Create"], "answer": 2},
            {"question": "Which word does not belong?", "options": ["Apple", "Mango", "Carrot", "Banana"], "answer": 2}
        ],
        "medium": [
            {"question": "Monday, Tuesday, Wednesday, ...", "options": ["Friday", "Sunday", "Thursday", "Saturday"], "answer": 2},
            {"question": "Choose the word closest to 'brief'.", "options": ["Short", "Long", "Wide", "Heavy"], "answer": 0},
            {"question": "All roses are flowers. Which statement is true?", "options": ["All flowers are roses.", "Roses are flowers.", "No roses are flowers.", "All plants are roses."], "answer": 1}
        ],
        "hard": [
            {"question": "Choose the correctly spelled word.", "options": ["Accomodate", "Acommodate", "Accommodate", "Acomodate"], "answer": 2},
            {"question": "All Bloops are Razzies and all Razzies are Lazzies. All Bloops are...", "options": ["Lazzies", "Not Lazzies", "Razzies only", "Unknown"], "answer": 0},
            {"question": "Choose the antonym of 'expand'.", "options": ["Increase", "Enlarge", "Contract", "Extend"], "answer": 2}
        ]
    }
}


# =========================================================
# GENERAL HELPERS
# =========================================================

def api_error(message, status=400):
    return jsonify({
        "success": False,
        "message": message
    }), status


def get_json_data():
    return request.get_json(silent=True) or {}


def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return db.session.get(UserAccount, user_id)


def login_required(view_function):
    @wraps(view_function)
    def wrapped(*args, **kwargs):
        if not current_user():
            return redirect(url_for("login"))
        return view_function(*args, **kwargs)
    return wrapped


def role_required(*allowed_roles):
    def decorator(view_function):
        @wraps(view_function)
        def wrapped(*args, **kwargs):
            user = current_user()

            if not user:
                return redirect(url_for("login"))

            if user.role not in allowed_roles:
                return "You are not authorised to access this page.", 403

            return view_function(*args, **kwargs)
        return wrapped
    return decorator


def get_student_profile_for_user(user):
    if not user or user.role != "student":
        return None

    return SchoolStudentProfile.query.filter_by(
        student_code=user.username.upper()
    ).first()


def percentage_for_scores(scores):
    total_score = sum(item.score for item in scores)
    total_max = sum(item.max_score for item in scores)

    if total_max <= 0:
        return 0

    return round((total_score / total_max) * 100, 1)


def profile_report_data(profile):
    brainboost_id = profile.brainboost_student_id

    scores = []
    feedback = []

    if brainboost_id:
        scores = (
            BrainBoostScore.query
            .filter_by(student_id=brainboost_id)
            .order_by(BrainBoostScore.created_at.desc())
            .all()
        )

        feedback = (
            BrainBoostTeacherFeedback.query
            .filter_by(student_id=brainboost_id)
            .order_by(BrainBoostTeacherFeedback.created_at.desc())
            .all()
        )

    attendance = (
        StudentAttendance.query
        .filter_by(student_profile_id=profile.id)
        .order_by(StudentAttendance.attendance_date.desc())
        .all()
    )

    return {
        "profile": profile,
        "scores": scores,
        "feedback": feedback,
        "attendance": attendance,
        "average": percentage_for_scores(scores)
    }


def seed_demo_account(username, password, role, display_name):
    account = UserAccount.query.filter_by(username=username.lower()).first()

    if not account:
        account = UserAccount(
            username=username.lower(),
            role=role,
            display_name=display_name,
            is_active=True
        )
        account.set_password(password)
        db.session.add(account)

    return account


# =========================================================
# DEMO DATA INITIALISATION
# =========================================================

def initialise_demo_data():
    """
    Creates clearly labelled demonstration accounts and records.
    Existing records are not deleted or overwritten.
    """

    teacher = seed_demo_account(
        "teacher@ira.demo",
        "Teacher@123",
        "teacher",
        "Demo Teacher"
    )

    parent = seed_demo_account(
        "parent1@ira.demo",
        "Parent@123",
        "parent",
        "Demo Parent"
    )

    db.session.flush()

    demo_students = [
        {
            "code": "IRA1001",
            "link_code": "LINK1001",
            "name": "Aarav Sharma",
            "class": "5",
            "section": "A",
            "group": "Primary"
        },
        {
            "code": "IRA1002",
            "link_code": "LINK1002",
            "name": "Ananya Reddy",
            "class": "6",
            "section": "A",
            "group": "Primary"
        },
        {
            "code": "IRA1003",
            "link_code": "LINK1003",
            "name": "Vihaan Kumar",
            "class": "8",
            "section": "B",
            "group": "Secondary"
        }
    ]

    profiles = []

    for item in demo_students:
        profile = SchoolStudentProfile.query.filter_by(
            student_code=item["code"]
        ).first()

        if not profile:
            brainboost_student = BrainBoostStudent(
                display_name=item["name"],
                class_group=item["group"]
            )
            db.session.add(brainboost_student)
            db.session.flush()

            profile = SchoolStudentProfile(
                student_code=item["code"],
                link_code=item["link_code"],
                display_name=item["name"],
                class_name=item["class"],
                section=item["section"],
                brainboost_student_id=brainboost_student.id
            )
            db.session.add(profile)

        profiles.append(profile)

    db.session.flush()

    # Student login accounts use the Student ID as username.
    for profile in profiles:
        seed_demo_account(
            profile.student_code,
            "Student@123",
            "student",
            profile.display_name
        )

    # Connect the demo parent to the first student.
    parent_link = ParentStudentLink.query.filter_by(
        parent_id=parent.id,
        student_profile_id=profiles[0].id
    ).first()

    if not parent_link:
        db.session.add(
            ParentStudentLink(
                parent_id=parent.id,
                student_profile_id=profiles[0].id
            )
        )

    # Demo scores and feedback are inserted only once per student.
    for profile in profiles:
        brainboost_id = profile.brainboost_student_id

        existing_score = BrainBoostScore.query.filter_by(
            student_id=brainboost_id
        ).first()

        if not existing_score:
            demo_scores = [
                ("assessment", "Mathematics Test", 18, 20, "Good problem-solving skills."),
                ("assessment", "Science Test", 16, 20, "Keep practising scientific concepts."),
                ("verbal", "English Practice", 17, 20, "Good vocabulary development.")
            ]

            for activity_type, activity_name, score, maximum, note in demo_scores:
                db.session.add(
                    BrainBoostScore(
                        student_id=brainboost_id,
                        activity_type=activity_type,
                        activity_name=activity_name,
                        score=score,
                        max_score=maximum,
                        feedback=note,
                        created_at=datetime.utcnow() - timedelta(days=3)
                    )
                )

        existing_feedback = BrainBoostTeacherFeedback.query.filter_by(
            student_id=brainboost_id
        ).first()

        if not existing_feedback:
            db.session.add(
                BrainBoostTeacherFeedback(
                    student_id=brainboost_id,
                    teacher_name="Demo Teacher",
                    category="Overall Development",
                    rating=5,
                    message="Participates actively and shows consistent learning progress."
                )
            )

        # Add a few demo attendance records.
        for days_ago in range(1, 6):
            attendance_date = date.today() - timedelta(days=days_ago)

            existing_attendance = StudentAttendance.query.filter_by(
                student_profile_id=profile.id,
                attendance_date=attendance_date
            ).first()

            if not existing_attendance:
                db.session.add(
                    StudentAttendance(
                        student_profile_id=profile.id,
                        attendance_date=attendance_date,
                        status="Present" if days_ago != 3 else "Absent",
                        remarks="Demo attendance record"
                    )
                )

    db.session.commit()


# =========================================================
# HOMEPAGE AND PUBLIC PAGES
# =========================================================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/<page_slug>")
def public_page(page_slug):
    page = PUBLIC_PAGES.get(page_slug)

    if not page:
        return "Page not found", 404

    return render_template(
        "detail.html",
        page=page,
        page_slug=page_slug
    )


# =========================================================
# LOGIN PAGES
# =========================================================

@app.route("/login")
def login():
    if current_user():
        return redirect(url_for("dashboard_router"))

    return render_template("auth/login.html")


@app.route("/login/student", methods=["GET", "POST"])
def student_login():
    return handle_role_login("student", "auth/student_login.html")


@app.route("/login/parent", methods=["GET", "POST"])
def parent_login():
    return handle_role_login("parent", "auth/parent_login.html")


@app.route("/login/teacher", methods=["GET", "POST"])
def teacher_login():
    return handle_role_login("teacher", "auth/teacher_login.html")


def handle_role_login(expected_role, template_name):
    if request.method == "GET":
        if current_user():
            return redirect(url_for("dashboard_router"))

        return render_template(template_name)

    username = str(request.form.get("username", "")).strip().lower()
    password = str(request.form.get("password", ""))

    if not username or not password:
        flash("Please enter both username and password.", "error")
        return render_template(template_name)

    account = UserAccount.query.filter_by(username=username).first()

    if (
        not account
        or not account.is_active
        or account.role != expected_role
        or not account.check_password(password)
    ):
        flash("Invalid login details. Please try again.", "error")
        return render_template(template_name)

    session.clear()
    session["user_id"] = account.id
    session["role"] = account.role

    return redirect(url_for("dashboard_router"))


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard_router():
    user = current_user()

    if user.role == "student":
        return redirect(url_for("student_dashboard"))

    if user.role == "parent":
        return redirect(url_for("parent_dashboard"))

    if user.role == "teacher":
        return redirect(url_for("teacher_dashboard"))

    session.clear()
    return redirect(url_for("login"))


# =========================================================
# STUDENT DASHBOARD
# =========================================================

@app.route("/student/dashboard")
@role_required("student")
def student_dashboard():
    user = current_user()
    profile = get_student_profile_for_user(user)

    if not profile:
        return "Student profile not found. Please contact the school.", 404

    report = profile_report_data(profile)

    return render_template(
        "dashboards/student_dashboard.html",
        user=user,
        profile=profile,
        scores=report["scores"],
        feedback=report["feedback"],
        attendance=report["attendance"],
        average=report["average"],
        demo_data=True
    )


# =========================================================
# PARENT DASHBOARD
# =========================================================

@app.route("/parent/dashboard")
@role_required("parent")
def parent_dashboard():
    user = current_user()

    links = (
        ParentStudentLink.query
        .filter_by(parent_id=user.id)
        .all()
    )

    children = []

    for link in links:
        report = profile_report_data(link.student)

        children.append({
            "profile": link.student,
            "scores": report["scores"],
            "feedback": report["feedback"],
            "attendance": report["attendance"],
            "average": report["average"]
        })

    return render_template(
        "dashboards/parent_dashboard.html",
        user=user,
        children=children,
        demo_data=True
    )


# =========================================================
# PARENT - LINK STUDENT
# =========================================================

@app.route("/api/parent/link-student", methods=["POST"])
@role_required("parent")
def parent_link_student():
    data = get_json_data()

    student_code = str(data.get("student_code", "")).strip().upper()
    link_code = str(data.get("link_code", "")).strip().upper()

    if not student_code or not link_code:
        return api_error("Enter the Student ID and linking code.")

    profile = SchoolStudentProfile.query.filter_by(
        student_code=student_code,
        link_code=link_code
    ).first()

    if not profile:
        return api_error("Student ID or linking code is incorrect.", 404)

    user = current_user()

    existing = ParentStudentLink.query.filter_by(
        parent_id=user.id,
        student_profile_id=profile.id
    ).first()

    if existing:
        return jsonify({
            "success": True,
            "message": "This student is already connected to your account."
        })

    db.session.add(
        ParentStudentLink(
            parent_id=user.id,
            student_profile_id=profile.id
        )
    )
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Student connected successfully."
    })


# =========================================================
# TEACHER DASHBOARD
# =========================================================

@app.route("/teacher/dashboard")
@role_required("teacher")
def teacher_dashboard():
    user = current_user()

    profiles = (
        SchoolStudentProfile.query
        .order_by(SchoolStudentProfile.class_name.asc())
        .all()
    )

    student_data = []

    for profile in profiles:
        report = profile_report_data(profile)

        student_data.append({
            "profile": profile,
            "scores": report["scores"],
            "feedback": report["feedback"],
            "attendance": report["attendance"],
            "average": report["average"]
        })

    return render_template(
        "dashboards/teacher_dashboard.html",
        user=user,
        students=student_data,
        demo_data=True
    )


# =========================================================
# TEACHER - CREATE STUDENT
# =========================================================

@app.route("/api/teacher/students", methods=["POST"])
@role_required("teacher")
def teacher_create_student():
    data = get_json_data()

    name = str(data.get("display_name", "")).strip()
    student_code = str(data.get("student_code", "")).strip().upper()
    class_name = str(data.get("class_name", "")).strip()
    section = str(data.get("section", "A")).strip().upper()
    group = str(data.get("class_group", "Both")).strip()

    if not name or not student_code or not class_name:
        return api_error("Student name, ID and class are required.")

    if (
        len(name) > 100
        or len(student_code) > 30
        or len(class_name) > 30
        or len(section) > 20
    ):
        return api_error("One or more fields are too long.")

    if group not in ["Both", "Primary", "Secondary"]:
        group = "Both"

    if SchoolStudentProfile.query.filter_by(
        student_code=student_code
    ).first():
        return api_error("This Student ID already exists.")

    if UserAccount.query.filter_by(
        username=student_code.lower()
    ).first():
        return api_error("An account with this Student ID already exists.")

    link_code = "LINK" + student_code[-6:]

    if SchoolStudentProfile.query.filter_by(link_code=link_code).first():
        link_code = "LINK" + str(int(datetime.utcnow().timestamp()))[-8:]

    brainboost_student = BrainBoostStudent(
        display_name=name,
        class_group=group
    )
    db.session.add(brainboost_student)
    db.session.flush()

    profile = SchoolStudentProfile(
        student_code=student_code,
        link_code=link_code,
        display_name=name,
        class_name=class_name,
        section=section,
        brainboost_student_id=brainboost_student.id
    )
    db.session.add(profile)

    student_account = UserAccount(
        username=student_code.lower(),
        role="student",
        display_name=name,
        is_active=True
    )
    student_account.set_password("Student@123")
    db.session.add(student_account)

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Student created successfully.",
        "student": {
            "student_code": student_code,
            "display_name": name,
            "class_name": class_name,
            "section": section,
            "link_code": link_code
        },
        "initial_password": "Student@123"
    })


# =========================================================
# TEACHER - RECORD ATTENDANCE
# =========================================================

@app.route("/api/teacher/attendance", methods=["POST"])
@role_required("teacher")
def teacher_record_attendance():
    data = get_json_data()

    student_code = str(data.get("student_code", "")).strip().upper()
    status = str(data.get("status", "")).strip().capitalize()
    remarks = str(data.get("remarks", "")).strip()

    if status not in ["Present", "Absent", "Late"]:
        return api_error("Attendance must be Present, Absent or Late.")

    profile = SchoolStudentProfile.query.filter_by(
        student_code=student_code
    ).first()

    if not profile:
        return api_error("Student not found.", 404)

    date_value = str(data.get("attendance_date", "")).strip()

    try:
        attendance_date = (
            datetime.strptime(date_value, "%Y-%m-%d").date()
            if date_value else date.today()
        )
    except ValueError:
        return api_error("Invalid attendance date. Use YYYY-MM-DD.")

    record = StudentAttendance.query.filter_by(
        student_profile_id=profile.id,
        attendance_date=attendance_date
    ).first()

    if record:
        record.status = status
        record.remarks = remarks
    else:
        record = StudentAttendance(
            student_profile_id=profile.id,
            attendance_date=attendance_date,
            status=status,
            remarks=remarks
        )
        db.session.add(record)

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Attendance saved successfully."
    })


# =========================================================
# TEACHER - ADD STUDENT SCORE
# =========================================================

@app.route("/api/teacher/score", methods=["POST"])
@role_required("teacher")
def teacher_add_score():
    data = get_json_data()

    student_code = str(data.get("student_code", "")).strip().upper()
    activity_name = str(data.get("activity_name", "")).strip()
    activity_type = str(data.get("activity_type", "assessment")).strip()
    feedback = str(data.get("feedback", "")).strip()

    try:
        score = float(data.get("score"))
        max_score = float(data.get("max_score"))
    except (TypeError, ValueError):
        return api_error("Enter a valid score and maximum score.")

    profile = SchoolStudentProfile.query.filter_by(
        student_code=student_code
    ).first()

    if not profile or not profile.brainboost_student_id:
        return api_error("Student profile not found.", 404)

    if not activity_name or max_score <= 0 or score < 0 or score > max_score:
        return api_error("Please check the activity and score values.")

    if len(activity_name) > 100 or len(activity_type) > 50 or len(feedback) > 500:
        return api_error("One or more fields are too long.")

    record = BrainBoostScore(
        student_id=profile.brainboost_student_id,
        activity_type=activity_type,
        activity_name=activity_name,
        score=score,
        max_score=max_score,
        feedback=feedback
    )

    db.session.add(record)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Student score saved successfully.",
        "score_id": record.id
    })


# =========================================================
# TEACHER - ADD FEEDBACK
# =========================================================

@app.route("/api/teacher/feedback", methods=["POST"])
@role_required("teacher")
def teacher_add_feedback():
    data = get_json_data()

    student_code = str(data.get("student_code", "")).strip().upper()
    category = str(data.get("category", "")).strip()
    message = str(data.get("message", "")).strip()

    try:
        rating = int(data.get("rating"))
    except (TypeError, ValueError):
        return api_error("Enter a valid feedback rating.")

    profile = SchoolStudentProfile.query.filter_by(
        student_code=student_code
    ).first()

    if not profile or not profile.brainboost_student_id:
        return api_error("Student profile not found.", 404)

    teacher = current_user()

    if not category or not message:
        return api_error("Feedback category and message are required.")

    if len(category) > 100 or len(message) > 1000:
        return api_error("Feedback information is too long.")

    if rating < 1 or rating > 5:
        return api_error("Rating must be between 1 and 5.")

    record = BrainBoostTeacherFeedback(
        student_id=profile.brainboost_student_id,
        teacher_name=teacher.display_name,
        category=category,
        rating=rating,
        message=message
    )

    db.session.add(record)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Teacher feedback saved successfully."
    })


# =========================================================
# EXISTING AI ASSISTANT
# =========================================================

def get_ai_response(question):
    q = question.lower().strip()

    if any(word in q for word in ["hello", "hi", "hey"]):
        return (
            "Hello! Welcome to IRA International School. "
            "How can I help you today?"
        )

    if "admission" in q:
        return (
            "Welcome! I can help you with an admission enquiry. "
            "Please submit your details through the admission "
            "enquiry form so the school team can follow up."
        )

    if any(word in q for word in ["activity", "activities"]):
        return (
            "Activities listed in our website include Abacus, Chess, "
            "Karate, Dance, Spoken English and Creative Arts. "
            "Please confirm availability with the school."
        )

    if "robot" in q:
        return (
            "Robotics introduces children to technology, building "
            "and problem-solving. It is listed as a proposed "
            "future-skills programme."
        )

    if "artificial intelligence" in q or " ai " in f" {q} ":
        return (
            "Artificial Intelligence helps computers perform tasks "
            "that normally require human intelligence. AI learning "
            "is a proposed future-skills programme."
        )

    if "future" in q or "entrepreneur" in q:
        return (
            "The proposed Future Skills Academy includes Robotics, "
            "Artificial Intelligence, Creative Thinking and "
            "Entrepreneurship. Availability requires school approval."
        )

    if "location" in q or "where" in q or "address" in q:
        return (
            "The school location listed in this demonstration is "
            "Hukumpeta, Rajahmundry. Please confirm the official "
            "address with the school."
        )

    if "parent" in q or "teacher" in q or "progress" in q:
        return (
            "The proposed Parent Connect experience is designed "
            "to support parent communication, teacher feedback "
            "and student progress updates."
        )

    if "about" in q or "school" in q:
        return (
            "IRA FUTUREMIND AI is a school website concept focused "
            "on academics, activities, future skills and holistic "
            "student growth."
        )

    return (
        "Thank you for your question! I can help with school "
        "information, admissions, activities and future skills. "
        "For information that is not verified here, please "
        "contact the school team."
    )


@app.route("/api/assistant", methods=["POST"])
def assistant():
    data = get_json_data()
    question = str(data.get("message", "")).strip()

    if not question:
        return jsonify({
            "success": False,
            "reply": "Please enter your question."
        }), 400

    if len(question) > 1000:
        return jsonify({
            "success": False,
            "reply": "Your question is too long."
        }), 400

    return jsonify({
        "success": True,
        "reply": get_ai_response(question)
    })


# =========================================================
# EXISTING ADMISSION ENQUIRY
# =========================================================

@app.route("/api/enquiry", methods=["POST"])
def submit_enquiry():
    data = get_json_data()

    parent_name = str(data.get("parent_name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    class_name = str(data.get("class_name", "")).strip()
    message = str(data.get("message", "")).strip()

    if not parent_name or not phone or not class_name:
        return api_error("Please complete all required fields.")

    if len(parent_name) > 100 or len(phone) > 20:
        return api_error("Please check your details.")

    if len(class_name) > 50 or len(message) > 1000:
        return api_error("Some entered information is too long.")

    enquiry = AdmissionEnquiry(
        parent_name=parent_name,
        phone=phone,
        class_name=class_name,
        message=message
    )

    db.session.add(enquiry)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": (
            "Your enquiry has been recorded. "
            "The school team can follow up."
        )
    })


# =========================================================
# EXISTING BRAINBOOST - STUDENT REGISTRATION
# =========================================================

@app.route("/api/brainboost/student", methods=["POST"])
def brainboost_create_student():
    data = get_json_data()

    name = str(
        data.get("display_name") or data.get("name") or ""
    ).strip()

    group = str(data.get("class_group", "Both")).strip()

    if not name or len(name) > 100:
        return api_error("Please enter a valid student name.")

    if group not in ["Both", "Primary", "Secondary"]:
        group = "Both"

    student = BrainBoostStudent(
        display_name=name,
        class_group=group
    )

    db.session.add(student)
    db.session.commit()

    return jsonify({
        "success": True,
        "student_id": student.id,
        "student": {
            "id": student.id,
            "display_name": student.display_name,
            "class_group": student.class_group
        },
        "message": "Student profile created successfully."
    })


# =========================================================
# EXISTING BRAINBOOST - QUESTIONS
# =========================================================

@app.route("/api/brainboost/questions", methods=["GET"])
def brainboost_get_questions():
    subject = request.args.get("subject", "Mathematics")
    level = request.args.get("level", "easy").lower()

    if subject not in BRAINBOOST_QUESTIONS:
        return api_error("Invalid subject.")

    if level not in ["easy", "medium", "hard"]:
        return api_error("Invalid difficulty level.")

    questions = BRAINBOOST_QUESTIONS[subject][level]

    # Demo frontend currently receives answer indices.
    return jsonify({
        "success": True,
        "subject": subject,
        "level": level,
        "questions": [
            {
                "question": item["question"],
                "options": item["options"],
                "answer": item["answer"]
            }
            for item in questions
        ]
    })


# =========================================================
# EXISTING BRAINBOOST - SAVE SCORE
# =========================================================

@app.route("/api/brainboost/score", methods=["POST"])
def brainboost_save_score():
    data = get_json_data()

    try:
        student_id = int(data.get("student_id"))
        score = float(data.get("score"))
        max_score = float(data.get("max_score"))
    except (TypeError, ValueError):
        return api_error("Invalid student ID or score.")

    student = db.session.get(BrainBoostStudent, student_id)

    if not student:
        return api_error("Student not found.", 404)

    activity_type = str(data.get("activity_type", "general")).strip()
    activity_name = str(data.get("activity_name", "Learning Activity")).strip()
    feedback = str(data.get("feedback", "")).strip()

    if not activity_type or not activity_name:
        return api_error("Activity details are required.")

    if (
        len(activity_type) > 50
        or len(activity_name) > 100
        or len(feedback) > 500
    ):
        return api_error("Activity information is too long.")

    if max_score <= 0 or score < 0 or score > max_score:
        return api_error("Please provide a valid score.")

    record = BrainBoostScore(
        student_id=student_id,
        activity_type=activity_type,
        activity_name=activity_name,
        score=score,
        max_score=max_score,
        feedback=feedback
    )

    db.session.add(record)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Score saved successfully.",
        "score_id": record.id
    })


# =========================================================
# EXISTING BRAINBOOST - PROGRESS REPORT
# =========================================================

@app.route("/api/brainboost/report/<int:student_id>", methods=["GET"])
def brainboost_student_report(student_id):
    student = db.session.get(BrainBoostStudent, student_id)

    if not student:
        return api_error("Student not found.", 404)

    scores = (
        BrainBoostScore.query
        .filter_by(student_id=student_id)
        .order_by(BrainBoostScore.created_at.desc())
        .all()
    )

    feedback_items = (
        BrainBoostTeacherFeedback.query
        .filter_by(student_id=student_id)
        .order_by(BrainBoostTeacherFeedback.created_at.desc())
        .all()
    )

    return jsonify({
        "success": True,
        "student": {
            "id": student.id,
            "display_name": student.display_name,
            "class_group": student.class_group
        },
        "scores": [
            {
                "id": item.id,
                "activity_type": item.activity_type,
                "activity_name": item.activity_name,
                "score": item.score,
                "max_score": item.max_score,
                "feedback": item.feedback,
                "created_at": item.created_at.isoformat()
            }
            for item in scores
        ],
        "feedback": [
            {
                "teacher_name": item.teacher_name,
                "category": item.category,
                "rating": item.rating,
                "message": item.message,
                "created_at": item.created_at.isoformat()
            }
            for item in feedback_items
        ]
    })


# =========================================================
# EXISTING BRAINBOOST - TEACHER FEEDBACK
# =========================================================

@app.route("/api/brainboost/feedback", methods=["POST"])
def brainboost_submit_feedback():
    data = get_json_data()

    try:
        student_id = int(data.get("student_id"))
        rating = int(data.get("rating"))
    except (TypeError, ValueError):
        return api_error("Invalid student ID or rating.")

    student = db.session.get(BrainBoostStudent, student_id)

    if not student:
        return api_error("Student not found.", 404)

    teacher_name = str(data.get("teacher_name", "")).strip()
    category = str(data.get("category", "")).strip()
    message = str(data.get("message", "")).strip()

    if not teacher_name or not category or not message:
        return api_error("Please complete all feedback fields.")

    if (
        len(teacher_name) > 100
        or len(category) > 100
        or len(message) > 1000
    ):
        return api_error("Feedback information is too long.")

    if rating < 1 or rating > 5:
        return api_error("Rating must be between 1 and 5.")

    feedback = BrainBoostTeacherFeedback(
        student_id=student_id,
        teacher_name=teacher_name,
        category=category,
        rating=rating,
        message=message
    )

    db.session.add(feedback)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Teacher feedback submitted successfully."
    })


# =========================================================
# EXISTING BRAINBOOST - SPEAKING PRACTICE EVALUATION
# =========================================================

@app.route("/api/brainboost/speaking-evaluate", methods=["POST"])
def brainboost_speaking_evaluate():
    data = get_json_data()

    try:
        student_id = int(data.get("student_id"))
    except (TypeError, ValueError):
        return api_error("Invalid student ID.")

    student = db.session.get(BrainBoostStudent, student_id)

    if not student:
        return api_error("Student not found.", 404)

    transcript = str(data.get("transcript", "")).strip()
    topic = str(data.get("topic", "Speaking Practice")).strip()

    if not transcript:
        return api_error("Please provide your speaking transcript.")

    if len(transcript) > 5000:
        return api_error("Transcript is too long.")

    words = transcript.split()
    word_count = len(words)

    unique_words = len(
        set(word.lower().strip(".,!?;:") for word in words)
    )

    sentences = [
        part
        for part in transcript.replace("!", ".").replace("?", ".").split(".")
        if part.strip()
    ]

    length_score = min(40, word_count * 2)

    vocabulary_score = min(
        30,
        round((unique_words / max(word_count, 1)) * 30)
    )

    sentence_score = min(20, len(sentences) * 5)

    completion_score = 10 if transcript[-1:] in ".!?" else 5

    total_score = min(
        100,
        length_score + vocabulary_score
        + sentence_score + completion_score
    )

    suggestions = []

    if word_count < 20:
        suggestions.append(
            "Try speaking in longer and more complete sentences."
        )

    if unique_words < 10:
        suggestions.append(
            "Practise using a wider range of vocabulary."
        )

    if len(sentences) < 3:
        suggestions.append(
            "Organise your thoughts into at least three sentences."
        )

    if not suggestions:
        suggestions.append(
            "Good effort! Continue practising with new topics."
        )

    return jsonify({
        "success": True,
        "score": total_score,
        "word_count": word_count,
        "breakdown": {
            "length": length_score,
            "vocabulary": vocabulary_score,
            "sentence_structure": sentence_score,
            "completion": completion_score
        },
        "suggestions": suggestions,
        "notice": (
            "This is an automated estimate based on the text transcript. "
            "It does not measure pronunciation, accent or actual speaking fluency."
        )
    })


# =========================================================
# DATABASE INITIALISATION
# =========================================================

with app.app_context():
    db.create_all()
    initialise_demo_data()


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)