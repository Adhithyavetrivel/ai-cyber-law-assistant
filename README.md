# AI Cyber Law Assistant

AI Cyber Law Assistant is a Flask-based web application that helps users understand Indian cyber laws, identify cybercrime risks, prepare complaint drafts, preserve digital evidence, and generate structured case summaries using AI.

## Features

* Cyber law question answering
* FIR and cybercrime complaint drafting
* Cyber incident risk assessment
* Evidence preservation checklist
* Cyber law quiz generator
* Cybercrime case search
* Learning resource recommendations
* Case Summary Generator
* Indian cyber-law focused responses
* Groq-powered AI assistance

## Case Summary Generator

The Case Summary Generator converts a detailed cyber incident description into a clear and structured summary.

It extracts information such as:

* Incident type
* Incident date
* Platform involved
* Financial loss
* Available evidence
* Suspect details
* Current incident status
* Missing information

Example input:

```text
Summarize this case: I received a fake bank message through WhatsApp. After opening the link, ₹5,000 was transferred from my account. I have screenshots and the transaction ID.
```

## Tech Stack

* Python
* Flask
* HTML
* CSS
* JavaScript
* Groq API
* Flask-CORS
* Python Dotenv
* Beautiful Soup

## Project Structure

```text
ai-cyber-law-assistant/
├── app.py
├── requirements.txt
├── .env
├── routes/
│   ├── qa.py
│   ├── fir.py
│   ├── risk.py
│   ├── quiz.py
│   ├── checklist.py
│   ├── search.py
│   └── recommend.py
├── utils/
│   ├── intent.py
│   ├── openai_client.py
│   └── prompts.py
└── templates/
    └── index.html
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Adhithyavetrivel/ai-cyber-law-assistant.git
cd ai-cyber-law-assistant
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Activate it on Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
pip install groq
```

### 4. Configure the API key

Create a `.env` file in the main project folder:

```env
GROQ_API_KEY=your_groq_api_key
```

Do not upload the `.env` file to GitHub.

### 5. Run the application

```bash
python app.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## How to Use

Select one of the available options or enter a question in the chat box.

Available tools include:

* IT Act assistance
* FIR drafting
* Case summary generation
* Risk assessment
* Cyber-law quiz
* Evidence checklist
* Case search
* Learning resources

To generate a case summary, click **Case Summary** and enter the incident details after:

```text
Summarize this case:
```

## API Endpoint

The main chat endpoint is:

```text
POST /chat
```

Example request:

```json
{
  "message": "Summarize this case: My social media account was hacked."
}
```

Example response:

```json
{
  "intent": "summary",
  "question": "Summarize this case: My social media account was hacked.",
  "answer": "CASE SUMMARY..."
}
```

## Important Note

This application provides general information about cyber laws and reporting procedures. It does not replace professional legal advice, law-enforcement guidance, or consultation with a qualified legal professional.

## Future Improvements

* Multilingual cyber-law support
* Improved legal section mapping
* Conversation memory
* Guided incident questioning
* Complaint completeness checking
* Verified official legal references

## License

This project is intended for educational and research purposes.
