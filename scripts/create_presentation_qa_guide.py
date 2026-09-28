from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


OUT = r"G:\ContractIQ\docs\LegalLens_Presentation_QA_Guide.docx"
BLUE = "123A63"
LIGHT_BLUE = "EAF3FB"
LIGHT_GRAY = "F2F4F7"
MID_GRAY = "D9D9D9"
BLACK = RGBColor(0, 0, 0)


def shade(cell, color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    tc_pr.append(shd)


def set_cell_border(cell, color=MID_GRAY):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.first_child_found_in("w:tcBorders")
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "6")
        element.set(qn("w:color"), color)


def set_cell_margins(cell, top=110, start=120, bottom=110, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for side, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{side}"))
        if node is None:
            node = OxmlElement(f"w:{side}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def add_text(paragraph, text, bold=False, size=None, color=None):
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Arial"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
    if size:
        run.font.size = Pt(size)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    return run


def add_paragraph(doc, text="", style=None, before=0, after=6):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.18
    add_text(p, text, size=10.5)
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.12
        add_text(p, item, size=10.25)


def add_qa(doc, question, answer, say=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3)
    add_text(p, "Q. ", bold=True, size=11, color=BLUE)
    add_text(p, question, bold=True, size=11)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.17
    add_text(p, "Answer: ", bold=True, size=10.5)
    add_text(p, answer, size=10.5)
    if say:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.2)
        p.paragraph_format.space_after = Pt(5)
        add_text(p, "Say it in presentation: ", bold=True, size=9.5, color=BLUE)
        add_text(p, say, size=9.5)


def add_matrix(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    header = table.rows[0]
    set_repeat_table_header(header)
    for index, heading in enumerate(headers):
        cell = header.cells[index]
        shade(cell, BLUE)
        set_cell_border(cell)
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_text(p, heading, bold=True, size=9.5, color="FFFFFF")
    for row_index, row in enumerate(rows):
        cells = table.add_row().cells
        for index, value in enumerate(row):
            cell = cells[index]
            if row_index % 2 == 1:
                shade(cell, LIGHT_GRAY)
            set_cell_border(cell)
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.08
            add_text(p, str(value), size=8.8)
    if widths:
        for row in table.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Inches(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(3)
    return table


def heading(doc, text, level=1):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.space_before = Pt(14 if level == 1 else 9)
    p.paragraph_format.space_after = Pt(6)
    add_text(p, text, bold=True, size=15 if level == 1 else 12)
    return p


def page_break(doc):
    doc.add_page_break()


doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.68)
section.bottom_margin = Inches(0.62)
section.left_margin = Inches(0.72)
section.right_margin = Inches(0.72)

styles = doc.styles
styles["Normal"].font.name = "Arial"
styles["Normal"]._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
styles["Normal"]._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
styles["Normal"].font.size = Pt(10.5)
for name in ("Title", "Heading 1", "Heading 2"):
    styles[name].font.name = "Arial"
    styles[name]._element.rPr.rFonts.set(qn("w:ascii"), "Arial")
    styles[name]._element.rPr.rFonts.set(qn("w:hAnsi"), "Arial")
    styles[name].font.color.rgb = BLACK

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_text(footer, "LegalLens Project Presentation Preparation Guide", size=8, color="666666")

# Cover
p = doc.add_paragraph(style="Title")
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(90)
p.paragraph_format.space_after = Pt(16)
add_text(p, "LegalLens Project Presentation Guide", bold=True, size=25)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(22)
add_text(p, "Likely Faculty Questions With Clear Answers", size=15, color=BLUE)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(28)
add_text(p, "Use this guide to explain the complete flow, technology choices, AI analysis, security, challenges, and future improvements of the LegalLens legal document analysis platform.", size=11)

add_matrix(doc, ["Your 30 Second Introduction"], [["LegalLens is a full-stack web application that helps users upload legal PDF or DOCX files, analyze clauses with AI, identify risks, receive simple explanations and negotiation suggestions in a selected language, generate a downloadable report, and ask legal document questions through an AI chat feature. It is an assistance tool, not a replacement for a lawyer."]], [6.7])
doc.add_paragraph()
add_paragraph(doc, "Presentation tip: Do not memorize every sentence. Understand the bold idea of each answer and explain it naturally in your own words.", after=0)

page_break(doc)
heading(doc, "1 Project Overview")
add_qa(doc, "What problem does LegalLens solve?", "Legal documents contain complex language, hidden costs, strict termination terms, liabilities, and notice requirements. Many users do not know which clauses are important. LegalLens organizes the document, highlights possible risks, explains clauses in simple selected-language text, and suggests what to discuss before signing.", "LegalLens makes long legal documents easier to understand before a user signs them.")
add_qa(doc, "Who are the target users?", "Students, tenants, employees, freelancers, small businesses, and any person who receives a rental agreement, employment offer, service contract, NDA, or similar legal document.")
add_qa(doc, "What are the main modules?", "Authentication, dashboard, upload and document management, AI document analysis, report generation, AI chat, profile, search, help, and theme support.")
add_matrix(doc, ["Module", "Main Purpose", "What the User Sees"], [
    ["Authentication", "Secure account creation and access", "Sign up, login, Google login, email verification, forgot password"],
    ["Dashboard", "Quick overview of user activity", "Document count, risk distribution, charts, recent documents"],
    ["Upload", "Accept and validate documents", "PDF or DOCX upload, language choice, recent uploads"],
    ["Documents", "Manage saved files", "Preview, analysis, report, rename, delete"],
    ["Analysis", "Explain clauses and risks", "Summary, PDF preview, zoom, clause tabs, risk badges"],
    ["Report", "Create a shareable decision summary", "Risk score, top risks, negotiation terms, PDF download"],
    ["AI Chat", "Ask questions about a document or legal terms", "Conversations, document selection, stored chat history"],
    ["Search and Help", "Make the product easy to use", "Document and clause suggestions, project usage guide"],
], [1.15, 2.5, 3.05])

heading(doc, "2 Full System Flow")
add_matrix(doc, ["Step", "Flow", "Why It Matters"], [
    ["1", "User registers or logs in", "Creates a secure personal account"],
    ["2", "User uploads a PDF or DOCX and selects a language", "The selected language controls the analysis output"],
    ["3", "Backend validates file and stores document metadata", "Rejects unsupported or non-legal files and keeps ownership details"],
    ["4", "Background analysis job extracts text and clauses", "The UI stays responsive while AI work is running"],
    ["5", "AI classifies risk and prepares simple explanations", "Turns difficult legal text into useful information"],
    ["6", "Results are stored in database by document and language", "Avoids calling AI again for the same saved analysis"],
    ["7", "User opens analysis, report, or chat", "User can review, download, or ask questions"],
], [0.55, 3.7, 2.45])

page_break(doc)
heading(doc, "3 Architecture You Can Explain")
add_paragraph(doc, "Explain the architecture from left to right: Frontend sends requests to Backend API. Backend applies business rules, reads or writes the Database, stores files, and calls the LLM provider only when analysis or chat is required.")
add_matrix(doc, ["Layer", "Technology", "Responsibility"], [
    ["Frontend", "Next.js, React, TypeScript, Tailwind CSS", "Pages, forms, dashboards, document preview, user interactions"],
    ["Backend", "FastAPI and Python", "REST APIs, validation, business logic, authentication, AI workflow"],
    ["Database", "PostgreSQL on Supabase", "Users, documents, analyses, clauses, reports, chats, verification tokens"],
    ["ORM", "SQLAlchemy", "Python objects and safe database queries instead of writing raw SQL everywhere"],
    ["AI", "Groq hosted LLM models", "Clause extraction, risk reasoning, plain-language explanations, negotiation suggestions, chat"],
    ["Files", "Backend upload folders", "Stores original files and generated preview PDFs/reports"],
    ["Reports", "ReportLab", "Creates a downloadable PDF report from stored analysis data"],
], [0.95, 2.15, 3.6])

add_qa(doc, "How are frontend and backend connected?", "The frontend uses authenticated HTTP requests to FastAPI endpoints. The frontend sends a token in the Authorization header. The backend checks the token, confirms the user owns the requested data, then returns JSON or a file response.")
add_qa(doc, "How are backend and database connected?", "FastAPI uses SQLAlchemy to create a database engine using the DATABASE_URL in the backend environment file. SQLAlchemy uses the psycopg PostgreSQL driver to connect to Supabase PostgreSQL.")
add_qa(doc, "Why do you use an API instead of connecting frontend directly to database?", "The API protects database credentials, applies business rules in one place, checks permissions, and prevents users from reading another user's files or analysis.")

heading(doc, "4 Data Flow and Main Tables")
add_matrix(doc, ["Table", "Stores", "Relation"], [
    ["users", "Account and profile information", "One user owns many documents and chat sessions"],
    ["documents", "File name, path, type, upload data", "One document has analyses, clauses, reports"],
    ["document_analyses", "A completed or running analysis for a language", "Same document can have English, Hindi, Gujarati analysis records"],
    ["clauses", "Extracted clause text, page, score, explanations", "Belongs to a document analysis"],
    ["reports", "Saved report data and PDF metadata", "Uses the language-specific analysis"],
    ["analysis_jobs", "Background job status and progress", "Prevents duplicate work and supports progress display"],
    ["chat_sessions and chat_messages", "Conversation title, questions and answers", "Belong to one user and selected document"],
    ["email_verification_tokens", "Temporary six digit verification codes", "Removed after successful verification"],
], [1.65, 3.1, 1.95])

page_break(doc)
heading(doc, "5 Module Wise Questions and Answers")
heading(doc, "Authentication Module", 2)
add_qa(doc, "What happens during registration?", "The frontend validates name, email, and password. The backend checks whether the email already exists, hashes the password, creates the user record, creates a verification code, and sends it by email. The user cannot fully access the account until the email is verified.")
add_qa(doc, "Why is email verification needed?", "It confirms that the user controls the email address, reduces fake accounts, and makes password recovery more reliable.")
add_qa(doc, "What happens if a user registers but does not verify email?", "The account exists, but login returns a verification-required response. The application sends or resends the verification code and redirects the user to the verification page.")
add_qa(doc, "Why can the same email not register twice?", "Email is the account identity. The backend checks for an existing user before creating another record and returns a clear already registered message.")
add_qa(doc, "Why are passwords hashed?", "Passwords should never be stored as readable text. A hashing algorithm converts the password into a one-way value. During login, the entered password is checked against that hash.")
add_qa(doc, "How does Google sign-in work?", "The user is redirected to Google consent. Google returns an authorization result to the backend callback. The backend verifies identity information, creates or finds the user, creates LegalLens session tokens, and redirects the user back to the frontend.")
add_qa(doc, "Why do you use JWT tokens?", "JWT access tokens identify the logged-in user on later API calls. This avoids sending the email and password repeatedly. The application also has a refresh-token endpoint for obtaining a new session when needed.")

heading(doc, "Upload and Document Module", 2)
add_qa(doc, "How do you validate uploaded documents?", "The backend checks allowed type, reads the PDF or DOCX safely, extracts text, and verifies whether the content appears to be a legal document. It also checks duplicates for the same user.")
add_qa(doc, "Why do you support both PDF and DOCX?", "Users receive legal documents in both formats. PDF is common for signed copies, while DOCX is common for drafts. DOCX is converted to a preview-compatible format when required.")
add_qa(doc, "What happens when the user clicks View?", "The document page requests the protected preview endpoint. The backend verifies ownership and returns a preview file. The frontend opens it in an in-app preview modal.")
add_qa(doc, "Why is rename only a display-name update?", "Changing a visible file name should not change the original document content, analysis, report, or storage identity. This makes the operation safe and predictable.")

page_break(doc)
heading(doc, "6 AI Analysis Questions")
add_qa(doc, "Explain the analysis flow step by step.", "After upload, the backend creates an analysis job. The job reads document text, sends a controlled prompt to the LLM, receives structured clause data, validates it, stores clauses and analysis results, then marks the job complete. The frontend polls the job status and opens the analysis page when complete.")
add_qa(doc, "What does the AI produce for each clause?", "Clause title, original text/excerpt, page number, risk level, risk score, plain selected-language explanation, risk reason, and negotiation suggestion.")
add_qa(doc, "What is the risk score?", "It is a product guidance score from 0 to 100 based on the possible burden or imbalance of a clause. It is not a legal verdict and does not replace professional legal advice.")
add_qa(doc, "How does multilingual analysis work?", "The original document stays unchanged. When a user chooses Hindi, Gujarati, Spanish, French, or English, the backend uses the chosen language in its prompts and saves a separate analysis record for that language. The report uses the same language parameter.")
add_qa(doc, "Why does the same document not call AI every time?", "Completed results are saved by document and language. If the same user opens the same completed language analysis again, the backend returns saved database data. This reduces cost, time, and rate-limit problems.")
add_qa(doc, "Why can an AI result sometimes differ?", "LLMs are probabilistic. Prompt wording, model version, temperature, and input size can affect output. We reduce variation by using a fixed prompt structure, low temperature, a deterministic seed where supported, and saved results after the first completed analysis.")
add_qa(doc, "Is this really multi-agent?", "The project has a multi-specialist design: different prompt roles focus on plain-language explanation, risk reasoning, and negotiation advice. In the currently practical single-call mode, one coordinator prompt can return all fields to reduce API cost. In multi-agent mode, the backend runs the focused specialist prompts and merges the results. This is an implementation choice controlled by configuration, not a claim that every request always starts separate autonomous agents.")
add_qa(doc, "Did you use LangGraph?", "No. LangGraph is useful when many agents need stateful branching and orchestration. Our current workflow is smaller and can be maintained clearly with Python service and workflow functions. If the product later needs complex agent routing, approvals, retries, or human-in-the-loop branches, LangGraph can be added.")
add_qa(doc, "Why do you ask the AI for JSON?", "JSON gives predictable named fields that can be validated and stored. The frontend needs fields like risk_level and negotiation_suggestion, not an uncontrolled paragraph response.")

heading(doc, "AI Chat Module", 2)
add_qa(doc, "Is the chatbot only for the selected document?", "It is document-grounded when a document is selected: the prompt includes relevant document context so the answer relates to that contract. It can also answer general legal-term questions, but the UI reminds users that answers are informational and not legal advice.")
add_qa(doc, "What is RAG in simple language?", "Retrieval Augmented Generation means the system first finds relevant stored document content, then sends that context with the user question to the model. This helps the response stay connected to the user's contract instead of giving a generic answer.")
add_qa(doc, "Why save chat sessions?", "Saving conversation title and messages lets users return to old questions, rename conversations, and delete conversations they no longer need.")

page_break(doc)
heading(doc, "7 Technology Choice Questions")
add_matrix(doc, ["Question", "Short Answer"], [
    ["Why Next.js?", "It provides a structured React application with file-based routing, good performance, TypeScript support, and a clear frontend project structure."],
    ["Why React?", "React makes the UI component-based. Reusable components such as Navbar, Sidebar, PDF viewer, and analysis workspace are easier to maintain."],
    ["Why TypeScript?", "TypeScript catches many frontend mistakes before runtime by checking data shapes and component props."],
    ["Why Tailwind CSS?", "It allows quick, consistent responsive styling directly near the component without managing a large number of separate CSS files."],
    ["Why FastAPI?", "FastAPI is fast, clean for REST APIs, has automatic OpenAPI documentation, type validation, and works naturally with Python AI libraries."],
    ["Why Python?", "Python has strong ecosystem support for document processing, AI integration, data validation, PDF creation, and backend development."],
    ["Why PostgreSQL?", "It is reliable relational storage. The project has connected data: users, documents, analyses, clauses, reports, and chats."],
    ["Why Supabase?", "Supabase provides managed PostgreSQL, making cloud database setup easier than maintaining a database server manually."],
    ["Why SQLAlchemy?", "It maps database tables to Python models, supports safer query construction, relationships, and cleaner reusable repository/service code."],
    ["Why Groq?", "Groq provides fast hosted LLM inference and accessible models for development. The design keeps the provider code isolated so another provider can be used later."],
    ["Why ReportLab?", "It generates a professional server-side PDF report from saved data without depending on the browser."],
    ["Why react-pdf?", "It renders document pages inside the analysis UI and supports text-layer highlighting and zoom controls."],
], [2.0, 4.7])

heading(doc, "8 Important Challenges and How We Solved Them")
add_matrix(doc, ["Challenge", "Why It Happened", "Solution Used"], [
    ["Groq rate limit", "Long documents and repeated calls consumed tokens per minute/day", "Reduced batch/call count, saved completed analyses, reused same-language data, showed useful errors, and used configurable model/provider code"],
    ["Invalid JSON from LLM", "LLM output can include extra text or malformed structured content", "Used JSON-focused prompts, parsing/validation, retries, and error handling instead of directly trusting output"],
    ["Duplicate analyses", "Double clicks, polling, or repeated starts could create two rows", "Created analysis jobs and checked existing document/language results before starting new work"],
    ["Different score on another PC", "A fresh LLM generation can vary", "Save result in database per user/document/language; use lower temperature and stable seed where the provider supports it"],
    ["PDF rendering error DOMMatrix", "PDF.js ran during Next.js server rendering", "Moved PDF rendering to client-compatible components and used the correct browser-safe import behavior"],
    ["Dark mode hydration warning", "Server cannot read browser localStorage theme", "Start server/client with a safe default, apply saved theme before interactive rendering, and suppress expected hydration mismatch only at root"],
    ["Slow dashboard switching", "Repeated API calls on every page visit", "Added short client-side cache for dashboard, profile, documents, report, chat document list, and recent uploads"],
    ["Slow email sending", "SMTP delivery is an external network operation", "Added clear loading states, safe timeouts/error messages, and kept email logic separate from page UI"],
    ["Supabase DNS connection failure", "Network or DNS could not resolve database host", "Verified connection string and network availability; did not change working database configuration unnecessarily"],
    ["Production build font failure", "Next.js tried to download a Google font during build", "Replaced remote font dependency with safe system font fallbacks so builds can run without the font service"],
], [1.35, 2.25, 3.1])

page_break(doc)
heading(doc, "9 Security and Data Questions")
add_qa(doc, "How do you protect user data?", "Backend endpoints require an access token. Every document, report, preview, analysis, and chat request is scoped by the current user's identity. The backend checks ownership before returning or changing data.")
add_qa(doc, "Can one user see another user's document?", "The design prevents this by filtering each document query with both document ID and current user ID. If the document is not owned by the user, the backend returns not found or unauthorized.")
add_qa(doc, "Where are secrets stored?", "Sensitive values such as DATABASE_URL, GROQ_API_KEY, email password, Google client ID/secret, and JWT secrets belong in backend environment variables, not in frontend code or Git commits.")
add_qa(doc, "What is the legal limitation of the project?", "The tool provides AI-assisted information. It does not give final legal advice, does not replace a lawyer, and users should consult a qualified professional for high-impact decisions.")
add_qa(doc, "What would you improve for production security?", "Use HTTPS, secure HttpOnly cookies for refresh tokens, rate limiting, file-virus scanning, strict file-size limits, encrypted storage, audit logs, shorter token expiry, secret rotation, database backups, and privacy retention rules.")

heading(doc, "10 Testing Questions")
add_qa(doc, "How did you test the project?", "We used frontend TypeScript checks, ESLint, production Next.js build, backend Python compilation, FastAPI import/startup smoke tests, protected-route checks, API validation checks, and manual testing of UI flows with real accounts and documents.")
add_qa(doc, "What did automated testing confirm?", "The frontend compiled successfully, the production route build succeeded, backend modules compiled, FastAPI documentation returned a successful response, protected routes rejected requests without login, and malformed login input returned validation error.")
add_qa(doc, "What cannot be fully tested without real external services?", "Email delivery, Google consent, Groq response quality and rate limits, actual database availability, and handling of different real-world PDF/DOCX files. These need manual integration tests with real credentials and sample contracts.")
add_qa(doc, "What manual test cases should you mention?", "Valid and duplicate sign-up, verification and resend code, login with correct/wrong password, forgot password, Google login, upload valid/invalid file, select multiple languages, analysis completion, preview zoom, rename/delete, report download, search document/clause, chat question, dark/light theme, and unauthorized API request.")

page_break(doc)
heading(doc, "11 Advanced Faculty Questions")
add_qa(doc, "Why not call the AI directly from the frontend?", "The API key would be exposed to users, prompts could be manipulated without backend control, and results could not be safely stored, validated, or associated with the correct user. The backend is the trusted layer for AI calls.")
add_qa(doc, "Why use a relational database instead of only files?", "Files alone cannot efficiently answer questions such as which documents belong to a user, what is the latest analysis for Gujarati, which clauses are high risk, or which chat session belongs to a document. Relational tables make these connections reliable.")
add_qa(doc, "What is caching and where is it stored?", "Caching stores recently received data temporarily so the same page does not make a slow request again immediately. This project uses browser-side client cache for selected page data. It is temporary; the database remains the main permanent source of truth.")
add_qa(doc, "What happens if analysis fails halfway?", "The analysis job status becomes failed and stores an error message. The frontend can show a meaningful failure state. A completed result is not marked successful until the backend saves valid analysis data.")
add_qa(doc, "How do you prevent duplicate reports?", "A report is created from an existing completed analysis rather than running AI again. Saved report data is reused for the same document and language.")
add_qa(doc, "Why is report language tied to analysis language?", "A report is a presentation of a saved language-specific analysis. Passing the language parameter ensures its summary, top-risk explanations, and negotiation suggestions match what the user reviewed.")
add_qa(doc, "What is an ORM and why is it useful?", "ORM means Object Relational Mapper. SQLAlchemy lets us work with Python models like User or Document instead of manually writing every SQL query. It improves readability, consistency, and maintainability.")
add_qa(doc, "How would you scale this project?", "Move long analysis jobs to a queue worker such as Celery or RQ, use Redis for cache and job status, store files in cloud object storage, add database indexes and pagination, use provider fallback, and deploy frontend/backend separately behind HTTPS.")
add_qa(doc, "What would you change for better AI quality?", "Use contract-type-specific prompts, evaluate against annotated legal samples, require structured schema validation, add citation links to original clause text, use retrieval over document chunks, let a lawyer review high-risk rules, and measure accuracy with an evaluation dataset.")

heading(doc, "12 Honest Limitations to State Clearly")
add_bullets(doc, [
    "Risk scores are AI guidance, not a legal conclusion or guarantee.",
    "LLM availability, cost, and rate limits can affect analysis speed.",
    "PDF text extraction can be weaker for scanned images, unusual fonts, poor-quality scans, or complex layouts.",
    "The supported language list is intentionally limited in the current version.",
    "The chatbot should not be treated as professional legal counsel.",
    "The current application is a strong academic prototype; a public production launch would require stronger security, monitoring, compliance, and load testing.",
])

page_break(doc)
heading(doc, "13 Demo Flow for Tomorrow")
add_matrix(doc, ["Demo Order", "What to Show", "What to Say"], [
    ["1", "Landing page and login", "LegalLens helps users understand legal documents before signing."],
    ["2", "Sign up or logged-in dashboard", "Each user has a private account and personal document history."],
    ["3", "Upload page and language dropdown", "The user uploads PDF/DOCX and selects the desired explanation language."],
    ["4", "Documents page", "This is the user's document library. View opens preview; Analysis and Report are separate actions; three-dot menu manages file name and deletion."],
    ["5", "Analysis page", "The left side is the source document. The right side lists extracted clauses. Each clause has original, plain-language, risk, and negotiation information. The preview has zoom controls."],
    ["6", "Report page", "This summarizes overall risk, top risks, negotiation terms, and selected-language summary. The user can download a PDF."],
    ["7", "AI chat", "The chat can answer questions based on the selected document and keeps the conversation history."],
    ["8", "Search and Help", "Search gives document and clause suggestions; Help explains how to use the app without long theory pages."],
    ["9", "Profile and dark mode", "Users can update allowed profile details, while email remains fixed as account identity. Theme preference is saved."],
], [0.8, 2.3, 3.6])

heading(doc, "14 Strong Closing Statement")
add_paragraph(doc, "LegalLens combines document management, secure user accounts, structured AI analysis, multilingual explanations, reports, and document-grounded chat in one application. The main goal is not to replace legal professionals. It is to help ordinary users identify what deserves attention before they sign a legal document.", before=2, after=4)

heading(doc, "15 Quick Revision Sheet", 2)
add_matrix(doc, ["Remember This", "One Line Answer"], [
    ["Frontend", "Next.js and React provide the user interface."],
    ["Backend", "FastAPI handles security, logic, storage, and AI requests."],
    ["Database", "PostgreSQL stores related user, document, analysis, clause, report, and chat data."],
    ["ORM", "SQLAlchemy connects Python objects with database tables."],
    ["AI", "Groq LLM converts extracted legal text into structured clause insights."],
    ["Language", "A different language creates or reuses a language-specific saved analysis."],
    ["Speed", "Background jobs and cache keep the UI responsive; saved analyses avoid repeated AI calls."],
    ["Security", "JWT authentication plus ownership checks prevent cross-user access."],
    ["Limitation", "AI guidance is informational and not legal advice."],
], [1.55, 5.15])

doc.save(OUT)
print(OUT)
