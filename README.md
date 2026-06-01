# YouTube Notes AI

YouTube Notes AI is a production-ready Streamlit application that converts YouTube videos into structured AI study notes using Python, Google's Gemini API, and YouTube Transcript API.

It is designed as a final-year AIML portfolio project with clean modular code, dashboard metrics, PDF export, multilingual output, local history, topic extraction, keyword extraction, timestamped notes, interview questions, and quizzes.

## Features

- Accepts YouTube video URLs, Shorts URLs, embed URLs, live URLs, and raw video IDs
- Extracts transcripts with `youtube-transcript-api`
- Generates AI notes with Gemini
- Supports English, Tamil, and Hindi output
- Creates executive summaries, key concepts, definitions, detailed notes, action items, interview questions, and quiz questions
- Produces timestamped notes from transcript segments
- Displays transcript length, word count, summary length, and processing time
- Extracts topics, keywords, and estimated reading time
- Saves generated notes history locally
- Exports downloadable PDF notes
- Includes Streamlit sidebar settings, progress indicators, expanders, and a dark-theme-friendly UI
- Handles invalid URLs, missing transcripts, API errors, and rate-limit-style failures gracefully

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
|-- .env
|-- .gitignore
|-- requirements.txt
|-- README.md
`-- sample_output/
    `-- sample_notes.md
```

## Setup Guide

1. Open a terminal in the project folder.

```bash
cd C:\ASY\youtube-notes-ai
```

2. Create a virtual environment.

```bash
python -m venv .venv
```

3. Activate the virtual environment.

```bash
.venv\Scripts\activate
```

4. Install dependencies.

```bash
pip install -r requirements.txt
```

5. Add your Gemini API key in `.env`.

```env
GEMINI_API_KEY=your_actual_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
```

6. Run the Streamlit app.

```bash
streamlit run app.py
```

## How To Get A Gemini API Key

1. Go to Google AI Studio.
2. Create or select a project.
3. Generate an API key.
4. Paste it into the `.env` file as `GEMINI_API_KEY`.

## Usage

1. Paste a YouTube video URL.
2. Select the output language.
3. Choose the note depth.
4. Click **Generate AI Notes**.
5. Review expandable note sections.
6. Download the generated PDF or copy the notes.

## Streamlit Cloud Deployment

1. Push this project to a GitHub repository.
2. Go to Streamlit Cloud and create a new app.
3. Select the repository, branch, and `app.py` as the main file.
4. Add secrets in Streamlit Cloud:

```toml
GEMINI_API_KEY = "your_actual_gemini_api_key"
GEMINI_MODEL = "gemini-2.5-flash"
```

5. Deploy the app.

The app reads both local environment variables and Streamlit Cloud secrets, so the same code works locally and after deployment.

## Sample Screenshots

Add screenshots here after running the application:

- Home screen with URL input and sidebar settings
- Generated notes dashboard with metrics
- Expandable AI notes sections
- PDF download workflow
- Saved history table

## Resume Highlights

You can describe this project on your resume as:

> Built an AI-powered YouTube video summarization system using Streamlit, Gemini API, and YouTube Transcript API. Implemented transcript extraction, multilingual AI note generation, timestamped summaries, quiz and interview question generation, PDF export, local history tracking, keyword extraction, and dashboard analytics.

## Common Errors

### Missing Gemini API Key

Update `.env` with a valid key:

```env
GEMINI_API_KEY=your_actual_gemini_api_key
```

### Transcript Not Available

Some videos disable captions or do not have transcripts. Try another video with captions enabled.

### PDF Font Issues

The app tries to use a Unicode font from `assets/` or Windows system fonts. For best Tamil and Hindi PDF rendering on cloud, add a Unicode font such as `NotoSans-Regular.ttf` to the `assets/` folder.

## Tech Stack

- Python
- Streamlit
- Gemini API
- YouTube Transcript API
- Pandas
- FPDF
- dotenv
- Requests
