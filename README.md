# YouTube Notes AI

YouTube Notes AI is an AI-powered Streamlit web application that converts YouTube videos into structured study notes using Python, Gemini API, and YouTube Transcript API.

The app extracts a video transcript, sends it to Gemini with an optimized educational prompt, and generates readable notes, timestamped summaries, interview questions, quizzes, keywords, reading-time metrics, and downloadable PDF notes.

## Project Overview

This project is designed for AIML student portfolios and resume use. It demonstrates practical AI integration, prompt engineering, transcript processing, Streamlit UI development, PDF generation, error handling, and deployment readiness.

## Features

- YouTube URL support for normal, Shorts, embed, live, and raw video IDs
- Transcript extraction using `youtube-transcript-api`
- Manual Transcript Mode when YouTube blocks transcript requests
- Gemini-powered structured note generation
- Multi-language output: English, Tamil, and Hindi
- Executive summary, key concepts, definitions, detailed notes, and action items
- Timestamped notes from transcript segments
- Interview questions with sample answers
- Quiz questions with answers
- Topic and keyword extraction
- Estimated reading time
- Dashboard metrics for transcript length, word count, summary length, and processing time
- Local notes history
- Download notes as PDF
- Copy generated notes
- Light reading-style Streamlit interface
- Friendly handling for invalid URLs, missing transcripts, API errors, and YouTube rate limits

## Tech Stack

- Python
- Streamlit
- Google Gemini API
- YouTube Transcript API
- Pandas
- FPDF
- python-dotenv
- Requests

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

## Getting Started

### 1. Clone The Repository

```bash
git clone https://github.com/your-username/youtube-notes-ai.git
cd youtube-notes-ai
```

### 2. Create A Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

Activate it on macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file from the example file:

```bash
copy .env.example .env
```

On macOS/Linux:

```bash
cp .env.example .env
```

Add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

### 5. Run The App

```bash
streamlit run app.py
```

If Streamlit is not recognized:

```bash
python -m streamlit run app.py
```

Open the local URL shown in the terminal, usually:

```text
http://localhost:8501
```

## How To Get A Gemini API Key

1. Visit Google AI Studio.
2. Sign in with your Google account.
3. Create or select a project.
4. Generate an API key.
5. Paste the key into your `.env` file.

Do not commit your real API key to GitHub.

## Usage

1. Paste a YouTube video URL.
2. Select the output language.
3. Choose the note depth.
4. Click **Generate AI Notes**.
5. Review the generated note sections.
6. Copy notes or download them as a PDF.

If YouTube blocks transcript requests, enable **Manual Transcript Mode**, paste transcript text manually, and generate notes normally.

## Screenshots

Add your project screenshots here after running the app:

```text
assets/home-screen.png
assets/generated-notes.png
assets/pdf-download.png
assets/history-page.png
```

Suggested screenshots:

- Home page with YouTube URL input
- Generated notes with dashboard metrics
- Expandable reading-style note sections
- PDF download button
- Saved history page

## Streamlit Cloud Deployment

1. Push this project to GitHub.
2. Go to Streamlit Cloud.
3. Click **New app**.
4. Select your GitHub repository.
5. Set the main file path as:

```text
app.py
```

6. Add secrets in Streamlit Cloud:

```toml
GEMINI_API_KEY = "your_gemini_api_key_here"
GEMINI_MODEL = "gemini-2.5-flash"
```

7. Deploy the app.

The app reads both local environment variables and Streamlit Cloud secrets.

## Resume Description

You can describe this project on your resume as:

```text
Built YouTube Notes AI, an AI-powered Streamlit web app that extracts YouTube transcripts and generates multilingual structured notes, timestamped summaries, quizzes, interview questions, keywords, reading-time metrics, and downloadable PDFs using Python, Gemini API, and YouTube Transcript API.
```

## Common Issues

### Gemini API Key Error

Make sure your `.env` file contains a valid key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

### Gemini Model Not Found

Use a currently supported Gemini model:

```env
GEMINI_MODEL=gemini-2.5-flash
```

### Transcript Not Available

Some YouTube videos do not have captions or disable transcripts. Try another video or use Manual Transcript Mode.

### YouTube Rate Limit Or IP Block

YouTube may temporarily block transcript requests from your network. Wait for some time, switch networks, or use Manual Transcript Mode.

### PDF Font Issues

For best Tamil and Hindi PDF support on cloud deployment, add a Unicode font such as `NotoSans-Regular.ttf` to the `assets/` folder.

## Future Enhancements

- User authentication
- Cloud database for note history
- Export to DOCX
- Playlist summarization
- Video chapter detection
- Semantic search over generated notes
- Flashcard generation

## License

This project is open source and available for learning, portfolio, and academic use.
