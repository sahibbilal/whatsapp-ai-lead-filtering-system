# WhatsApp AI Lead Filtering System

An AI-powered WhatsApp chatbot system that automatically qualifies leads through structured conversation flow, scores them based on requirement clarity, budget, timeline, and decision authority, then routes only qualified (hot) leads to human agents.

## Features

- 🤖 **AI-First Approach**: All incoming conversations handled by AI initially
- 📊 **Lead Scoring**: Automated scoring based on 4 key criteria (requirement, budget, timeline, authority)
- 🎯 **Smart Routing**: Automatic routing of hot/warm/cold leads
- 👥 **Human Takeover**: Seamless handoff to human agents for qualified leads only
- 📈 **Analytics Dashboard**: Track lead metrics and conversion rates
- 🔄 **Follow-up Automation**: Automated follow-ups for warm and cold leads
- 📱 **WhatsApp Business API**: Official integration with Meta's WhatsApp Business API

## System Architecture

- **Backend**: Python with FastAPI framework
- **AI/NLP**: OpenAI GPT-4 for conversation handling and intent detection
- **Database**: PostgreSQL for primary data storage
- **Google Sheets**: Synchronized data export for easy access
- **WhatsApp API**: Official WhatsApp Business API via Meta

## Prerequisites

- Python 3.9+
- PostgreSQL database
- WhatsApp Business API account
- OpenAI API key
- Google Cloud account (for Google Sheets API, optional)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd whatsapp-ai-lead-filtering-system
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   ```
   
   **Activate virtual environment:**
   - **Windows PowerShell:**
     ```powershell
     venv\Scripts\Activate.ps1
     ```
   - **Windows Command Prompt:**
     ```cmd
     venv\Scripts\activate.bat
     ```
   - **Linux/Mac:**
     ```bash
     source venv/bin/activate
     ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Initialize database**
   ```bash
   python -c "from database.connection import init_db; init_db()"
   ```

## Configuration

Copy `.env.example` to `.env` and fill in the following:

- **WhatsApp Business API credentials** (from Meta Business Manager)
- **OpenAI API key** (from OpenAI platform)
- **PostgreSQL database connection string**
- **Google Sheets credentials** (optional, for data sync)

## Running the Application

### Development Mode
```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Production Mode
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Documentation

Once the server is running, access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Webhook Setup

1. **Deploy your application** to a publicly accessible URL
2. **Configure webhook in Meta Business Manager**:
   - Webhook URL: `https://your-domain.com/webhook`
   - Verify Token: (use the value from your `.env` file)
   - Subscribe to: `messages` field

3. **Verify webhook** - WhatsApp will call your webhook with a verification request

## Project Structure

```
whatsapp-ai-lead-filtering-system/
├── main.py                 # FastAPI application entry point
├── config.py               # Configuration management
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── database/
│   ├── __init__.py
│   ├── connection.py      # Database connection and session
│   └── models.py          # SQLAlchemy models
├── whatsapp/
│   ├── __init__.py
│   ├── api_client.py      # WhatsApp API client
│   └── webhook.py         # Webhook handler
├── conversation/          # (Milestone 2)
├── scoring/               # (Milestone 3)
├── integrations/          # (Milestone 4)
├── routing/               # (Milestone 5)
├── automation/            # (Milestone 6)
└── dashboard/             # (Milestone 7)
```

## Lead Scoring Criteria

Each lead is scored on a 0-100 scale based on:

1. **Requirement Clarity** (0-25 points): How clearly the lead has defined their requirement
2. **Budget Selection** (0-25 points): Whether the lead has selected a budget range
3. **Timeline Definition** (0-25 points): Whether the lead has defined a timeline
4. **Decision Authority** (0-25 points): Whether the lead has decision-making authority

**Lead Classification:**
- **Hot**: 75-100 points → Routed to human agent immediately
- **Warm**: 50-74 points → Automated follow-up sequence
- **Cold**: 0-49 points → Standard auto-response

## Development Milestones

- ✅ **Milestone 1**: System Architecture & API Setup
- ⏳ **Milestone 2**: Conversation Flow Development
- ⏳ **Milestone 3**: Lead Scoring Engine
- ⏳ **Milestone 4**: Data Storage & Integration
- ⏳ **Milestone 5**: Human Takeover & Agent Routing
- ⏳ **Milestone 6**: Follow-up Automation
- ⏳ **Milestone 7**: Admin Dashboard & Analytics
- ⏳ **Milestone 8**: Testing & Deployment

## Testing

Run tests with pytest:
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_scoring.py
```

## Deployment

### Using Docker

1. **Build and run with Docker Compose:**
   ```bash
   docker-compose up -d
   ```

2. **Initialize database:**
   ```bash
   docker-compose exec web python deployment/init_db.py
   ```

3. **View logs:**
   ```bash
   docker-compose logs -f web
   ```

### Manual Deployment

1. **Set up production environment:**
   ```bash
   export DEBUG=False
   export DATABASE_URL=postgresql://user:pass@host:5432/dbname
   ```

2. **Run database migrations:**
   ```bash
   python deployment/run_migrations.py
   ```

3. **Start with production server:**
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
   ```

### Environment Variables

Ensure all required environment variables are set (see `.env.example`):
- WhatsApp Business API credentials
- OpenAI API key
- Database connection string
- Google Sheets credentials (optional)

## License

[Your License Here]

## Support

For issues and questions, please open an issue in the repository.
