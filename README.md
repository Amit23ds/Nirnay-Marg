# NirnayMarg - Court Judgment to Action Plan Converter

An AI-Powered system to convert court judgments into verified action plans for government departments.

## Features

- 📄 **PDF Upload** - Upload court judgment PDFs (digital or scanned)
- 🤖 **AI Extraction** - Automatic extraction of key information using OpenAI
- ✅ **Human Verification** - Human-in-the-loop review with approve/edit/reject
- 📊 **Dashboard** - Track only verified and approved action plans
- 🏛️ **Government Integration** - Built for CCMS and government department workflows

## Quick Start

### Prerequisites

- Docker and Docker Compose (recommended)
- OR Node.js 18+ and Python 3.11+
- OpenAI API Key

### Option 1: Using Docker Compose (Recommended)

```bash
# Clone and navigate
cd nirnay-marg

# Setup environment
cp backend/.env.example backend/.env

# Add your OpenAI API key to backend/.env
# Edit: OPENAI_API_KEY=your_key_here

# Start services
docker-compose up -d

# Access application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Option 2: Manual Setup

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your settings

# Setup database (PostgreSQL must be running)
psql -U postgres -f ../init.sql

# Run backend
uvicorn main:app --reload
# Backend runs at http://localhost:8000
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
# Frontend runs at http://localhost:3000
```

#### Database Setup (Local)

```bash
# Install PostgreSQL if not already installed
# Then run:
psql -U postgres -f init.sql

# Or manually:
psql -U postgres
CREATE DATABASE nirnay_marg;
CREATE USER nirnay_user WITH PASSWORD 'nirnay_pass';
GRANT ALL PRIVILEGES ON DATABASE nirnay_marg TO nirnay_user;
```

### System Requirements

For OCR support with scanned PDFs:
- **Tesseract OCR**: `brew install tesseract` (Mac) or `apt-get install tesseract-ocr` (Ubuntu)
- **Poppler Utils**: `brew install poppler` (Mac) or `apt-get install poppler-utils` (Ubuntu)

## API Documentation

### Access API Docs
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

**Upload**
```
POST /api/upload/judgment - Upload court judgment PDF
GET /api/upload/status/{case_record_id} - Check processing status
```

**Extraction**
```
GET /api/extraction/{case_record_id} - Get extracted data
PUT /api/extraction/{case_record_id}/field/{field_id} - Update extracted field
```

**Verification**
```
GET /api/verification/pending - Get cases pending verification
GET /api/verification/{case_record_id} - Get verification package
POST /api/verification/{case_record_id}/submit - Submit verification
```

**Dashboard**
```
GET /api/dashboard/stats - Get dashboard statistics
GET /api/dashboard/action-plans - Get approved action plans
GET /api/dashboard/department/{dept} - Department-specific view
GET /api/dashboard/export/{case_record_id} - Export case as JSON
```

## Project Structure

```
nirnay-marg/
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── requirements.txt        # Python dependencies
│   ├── .env.example           # Environment template
│   ├── database/
│   │   ├── connection.py      # Database connection
│   │   └── models.py          # SQLAlchemy models
│   ├── services/
│   │   ├── pdf_parser.py      # PDF parsing (PyMuPDF + OCR)
│   │   ├── ai_extractor.py    # OpenAI extraction
│   │   ├── action_plan_generator.py
│   │   └── confidence_scorer.py
│   ├── api/
│   │   ├── upload.py
│   │   ├── extraction.py
│   │   ├── verification.py
│   │   └── dashboard.py
│   └── schemas/
│       └── pydantic_models.py # Request/response schemas
│
├── frontend/
│   ├── package.json           # npm dependencies
│   ├── public/
│   │   └── index.html        # HTML entry point
│   └── src/
│       ├── App.js            # Main React component
│       ├── index.js          # React entry
│       ├── index.css         # Styles
│       ├── api/              # API client functions
│       ├── components/       # React components
│       └── pages/            # Page components
│
├── docker-compose.yml         # Docker orchestration
├── init.sql                   # Database initialization
└── README.md                  # This file
```

## Workflow

### 1. Upload Judgment (UploadPage)
- User uploads court judgment PDF
- System validates file (PDF only, max 50MB)
- Judgment is saved and processing begins

### 2. PDF Processing (Background)
- **PDF Parsing**: Extract text using PyMuPDF or Tesseract OCR for scanned documents
- **AI Extraction**: OpenAI GPT-4 extracts structured data:
  - Case number, title, court name
  - Parties (petitioner/respondent)
  - Key directions and deadlines
  - Appeal information
  - Penalties/compensation
- **Confidence Scoring**: Calculate confidence for each field
- **Action Plan Generation**: Generate action plans based on directions

### 3. Review Extracted Data (ReviewPage)
- Show extracted information with confidence scores
- Display source text snippets
- User can approve/edit/reject individual fields
- Compare with PDF

### 4. Verification (VerificationPage)
- User enters reviewer details (name, department)
- Review and verify:
  - Extracted information from Step 2
  - Generated action plans
  - Approve/edit/reject decisions
- Submit verification

### 5. Dashboard (DashboardPage)
- **Show only verified/approved action plans**
- Filter by:
  - Department
  - Priority (Critical/High/Medium/Low)
  - Status
  - Date range
- Charts and analytics
- Deadline tracking
- Department-specific views

## Demo Mode

If OpenAI API key is not configured or unavailable:
- System automatically uses mock data for demonstration
- Shows realistic sample court judgments and action plans
- All functionality works normally
- Warning displayed: "AI service unavailable - using demo mode"

## Configuration

### Environment Variables

**Backend** (backend/.env):
```
DATABASE_URL=postgresql://nirnay_user:nirnay_pass@localhost:5432/nirnay_marg
OPENAI_API_KEY=sk-... (get from openai.com)
SECRET_KEY=your-secret-key-min-32-chars
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=52428800
ALLOWED_ORIGINS=http://localhost:3000
```

**Frontend** (frontend/.env):
```
REACT_APP_API_URL=http://localhost:8000
```

## Technologies

### Backend
- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM with async support
- **PostgreSQL** - Database
- **PyMuPDF** - PDF text extraction
- **pytesseract** - OCR for scanned PDFs
- **OpenAI** - AI extraction (GPT-4/GPT-3.5-turbo)

### Frontend
- **React 18** - UI framework
- **React Router** - Navigation
- **Axios** - HTTP client
- **Recharts** - Charts and visualizations
- **react-hot-toast** - Notifications
- **Tailwind-like CSS** - Styling

## Common Issues

### 1. OCR Not Working
```bash
# Install Tesseract
Mac: brew install tesseract
Ubuntu: apt-get install tesseract-ocr

# Install Poppler
Mac: brew install poppler
Ubuntu: apt-get install poppler-utils
```

### 2. Database Connection Failed
```bash
# Check PostgreSQL is running
# Verify DATABASE_URL in .env
# Ensure database exists
psql -U nirnay_user -d nirnay_marg
```

### 3. OpenAI API Errors
- Check API key in .env
- Verify API quota/credits at openai.com
- System falls back to mock data if unavailable

### 4. CORS Errors
- Ensure ALLOWED_ORIGINS in backend/.env includes frontend URL
- For Docker: should be http://localhost:3000

## Development

### Run Backend in Development Mode
```bash
cd backend
uvicorn main:app --reload
```

### Run Frontend in Development Mode
```bash
cd frontend
npm start
```

### Database Migrations
```bash
# Alembic is configured but not used by default
# Models auto-create tables on startup
# For migrations:
alembic init alembic
alembic revision --autogenerate -m "message"
alembic upgrade head
```

## Production Deployment

### Using Docker
```bash
docker-compose build
docker-compose up -d
```

### Manual Deployment
- Set `REACT_APP_API_URL` to production API URL
- Use production database
- Set secure SECRET_KEY
- Configure HTTPS/SSL
- Use production-grade PostgreSQL
- Run Gunicorn for Python: `gunicorn main:app`

## Testing

### Mock Data
The system includes mock data for testing without OpenAI API:
- 2 sample court judgments (Writ Petition, Environmental Case)
- Complete action plans for each
- Activate by not setting OPENAI_API_KEY

## License

Government of India - NirnayMarg Initiative

## Support

For issues and questions:
1. Check API documentation: http://localhost:8000/docs
2. Review sample API calls
3. Check application logs
4. Verify all prerequisites are installed

## Roadmap

- [ ] Multiple language support (Hindi, Regional Languages)
- [ ] Advanced ML models for extraction
- [ ] Integration with CCMS API
- [ ] Bulk upload and batch processing
- [ ] Advanced reporting and analytics
- [ ] Email notifications
- [ ] User authentication and roles
- [ ] Mobile app support
