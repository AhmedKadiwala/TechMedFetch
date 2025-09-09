# 🔬 TechMedFetch

**TechMedFetch** is a powerful research assistant tool designed for
**medical and technical students**, enabling them to quickly **search,
fetch, and summarize PubMed papers** with advanced AI capabilities.

------------------------------------------------------------------------

## ✨ Features

-   🔍 **Flexible Search** Perform PubMed queries with **Google-like
    flexibility**. Supports keywords, phrases, and filters.

-   ⚡ **Async Fetching** Fast paper retrieval using parallel requests
    to PubMed APIs.

-   📑 **Multiple Output Formats** Export results in **CSV, JSON, TXT,
    and Excel (XLSX)** for easy sharing and analysis.

-   📝 **AI Summarization** Summarize abstracts and full papers using
    **LLM-powered summarizers** (Google AI, HuggingFace, OpenRouter).

-   🔄 **Smart API Key Rotation**

    -   Automatically switches API keys when quota is exhausted.\
    -   Supports round-robin rotation.\
    -   Re-enables keys after daily reset at **UTC midnight**.

-   📜 **Recent Queries** View the **last 50 search queries** made by
    all users for quick reference.

-   📊 **Pagination Support** Navigate large search results easily with
    built-in pagination.

-   🏗 **Modular Codebase** Summarizers are split into modules
    (`base.py`, `google_ai.py`, `huggingface.py`, `openrouter.py`) for
    easy extension.

-   🛡 **Graceful Fallback** If summarization fails, results are still
    returned without breaking.

------------------------------------------------------------------------

## 📂 Project Structure

    TechMedFetch/
    │── summarizer/
    │   ├── base.py              # Base summarizer class
    │   ├── google_ai.py         # Google AI summarizer
    │   ├── huggingface.py       # HuggingFace summarizer
    │   ├── openrouter.py        # OpenRouter summarizer
    │   └── summarizer_manager.py # Handles API rotation & fallback
    │
    │── paper-fetcher.py          # Main entry point
    │── requirements.txt          # Dependencies
    │── README.md                 # Project documentation
    │── result-paper-fetcher.csv  # Sample output

------------------------------------------------------------------------

## 🚀 Installation

1.  Clone the repository:

    ``` bash
    git clone https://github.com/AhmedKadiwala/TechMedFetch.git
    cd TechMedFetch
    ```

2.  Install dependencies:

    ``` bash
    pip install -r requirements.txt
    ```

------------------------------------------------------------------------

## ⚡ Usage

Run the main script with your query:

``` bash
python paper-fetcher.py --query "Cancer treatment AI"
```

With pagination:

``` bash
python paper-fetcher.py --query "Diabetes ML" --page 2 --limit 20
```

Export results to CSV/JSON/XLSX:

``` bash
python paper-fetcher.py --query "Heart disease detection" --output csv
```

------------------------------------------------------------------------

## 🧠 LLM Integration

-   **Google AI (Gemini)**
-   **HuggingFace Transformers**
-   **OpenRouter Models**

Each summarizer is modular, and you can extend with your own provider by
adding a new file under `summarizer/`.

------------------------------------------------------------------------

## 🌍 Future Enhancements

-   Web-based UI for non-technical users\
-   User accounts with saved query history\
-   Visual dashboards for paper insights

------------------------------------------------------------------------

## 🤝 Contributing

Contributions are welcome! Please open an issue or submit a pull
request.

------------------------------------------------------------------------

## 📜 License

This project is licensed under the **MIT License**.
