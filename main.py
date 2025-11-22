import os
import django
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from datetime import datetime

# -------------------------------------------------
# Django setup (unchanged)
# -------------------------------------------------
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ats_project.settings")
django.setup()
from ats_app.models import ATSCheck

# -------------------------------------------------
# PDF / DOCX helpers (unchanged)
# -------------------------------------------------
import PyPDF2
import docx

# -------------------------------------------------
# Core logic (unchanged)
# -------------------------------------------------
def read_resume_file(file_path):
    ext = os.path.splitext(file_path)[1].lower()
    text = ""
    try:
        if ext == ".txt":
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
        elif ext == ".pdf":
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
        elif ext == ".docx":
            doc = docx.Document(file_path)
            for para in doc.paragraphs:
                text += para.text + "\n"
        else:
            messagebox.showerror("File Error", "Unsupported file type!")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to read file: {e}")
    return text


def calculate_ats_score(resume_text, job_description):
    resume_words = set(resume_text.lower().split())
    jd_words = set(job_description.lower().split())
    if not jd_words:
        return 0
    matched = resume_words.intersection(jd_words)
    score = int(len(matched) / len(jd_words) * 100)
    return score


def generate_feedback(score):
    if score > 80:
        return "Excellent match!"
    elif score > 50:
        return "Good match, but needs improvement."
    else:
        return "Poor match. Consider adding relevant keywords."


# -------------------------------------------------
# GUI – modern & attractive
# -------------------------------------------------
class ATSCheckerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ATS Score Checker")
        self.geometry("720x720")
        self.configure(padx=20, pady=20)
        self.style = ttk.Style(self)

        # ---- Theme (use a modern built-in theme) ----
        self.style.theme_use('clam')          # clam, alt, default, classic
        self.configure(bg="#f0f4f8")          # light background

        # ---- Custom colours ----
        self.colors = {
            "bg": "#f0f4f8",
            "frame": "#ffffff",
            "accent": "#4a90e2",
            "success": "#50c878",
            "warning": "#f39c12",
            "danger": "#e74c3c",
            "text": "#2c3e50"
        }

        self._build_ui()

    # -------------------------------------------------
    def _build_ui(self):
        # ----- Header -------------------------------------------------
        header = ttk.Label(
            self,
            text="ATS Score Checker",
            font=("Helvetica", 22, "bold"),
            foreground=self.colors["accent"],
            background=self.colors["bg"]
        )
        header.pack(pady=(0, 15))

        # ----- Resume Section -----------------------------------------
        resume_frame = ttk.LabelFrame(self, text="Resume", padding=10)
        resume_frame.pack(fill="both", expand=True, pady=(0, 10))

        self.resume_input = scrolledtext.ScrolledText(
            resume_frame,
            height=9,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            relief="flat",
            bd=0,
            highlightthickness=2,
            highlightcolor=self.colors["accent"]
        )
        self.resume_input.pack(fill="both", expand=True, pady=(0, 5))

        upload_btn = ttk.Button(
            resume_frame,
            text="Upload Resume (TXT / PDF / DOCX)",
            style="Accent.TButton",
            command=self.upload_resume
        )
        upload_btn.pack(pady=(0, 5))

        # ----- Job Description Section ---------------------------------
        jd_frame = ttk.LabelFrame(self, text="Job Description", padding=10)
        jd_frame.pack(fill="both", expand=True, pady=(0, 10))

        self.jd_input = scrolledtext.ScrolledText(
            jd_frame,
            height=9,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            relief="flat",
            bd=0,
            highlightthickness=2,
            highlightcolor=self.colors["accent"]
        )
        self.jd_input.pack(fill="both", expand=True, pady=(0, 5))

        # ----- Action Buttons -----------------------------------------
        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=10)

        self.check_btn = ttk.Button(
            btn_frame,
            text="Check ATS Score",
            style="Accent.TButton",
            command=self.check_ats_score
        )
        self.check_btn.grid(row=0, column=0, padx=5)

        # ----- Result Area --------------------------------------------
        result_frame = ttk.LabelFrame(self, text="Result", padding=12)
        result_frame.pack(fill="x", pady=(10, 0))

        self.result_label = ttk.Label(
            result_frame,
            text="",
            font=("Helvetica", 12),
            anchor="center",
            justify="center"
        )
        self.result_label.pack(fill="x")

        # ----- Custom Styles -------------------------------------------
        self.style.configure("Accent.TButton", foreground="white", background=self.colors["accent"])
        self.style.map(
            "Accent.TButton",
            background=[("active", "#357ab8")],
            foreground=[("active", "white")]
        )
        self.style.configure("TLabelFrame", background=self.colors["frame"])
        self.style.configure("TLabelFrame.Label", font=("Helvetica", 11, "bold"), foreground=self.colors["text"])

    # -------------------------------------------------
    def upload_resume(self):
        path = filedialog.askopenfilename(
            filetypes=[("All Supported", "*.txt *.pdf *.docx"),
                       ("Text", "*.txt"), ("PDF", "*.pdf"), ("Word", "*.docx")]
        )
        if path:
            txt = read_resume_file(path)
            self.resume_input.delete("1.0", tk.END)
            self.resume_input.insert(tk.END, txt)

    # -------------------------------------------------
    def check_ats_score(self):
        resume_text = self.resume_input.get("1.0", tk.END).strip()
        job_desc_text = self.jd_input.get("1.0", tk.END).strip()

        if not resume_text or not job_desc_text:
            messagebox.showwarning("Missing Input", "Please provide both a resume and a job description.")
            return

        score = calculate_ats_score(resume_text, job_desc_text)
        feedback = generate_feedback(score)

        # Save to DB
        ATSCheck(
            resume_text=resume_text,
            job_description=job_desc_text,
            score=score,
            feedback=feedback
        ).save()

        # Colour-code result
        if score > 80:
            colour = self.colors["success"]
        elif score > 50:
            colour = self.colors["warning"]
        else:
            colour = self.colors["danger"]

        self.result_label.configure(
            text=f"ATS Score: {score}%  |  {feedback}",
            foreground=colour
        )


# -------------------------------------------------
if __name__ == "__main__":
    app = ATSCheckerApp()
    app.mainloop()