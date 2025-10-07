## 🤖 AI-Powered Customer Complaint Triage System

This project is a Streamlit-based application designed to automate the process of handling customer complaints. It utilizes **OpenAI's language models** to automatically categorize, prioritize, and summarize complaints, whether they are submitted through a web form or ingested from an email inbox.

-----

##  Features

  * **Manual Submission**: Allows users to input complaint text directly via a Streamlit form for immediate analysis.
  * **Email Ingestion (IMAP)**: Fetches and processes **unread emails** from a configured IMAP inbox, turning them into categorized complaints.
  * **AI Triage & Metadata Extraction**: Uses the OpenAI API (defaulting to `gpt-4o-mini`) to extract key metadata in a structured JSON format:
      * **Category**: (`billing`, `refund`, `delivery`, `technical`, `product_defect`, `customer_service`, `other`)
      * **Severity**: (`urgent`, `high`, `medium`, `low`)
      * **Summary**: A 1-line summary of the issue
  * **Persistent Storage**: All processed complaints and their extracted metadata are stored in a local **SQLite database** (`complaints.db`).
  * **Complaint Viewer**: The Streamlit UI displays all stored complaints, making them easy to review and filter.

-----

## 🚀 Quickstart Guide

### 1\. Prerequisites and Setup

1.  **Configure Environment**: Create a `.env` file (you can use `.env.example` as a template) and fill in the necessary configuration:

      * `OPENAI_API_KEY`: Your key is required for AI processing.
      * `IMAP_HOST`, `IMAP_USER`, `IMAP_PASS`: Optional credentials required to enable the **Email Ingestion** feature.

2.  **Install Dependencies**: Create and activate a virtual environment, then install the required packages from `requirements.txt`:

    ```bash
    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    ```

### 2\. Running the Application

Execute the Streamlit application from your terminal:

```bash
streamlit run app.py
```

### 3\. Usage

The application is organized into three tabs:

1.  **✍️ New Complaint**: Paste complaint text into the area and click **Analyze Complaint** to process it immediately.
2.  **📜 View Complaints**: Displays a list of all complaints stored in the database, showing their ID, timestamp, category, severity, and summary.
3.  **📧 Email Ingestion**: Click **Ingest Emails** to connect to your IMAP server, fetch all unread emails, and process them as new complaints.

-----

## 📂 Project Structure

| File Name | Description |
| :--- | :--- |
| `app.py` | The **Streamlit UI** code, handling user interaction and displaying results. |
| `triage_core.py` | Contains the **core logic**, including database interaction, the function for calling the OpenAI API (`categorize_with_openai`), and the IMAP email ingestion function (`ingest_unread_emails`). |
| `requirements.txt` | Lists all necessary Python dependencies (e.g., `streamlit`, `openai`, `python-dotenv`). |
| `.env.example` | A template for configuring environment variables. |
| `complaints.db` | The **SQLite database** file, automatically created on the first run, which stores all complaint data. |

-----

## 🔒 Security Notes

  * **NEVER** commit your `OPENAI_API_KEY` or any sensitive IMAP/SMTP credentials directly to your code or repository.
  * The `.env` file is used to load these secrets securely outside of the codebase.
  * The current implementation of email ingestion marks emails as processed by fetching them using the `UNSEEN` flag, but does not explicitly mark them as "read" after processing.