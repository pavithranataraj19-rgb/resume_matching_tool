from flask import Flask, render_template, request
import pdfplumber
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf", "txt"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

SKILLS = [
    "python",
    "java",
    "javascript",
    "typescript",
    "c",
    "c++",
    "c#",
    "html",
    "css",
    "react",
    "angular",
    "vue",
    "node.js",
    "nodejs",
    "flask",
    "django",
    "spring boot",
    "php",
    "sql",
    "mysql",
    "postgresql",
    "mongodb",
    "oracle",
    "firebase",
    "git",
    "github",
    "gitlab",
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "google cloud",
    "rest api",
    "restful api",
    "api",
    "machine learning",
    "deep learning",
    "artificial intelligence",
    "data science",
    "data analysis",
    "tensorflow",
    "pytorch",
    "scikit-learn",
    "pandas",
    "numpy",
    "matplotlib",
    "power bi",
    "tableau",
    "excel",
    "figma",
    "ui/ux",
    "cybersecurity",
    "networking",
    "linux",
    "operating systems",
    "data structures",
    "algorithms",
    "cloud computing",
    "spring",
    "bootstrap",
    "tailwind",
    "next.js",
    "express.js",
    "express",
    "fastapi"
]


# --------------------------------------------------
# CHECK FILE
# --------------------------------------------------

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# --------------------------------------------------
# EXTRACT PDF TEXT
# --------------------------------------------------

def extract_pdf_text(filepath):
    text = ""

    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()

                if page_text:
                    text += page_text + "\n"

    except Exception as e:
        print("PDF extraction error:", e)

    return text


# --------------------------------------------------
# EXTRACT TXT TEXT
# --------------------------------------------------

def extract_txt_text(filepath):
    try:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as file:
            return file.read()
    except Exception as e:
        print("TXT extraction error:", e)
        return ""


# --------------------------------------------------
# NORMALIZE TEXT
# --------------------------------------------------

def normalize_text(text):
    text = text.lower()

    # Normalize some common technology variations
    replacements = {
        "node js": "node.js",
        "nodejs": "node.js",
        "reactjs": "react",
        "react js": "react",
        "nextjs": "next.js",
        "next js": "next.js",
        "expressjs": "express.js",
        "express js": "express.js",
        "restful": "rest api",
        "restful api": "rest api",
        "machine-learning": "machine learning",
        "deep-learning": "deep learning",
        "artificial-intelligence": "artificial intelligence",
        "scikit learn": "scikit-learn"
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return text


# --------------------------------------------------
# FIND SKILLS
# --------------------------------------------------

def extract_skills(text):
    text = normalize_text(text)

    found_skills = []

    for skill in SKILLS:
        # Escape skill because some contain characters like +, ., /
        pattern = r"(?<![a-zA-Z0-9])" + re.escape(skill) + r"(?![a-zA-Z0-9])"

        if re.search(pattern, text):
            display_skill = skill.title()

            # Better display formatting
            special_names = {
                "C++": "C++",
                "C#": "C#",
                "Ui/Ux": "UI/UX",
                "Node.Js": "Node.js",
                "Next.Js": "Next.js",
                "Express.Js": "Express.js",
                "Spring Boot": "Spring Boot",
                "Power Bi": "Power BI",
                "Scikit-Learn": "Scikit-learn"
            }

            display_skill = special_names.get(display_skill, display_skill)

            if display_skill not in found_skills:
                found_skills.append(display_skill)

    return found_skills


# --------------------------------------------------
# CALCULATE TEXT SIMILARITY
# --------------------------------------------------

def calculate_similarity(resume_text, job_description):
    resume_text = normalize_text(resume_text)
    job_description = normalize_text(job_description)

    if not resume_text.strip() or not job_description.strip():
        return 0

    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2)
        )

        vectors = vectorizer.fit_transform(
            [resume_text, job_description]
        )

        similarity = cosine_similarity(
            vectors[0:1],
            vectors[1:2]
        )[0][0]

        return round(similarity * 100, 2)

    except Exception as e:
        print("Similarity error:", e)
        return 0


# --------------------------------------------------
# CALCULATE FINAL SCORE
# --------------------------------------------------

def calculate_final_score(similarity_score, resume_skills, job_skills):
    if not job_skills:
        return round(similarity_score)

    matching_skills = [
        skill for skill in job_skills
        if skill.lower() in [s.lower() for s in resume_skills]
    ]

    skill_score = (
        len(matching_skills) / len(job_skills)
    ) * 100

    # 60% skill matching + 40% text similarity
    final_score = (
        skill_score * 0.60
        + similarity_score * 0.40
    )

    return round(min(final_score, 100), 2)


# --------------------------------------------------
# GENERATE SUGGESTIONS
# --------------------------------------------------

def generate_suggestions(missing_skills, score):

    suggestions = []

    if missing_skills:
        suggestions.append(
            "Consider adding relevant missing skills if you genuinely have experience with them."
        )

        if len(missing_skills) <= 3:
            suggestions.append(
                "Focus on gaining or demonstrating the missing technical skills."
            )
        else:
            suggestions.append(
                "The job requires several skills that are not visible in the resume. "
                "Consider tailoring your resume to the job description."
            )

    if score < 50:
        suggestions.append(
            "Your resume has a relatively low match. Consider tailoring your skills, "
            "projects, and experience to the job requirements."
        )

    elif score < 75:
        suggestions.append(
            "Your resume has a moderate match. Highlight your most relevant projects "
            "and technical experience."
        )

    else:
        suggestions.append(
            "Your resume has a strong match. Keep the most relevant skills and projects "
            "easy to find."
        )

    suggestions.append(
        "Use specific technologies and measurable achievements where applicable."
    )

    return suggestions


# --------------------------------------------------
# HOME
# --------------------------------------------------

@app.route("/", methods=["GET"])
def home():
    return render_template(
        "index.html",
        result=None
    )


# --------------------------------------------------
# ANALYZE RESUME
# --------------------------------------------------

@app.route("/analyze", methods=["POST"])
def analyze():

    resume_file = request.files.get("resume")
    job_description = request.form.get("job_description", "").strip()

    # Validate resume
    if not resume_file or resume_file.filename == "":
        return render_template(
            "index.html",
            error="Please upload your resume PDF.",
            result=None
        )

    if not allowed_file(resume_file.filename):
        return render_template(
            "index.html",
            error="Only PDF or TXT files are supported.",
            result=None
        )

    # Validate job description
    if not job_description:
        return render_template(
            "index.html",
            error="Please enter the job description.",
            result=None
        )

    filename = resume_file.filename
    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    try:
        resume_file.save(filepath)

        # Extract resume text
        extension = filename.rsplit(".", 1)[1].lower()

        if extension == "pdf":
            resume_text = extract_pdf_text(filepath)
        else:
            resume_text = extract_txt_text(filepath)

        if not resume_text.strip():
            return render_template(
                "index.html",
                error=(
                    "Could not extract text from the resume. "
                    "If your PDF is scanned/image-based, use a text-based PDF."
                ),
                result=None
            )

        # Extract skills
        resume_skills = extract_skills(resume_text)
        job_skills = extract_skills(job_description)

        # Matching skills
        resume_skill_lower = [
            skill.lower() for skill in resume_skills
        ]

        matching_skills = []

        for skill in job_skills:
            if skill.lower() in resume_skill_lower:
                matching_skills.append(skill)

        # Missing skills
        missing_skills = [
            skill for skill in job_skills
            if skill.lower() not in resume_skill_lower
        ]

        # Similarity
        similarity_score = calculate_similarity(
            resume_text,
            job_description
        )

        # Final score
        final_score = calculate_final_score(
            similarity_score,
            resume_skills,
            job_skills
        )

        # Suggestions
        suggestions = generate_suggestions(
            missing_skills,
            final_score
        )

        result = {
            "score": final_score,
            "similarity_score": similarity_score,
            "resume_skills": resume_skills,
            "job_skills": job_skills,
            "matching_skills": matching_skills,
            "missing_skills": missing_skills,
            "suggestions": suggestions,
            "resume_filename": filename
        }

        return render_template(
            "index.html",
            result=result,
            error=None
        )

    except Exception as e:

        print("Application error:", e)

        return render_template(
            "index.html",
            error="Something went wrong while analyzing the resume.",
            result=None
        )

    finally:
        # Remove uploaded file after analysis
        if os.path.exists(filepath):
            try:
                os.remove(filepath)
            except Exception:
                pass


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)