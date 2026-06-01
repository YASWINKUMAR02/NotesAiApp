# YouTube Notes AI

YouTube Notes AI is a final-year AIML project that generates structured study notes from YouTube videos using Python, Streamlit, Gemini API, and YouTube Transcript API.

The main idea behind this project is to reduce the time students spend watching long educational videos by automatically converting video transcripts into readable notes, summaries, interview questions, quiz questions, and downloadable PDF material.

## Project Motivation

Students often depend on YouTube for learning programming, machine learning, data science, and technical subjects. However, long videos and playlists can take a lot of time to revise. This project solves that problem by using AI to convert video content into organized notes.

The application is useful for:

- Students preparing for exams
- Learners revising technical topics
- Interview preparation
- Creating quick notes from lectures
- Summarizing educational YouTube videos

## Objective

The objective of this project is to build an AI-powered web application that accepts a YouTube video URL, extracts the transcript, processes the transcript using Gemini API, and generates structured notes automatically.

## Key Features

- Accepts YouTube video URLs and extracts the video ID automatically
- Fetches transcripts using YouTube Transcript API
- Provides Manual Transcript Mode when transcript extraction is blocked
- Generates structured notes using Gemini API
- Supports English, Tamil, and Hindi output
- Creates executive summary, key concepts, definitions, detailed notes, and action items
- Generates timestamped notes from transcript segments
- Creates interview questions with sample answers
- Creates quiz questions with answers
- Extracts important topics and keywords
- Calculates estimated reading time
- Displays dashboard metrics such as word count, transcript length, summary length, and processing time
- Saves generated notes history locally
- Allows users to copy notes
- Allows users to download notes as PDF
- Provides a clean light reading-style Streamlit UI
- Handles invalid URLs, missing transcripts, API errors, and YouTube rate limits

## Tech Stack Used

- Python
- Streamlit
- Google Gemini API
- YouTube Transcript API
- Pandas
- FPDF
- python-dotenv
- Requests

## System Workflow

```text
YouTube URL
    |
    v
Video ID Extraction
    |
    v
Transcript Fetching
    |
    v
Transcript Cleaning and Processing
    |
    v
Gemini Prompt Engineering
    |
    v
AI Generated Notes
    |
    v
PDF Export and History Storage
```

## Project Modules

### 1. Streamlit User Interface

The frontend is built using Streamlit. It provides a simple interface where users can paste a YouTube URL, select language, choose note depth, and generate notes.

### 2. Transcript Extraction

The transcript module extracts the YouTube video ID and fetches captions using YouTube Transcript API. It also handles videos without transcripts and YouTube rate-limit errors.

### 3. AI Note Generation

The summarizer module uses Gemini API to generate educational notes. The prompt is designed to produce summaries, key concepts, definitions, interview questions, quiz questions, and technical explanations.

### 4. PDF Generator

The PDF module converts generated notes into a downloadable PDF file. It includes the video title, keywords, reading time, and generated notes.

### 5. Helper Utilities

The helper module contains reusable functions for video ID extraction, word count, keyword extraction, reading-time calculation, video title fetching, and local history management.

## Folder Structure

```text
youtube-notes-ai/
|-- app.py
|-- utils/
|   |-- __init__.py
|   |-- transcript.py
|   |-- summarizer.py
|   |-- pdf_generator.py
|   `-- helpers.py
|-- assets/
|-- .streamlit/
|   `-- config.toml
|-- sample_output/
|   `-- sample_notes.md
|-- .env.example
|-- .gitignore
|-- requirements.txt
`-- README.md
```

## Installation And Setup

### 1. Clone The Repository

```bash
git clone https://github.com/your-username/youtube-notes-ai.git
cd youtube-notes-ai
```

### 2. Create Virtual Environment

```bash
python -m venv .venv
```

Activate on Windows:

```bash
.venv\Scripts\activate
```

Activate on macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install Required Packages

```bash
pip install -r requirements.txt
```

### 4. Add Gemini API Key

Create a `.env` file by copying `.env.example`.

For Windows:

```bash
copy .env.example .env
```

For macOS/Linux:

```bash
cp .env.example .env
```

Add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

### 5. Run The Project

```bash
streamlit run app.py
```

If the command does not work, use:

```bash
python -m streamlit run app.py
```

Open the URL shown in the terminal:

```text
http://localhost:8501
```

## How To Use

1. Paste a YouTube video URL.
2. Select the required output language.
3. Select note depth.
4. Click **Generate AI Notes**.
5. View the generated notes in expandable sections.
6. Copy the notes or download them as a PDF.
7. If transcript extraction fails, enable Manual Transcript Mode and paste transcript text manually.

## Screenshots

Add screenshots of the project in the `assets/` folder before final submission.

Suggested screenshots:

```text
assets/home-screen.png
assets/generated-notes.png
assets/pdf-download.png
assets/history-page.png
```

## Deployment On Streamlit Cloud

1. Push this project to GitHub.
2. Open Streamlit Cloud.
3. Create a new app.
4. Select the GitHub repository.
5. Set the main file path as:

```text
app.py
```

6. Add the following secrets in Streamlit Cloud:

```toml
GEMINI_API_KEY = "your_gemini_api_key_here"
GEMINI_MODEL = "gemini-2.5-flash"
```

7. Deploy the application.

## Learning Outcomes

Through this project, I learned:

- How to build an AI-powered application using Python
- How to integrate Gemini API into a real project
- How to extract and process YouTube transcripts
- How to design effective prompts for structured output
- How to build an interactive web app using Streamlit
- How to generate PDF reports using Python
- How to handle API errors and rate limits
- How to structure a project for GitHub and deployment

## Challenges Faced

- Some YouTube videos do not provide transcripts
- YouTube may temporarily block transcript requests due to rate limits
- Gemini model names may change depending on API availability
- PDF generation requires careful handling of long text
- Multi-language content needs Unicode font support for proper PDF output

## Future Enhancements

- Add user login
- Store notes in a cloud database
- Add playlist summarization
- Add DOCX export
- Add flashcard generation
- Add semantic search inside generated notes
- Add automatic video chapter detection

## Resume Description

```text
Developed YouTube Notes AI, an AI-powered Streamlit application that summarizes YouTube videos into multilingual structured notes using Python, Gemini API, and YouTube Transcript API. Implemented transcript extraction, prompt engineering, timestamped notes, interview and quiz question generation, keyword extraction, dashboard metrics, PDF export, and local history storage.
```

## Note

This project was created as a final-year AIML student portfolio project to demonstrate practical knowledge of artificial intelligence, API integration, Python development, and web application deployment.

Do not commit the real `.env` file or Gemini API key to GitHub. Use `.env.example` for sharing the project setup.
