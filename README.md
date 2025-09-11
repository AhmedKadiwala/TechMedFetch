# TechMedFetch - Research Paper Retrieval System

![Django](https://img.shields.io/badge/Django-4.2.7-green.svg)
![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![API](https://img.shields.io/badge/API-Integration-orange.svg)

A sophisticated Django web application that enables non-technical users to search, retrieve, and summarize research papers from multiple scientific databases in real-time.

## 🌟 Features   

- **Multi-Source Search**: Simultaneously query PubMed (medical), CrossRef (multi-disciplinary), and arXiv (technology) databases
- **AI-Powered Summarization**: Automatically generate concise summaries of research paper abstracts
- **Real-Time Results**: Always fetch the latest research papers directly from API sources
- **User-Friendly Interface**: Clean, responsive web interface
- **Export Capabilities**: Download results in CSV or JSON format
- **Smart Caching**: Cache frequent queries for improved performance

## 📁 Project Structure

```
techmedfetch/
├── research/                    # Main Django app
│   ├── __pycache__/            # Python cache files
│   ├── fetcher/                # API fetching modules
│   │   ├── __pycache__/
│   │   ├── __init__.py
│   │   ├── base.py             # Base fetcher class
│   │   ├── google_aipi.py      # Google API integration
│   │   ├── huggingface.py      # HuggingFace integration
│   │   └── openrouter.py       # OpenRouter integration
│   ├── migrations/             # Database migrations
│   ├── summarizer/             # Text summarization modules
│   ├── static/                 # Static assets (CSS, JS, images)
│   ├── templates/              # HTML templates
│   │   ├── base.html           # Base template
│   │   ├── search.html         # Search page
│   │   ├── results.html        # Results page
│   │   └── recent_searches.html # Search history
│   ├── __init__.py
│   ├── admin.py               # Admin configuration
│   ├── apps.py                # App configuration
│   ├── forms.py               # Django forms
│   ├── models.py              # Database models
│   ├── tests.py               # Test cases
│   ├── urls.py                # App URL routes
│   └── views.py               # View functions
├── staticfiles/               # Collected static files
├── techmedfetch/              # Project settings
│   ├── __pycache__/
│   ├── __init__.py
│   ├── settings.py           # Django settings
│   ├── urls.py              # Project URL routes
│   └── wsgi.py              # WSGI configuration
├── API keys.txt              # API key documentation
├── db.sqlite3                # SQLite database
├── manage.py                 # Django management script
├── requirements.txt          # Python dependencies
└── techmedfetch.log          # Application log file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- API keys for desired services (OpenRouter, Google AI, HuggingFace)
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/AhmedKadiwala/TechMedFetch.git
   cd TechMedFetch
   ```

2. **Set up virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure API keys**
   ```bash
   # Copy the template and add your API keys
   cp "API keys.txt" ".env"
   # Edit .env with your actual API keys
   ```

5. **Run database migrations**
   ```bash
   python manage.py migrate
   ```

6. **Start the development server**
   ```bash
   python manage.py runserver
   ```

7. **Open your browser** and navigate to `http://localhost:8000`

## 📖 Usage

1. **Enter your search topic** (e.g., "machine learning cancer detection")
2. **Choose your AI provider** (OpenRouter, Google AI, or HuggingFace)
3. **Adjust filters** as needed (date range, result count, research field)
4. **Click "Search"** to retrieve results from multiple databases
5. **View summarized abstracts** and paper metadata
6. **Export results** in CSV or JSON format

## 🔧 API Integration

TechMedFetch supports multiple AI providers for summarization:

- **OpenRouter**: Access to multiple AI models through unified API
- **Google AI**: Google's AI platform services
- **HuggingFace**: Open-source AI models and transformers

## 🏗️ Architecture Overview

### Core Components

1. **Fetcher Module** (`research/fetcher/`)
   - Base fetcher class with common functionality
   - Specialized fetchers for different AI providers
   - API request handling with error management

2. **Summarizer Module** (`research/summarizer/`)
   - Abstract processing and summarization
   - Multiple AI provider support
   - Response normalization

3. **Database Models** (`research/models.py`)
   - Search query caching
   - Result storage with expiration
   - User search history

4. **Templates** (`research/templates/`)
   - Responsive Bootstrap-based UI
   - Search interface with filters
   - Results display with export options

## ⚠️ Configuration Notes

1. **API Keys**: Ensure you have valid API keys for your preferred AI services
2. **Database**: SQLite is used for development (easily switchable to PostgreSQL)
3. **Caching**: Recent searches are cached for 7 days by default
4. **Logging**: Application logs are stored in `techmedfetch.log`

## 🚀 Future Enhancements

1. **User Authentication**: Personalized search history and saved papers
2. **Additional Data Sources**: IEEE Xplore, Scopus, Web of Science integration
3. **Advanced Analytics**: Citation analysis and research trend visualization
4. **Batch Processing**: Scheduled searches and email alerts
5. **API Rate Limit Management**: Smart throttling and queueing
6. **Mobile Responsive**: Enhanced mobile interface experience

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Contact

Ahmed Kadiwala - [GitHub](https://github.com/AhmedKadiwala)

Project Link: [https://github.com/AhmedKadiwala/TechMedFetch](https://github.com/AhmedKadiwala/TechMedFetch)
