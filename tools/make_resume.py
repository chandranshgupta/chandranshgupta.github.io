"""Har hiring role ke liye ek-page LaTeX resume banata hai. Zaroorat: pdflatex (MiKTeX/TeX Live).

python tools/make_resume.py            public PDFs -> assets/resume/ (phone aur NDA detail ke bina)
python tools/make_resume.py --private  seedha bhejne wale PDFs -> docs/resume/ (git-ignored)
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCAL = os.path.join(ROOT, "docs", "resume")          # logos aur private.json, git me nahi jaate

SUMMARY_TAIL = (r" Grand Winner, HackSecure'26 (1,000+ registrations); 1st place, MLH ZeroDayOSS 2026; "
                r"3rd place, internal Smart India Hackathon; Finalist, Google Cloud Agentic AI Day. Actively researching AI.")

PROJECTS = {
    "emu": (r"Sarvadrishti Emu", "Rust, WHPX, Android", r"Open-source", [
        r"Android emulator for Windows written in Rust on the Windows Hypervisor Platform, built for app and malware analysis: packet capture, memory dumps, root and a writable system.",
        r"Each app runs in its own window; one-click setup with every download pinned and checksummed. Apache-2.0."]),
    "sarva": (r"Sarvadrishti", "Python, Frida, Docker, LLM", "", [
        r"Static and dynamic Android malware analysis: rules decide the verdict, AI explains it with schema checks; isolated tool containers and chain-of-custody reports."]),
    "anvi": (r"ANVI", "Python, FastAPI, SQLite", "", [
        r"Local investigation workbench for OSINT, call records and money trails, with an agent that uses the same tools the user clicks; hash-chained audit log and PII masking before any AI provider."]),
    "mind": (r"DataMind", "Gemma, Snowflake, Streamlit", r"1st place, MLH ZeroDayOSS 2026", [
        r"Natural-language analyst over Snowflake: one validated read-only query per question, and explanations are rejected if a number is not in the returned rows."]),
    "stealth": (r"Stealth Chat", "Flutter, Node.js, X25519, AES-GCM", r"Grand Winner, HackSecure'26", [
        r"Co-built a zero-trust messaging prototype: end-to-end encryption, timed message destruction and a stateless relay that stores no messages or keys."]),
    "lab": (r"SensorLab", "Rust, Android, 3D", r"Open-source", [
        r"Turns a PC or phone into a sensor kit for Arduino UNO Q over one USB cable, with a 3D twin; one Rust hub serves the Windows and Android apps."]),
    "dvr": (r"DVR Forensics", "Rust, Python, ONNX", r"3rd place, internal SIH", [
        r"Surveillance-video forensics prototype with a hash-chained custody ledger, Dahua recording parsing and a PDF report."]),
}

SKILLS = {
    "sec": ("Security \\& Forensics", r"Android static and dynamic analysis (Frida, JADX, Apktool, Androguard, MobSF), OSINT, applied cryptography (AES-GCM, X25519), network security, secure system design, IAM (RBAC, ABAC)"),
    "ai": ("AI \\& Data", r"PyTorch, TensorFlow, Hugging Face, NLP, RAG, LLMOps, prompt engineering, NumPy, Pandas, n8n"),
    "back": ("Backend \\& Systems", r"Python (asyncio, multiprocessing), Rust, FastAPI, Node.js, Docker, SQLite, WebSockets, REST, Git, Linux, OCI fundamentals"),
    "lang": ("Languages \\& Mobile", r"Python, Rust, C, C++, Dart, Flutter"),
    "pro": ("Professional", r"Team leadership, technical and business communication, business process analysis"),
}

ROLES = [
    {"slug": "cybersecurity", "label": "Cybersecurity and forensics",
     "summary": r"Cybersecurity engineering student (B.Tech--M.Tech, NFSU Dharwad) with a Major in AI from IIT Ropar, building Android malware analysis, digital forensics and OSINT tooling in Rust and Python. Led an 8-intern unit at India's I4C.",
     "skills": ["sec", "back", "ai", "lang", "pro"], "projects": ["emu", "sarva", "anvi", "stealth", "dvr"]},
    {"slug": "ai-ml", "label": "AI and machine learning",
     "summary": r"AI and cybersecurity engineering student: Major in AI from IIT Ropar and B.Tech--M.Tech at NFSU Dharwad. Builds LLM systems that are checked before they are trusted: validated queries, grounded explanations and schema-checked reports.",
     "skills": ["ai", "back", "sec", "lang", "pro"], "projects": ["mind", "sarva", "anvi", "emu", "lab"]},
    {"slug": "forward-deployed", "label": "Forward-deployed engineering",
     "summary": r"Engineer who takes a user's problem to a working tool: system design, backend, interface and security. Led an 8-intern unit at India's I4C. Major in AI from IIT Ropar; B.Tech--M.Tech in Cybersecurity at NFSU Dharwad.",
     "skills": ["back", "ai", "sec", "lang", "pro"], "projects": ["anvi", "mind", "sarva", "lab", "emu"]},
    {"slug": "product", "label": "Product building",
     "summary": r"Builds products end to end, from idea to a release people can download, with AI and security engineering underneath. Major in AI from IIT Ropar; B.Tech--M.Tech in Cybersecurity at NFSU Dharwad.",
     "skills": ["back", "lang", "ai", "sec", "pro"], "projects": ["emu", "lab", "mind", "stealth", "anvi"]},
]


def pdf_name(slug):
    return "Chandransh-Gupta-%s.pdf" % slug


def items(lines):
    return "\\begin{itemize}\n%s\n\\end{itemize}" % "\n".join("\\item " + x for x in lines)


def head(title, right=""):
    return "\\noindent\\textbf{%s}%s\\par" % (title, " \\hfill " + right if right else "")


def section(name, body):
    return "\\customsection{%s}\n%s\n" % (name, body)


def tex(role, private):
    phone = ""
    i4c = [r"\textbf{Team Lead} of an 8-member intern unit working on cybersecurity and digital-forensics systems. \textit{Details withheld under NDA.}"]
    if private:
        phone = "\\faPhone\\ %s \\quad " % private["phone"]
        i4c = private["i4c"]
    projects = []
    for key in role["projects"][:3 if private else None]:
        name, stack, badge, bullets = PROJECTS[key]
        title = "%s} {\\normalfont\\textit{(%s)}} \\textbf{%s" % (name, stack, "| " + badge if badge else "")
        projects.append(head(title) + "\n" + items(bullets))
    skills = "\\\\\n".join("\\textbf{%s:} %s" % SKILLS[k] for k in role["skills"])
    return PREAMBLE + r"""
\begin{document}
\begin{minipage}{0.11\textwidth}\includegraphics[width=1.7cm]{iit.png}\end{minipage}\hfill
\begin{minipage}{0.74\textwidth}\centering
{\fontsize{15}{18}\selectfont\textbf{Chandransh Gupta}}\par
\textbf{B.Tech--M.Tech Cybersecurity, National Forensic Sciences University}\par
\textbf{Major in AI, Indian Institute of Technology Ropar}
\end{minipage}\hfill
\begin{minipage}{0.11\textwidth}\raggedleft\includegraphics[width=1.7cm]{nfsu.png}\end{minipage}
\par\vspace{0.5em}
{\footnotesize\centering """ + phone + r"""\faEnvelope\ \href{mailto:chandransh.gupta@outlook.com}{chandransh.gupta@outlook.com} \quad
\faGithub\ \href{https://github.com/chandranshgupta}{chandranshgupta} \quad
\faLinkedin\ \href{https://www.linkedin.com/in/chandransh-gupta/}{chandransh-gupta} \quad
\faGlobe\ \href{https://chandranshgupta.github.io}{chandranshgupta.github.io}\par}
\small
""" + section("SUMMARY", role["summary"] + SUMMARY_TAIL) + section("EDUCATION", r"""\begin{tabularx}{\textwidth}{@{}l X X r@{}}
2024--2029 & B.Tech--M.Tech, CSE (Cybersecurity) & NFSU Dharwad & CGPA 8.606 / 10\\
2024--2026 & Major in Artificial Intelligence & IIT Ropar & Completed\\
2011--2023 & Senior Secondary & Kendriya Vidyalaya CMM, Jabalpur & Completed\\
\end{tabularx}""") + section("EXPERIENCE", "\n".join([
        head("Cybersecurity Intern, NCIRC, Indian Cyber Crime Coordination Centre (I4C), MHA", "Jun 2026 -- Jul 2026"), items(i4c),
        head("Junior Cyber Analyst, Shreshta IT Technologies", "May 2026 -- Aug 2026"),
        items([r"Checked client websites for phishing indicators, wallet-ID exposure and privacy-policy mismatches, and benchmarked their threat posture."]),
        head("Cybersecurity Analyst job simulation, Tata Group (Forage)", "Jun 2025"),
        items([r"Drafted RBAC and ABAC access policies for a simulated IAM consulting engagement."]),
    ])) + section("PROJECTS", "\n".join(projects)) + section("SKILLS", skills) + section("ACHIEVEMENTS AND CERTIFICATIONS", items([
        r"\textbf{Grand Winner}, HackSecure'26, NIT Hamirpur (Mar 2026). \textbf{1st place}, MLH ZeroDayOSS, IIIT Dharwad (Oct 2026).",
        r"\textbf{3rd place}, internal Smart India Hackathon, NFSU Dharwad, with DVR Forensics (2026). \textbf{Finalist}, Google Cloud Agentic AI Day (2025): led Bengaluru Pulse, an agentic civic-alert pipeline, among 9,100+ ideas.",
        r"Oracle Cloud Infrastructure Foundations Associate; Gemini Certified University Student; Embedded Systems with Arduino (2025). Android Malware Analysis and Network Security, MNIT Jaipur (2026). Anthropic: Model Context Protocol, Claude API, Claude Code (2026).",
    ])) + section("RESEARCH AND LEADERSHIP", items([
        r"\textbf{Actively researching AI.} Incoming research on adversarial text detection in short sentences under Dr. Avinash Pandey, NFSU.",
        r"Co-authored a preprint on the security of DPS quantum key distribution, under Dr. Vishal Sharma.",
        r"Ran a live forensic demo of a banking trojan for faculty and investigating police officers (Nov 2026).",
        r"Club Head, AIML and Coding Club; Training and Placement Committee (5+ technical seminars); Event Committee (10+ events), NFSU.",
    ])) + "\\end{document}\n"


PREAMBLE = r"""\documentclass[10pt,a4paper]{article}
\usepackage[margin=0.35in]{geometry}
\usepackage[T1]{fontenc}
\usepackage{enumitem,hyperref,fontawesome5,xcolor,tabularx,graphicx,helvet}
\renewcommand{\familydefault}{\sfdefault}
\definecolor{sectionblue}{RGB}{220,230,242}
\definecolor{linkblue}{RGB}{29,68,181}
\hypersetup{colorlinks=true,urlcolor=linkblue,pdfauthor={Chandransh Gupta},pdftitle={Chandransh Gupta, resume}}
\input{glyphtounicode}
\pdfgentounicode=1
\newcommand{\customsection}[1]{\par\vspace{0.45em}\noindent\colorbox{sectionblue}{\parbox{\dimexpr\textwidth-2\fboxsep}{\centering\textbf{\fontsize{10.5}{13}\selectfont #1}}}\par\vspace{0.3em}}
\setlist[itemize]{topsep=1pt,itemsep=0.1em,parsep=0pt,partopsep=0pt,leftmargin=1.2em}
\setlength{\parindent}{0pt}
\pagestyle{empty}
"""


def build(role, out_dir, private):
    with tempfile.TemporaryDirectory() as work:
        for logo in ("iit.png", "nfsu.png"):
            shutil.copy(os.path.join(LOCAL, logo), work)
        with open(os.path.join(work, "cv.tex"), "w", encoding="utf8") as f:
            f.write(tex(role, private))
        run = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "cv.tex"],
                             cwd=work, capture_output=True, text=True, errors="replace")
        pages = re.search(r"Output written on cv\.pdf \((\d+) page", run.stdout.replace("\n", ""))
        if run.returncode or not pages:
            raise SystemExit(run.stdout[-2000:])
        os.makedirs(out_dir, exist_ok=True)
        shutil.copy(os.path.join(work, "cv.pdf"), os.path.join(out_dir, pdf_name(role["slug"])))
        return int(pages.group(1))


def main():
    private = None
    out_dir = os.path.join(ROOT, "assets", "resume")
    if "--private" in sys.argv:
        with open(os.path.join(LOCAL, "private.json"), encoding="utf8") as f:
            private = json.load(f)
        out_dir = LOCAL
    for role in ROLES:
        print(role["slug"], "pages:", build(role, out_dir, private))


if __name__ == "__main__":
    main()
