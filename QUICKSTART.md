# NirnayMarg - Quick Start Guide

## 🚀 Get Running in 5 Minutes

### Prerequisites
- Docker and Docker Compose installed
- OpenAI API key (optional - demo mode works without it)

### Option 1: Docker (Easiest)

```bash
# 1. Navigate to project
cd /Users/amitkumaryadav/Desktop/nirnay-marg

# 2. Create environment file
cp backend/.env.example backend/.env

# 3. Edit backend/.env and add OpenAI key (optional)
# Open backend/.env and set: OPENAI_API_KEY=sk-your-key-here

# 4. Start all services
docker-compose up

# 5. Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Documentation: http://localhost:8000/docs
```

**Wait for output:** After 30-60 seconds, you'll see:
```
✓ Backend ready on port 8000
✓ Frontend ready on port 3000
✓ Database initialized
```

### Option 2: Local Development

#### Terminal 1 - Start Database
```bash
# If PostgreSQL installed locally
psql -U postgres

# In psql:
\i /Users/amitkumaryadav/Desktop/nirnay-marg/init.sql
\q
```

#### Terminal 2 - Start Backend
```bash
cd /Users/amitkumaryadav/Desktop/nirnay-marg/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your OpenAI key

# Run server
uvicorn main:app --reload
# Backend ready at http://localhost:8000
```

#### Terminal 3 - Start Frontend
```bash
cd /Users/amitkumaryadav/Desktop/nirnay-marg/frontend

# Install dependencies
npm install

# Start development server
npm start
# Frontend ready at http://localhost:3000
```

## 📖 First Test

1. **Open Browser**: http://localhost:3000
2. **Click "Get Started"** or go to Upload page
3. **Upload a sample PDF**: Any PDF file will work (demo mode included)
4. **Watch Processing**: System shows:
   - 📄 Parsing PDF...
   - 🔍 Extracting text...
   - 🤖 AI Analysis...
   - 📋 Generating Action Plan...
   - ✅ Ready for Review

5. **Review Extracted Data**: See confidence scores and source snippets
6. **Verify Data**: Approve, edit, or reject fields
7. **View Dashboard**: See only approved action plans

## 🔑 API Testing

### With curl:
```bash
# Check health
curl http://localhost:8000/health

# Upload file
curl -X POST http://localhost:8000/api/upload/judgment \
  -F "file=@/path/to/document.pdf"

# Get extraction status
curl http://localhost:8000/api/upload/status/{case_record_id}

# Get dashboard stats
curl http://localhost:8000/api/dashboard/stats
```

### With Swagger UI:
Visit http://localhost:8000/docs and try endpoints interactively

## 💡 Key Features to Try

1. **PDF Upload** - Upload any PDF (digital or scanned)
2. **Auto Extraction** - See AI-extracted case information
3. **Confidence Scores** - Green (HIGH), Yellow (MEDIUM), Red (LOW)
4. **Action Plans** - Auto-generated compliance tasks
5. **Verification** - Approve/edit/reject workflow
6. **Dashboard** - View approved plans, filter by department/priority
7. **Export** - Download action plans as JSON

## ⚙️ Configuration

### Enable/Disable OCR for Scanned PDFs
Edit `backend/services/pdf_parser.py` line ~30:
```python
self.min_text_density = 100  # Lower = more likely to use OCR
```

### Change AI Model
Edit `backend/services/ai_extractor.py` line ~40:
```python
model="gpt-3.5-turbo"  # Change to "gpt-4" if available
```

### Database Connection
Edit `backend/.env`:
```
DATABASE_URL=postgresql://user:pass@localhost:5432/database
```

## 🆘 Troubleshooting

### Port Already in Use
```bash
# Kill process on port 3000
lsof -ti:3000 | xargs kill -9

# Kill process on port 8000
lsof -ti:8000 | xargs kill -9
```

### Database Connection Error
```bash
# Check PostgreSQL is running
psql -U postgres -d postgres -c "SELECT 1"

# Verify connection string in .env
DATABASE_URL=postgresql://nirnay_user:nirnay_pass@localhost:5432/nirnay_marg
```

### OpenAI API Error
- Check API key: http://openai.com/account/billing/overview
- App still works in demo mode without key
- No error, just uses mock data

### OCR Not Working
```bash
# Install Tesseract
brew install tesseract        # macOS
apt-get install tesseract-ocr # Ubuntu
choco install tesseract       # Windows

# Install Poppler
brew install poppler          # macOS
apt-get install poppler-utils # Ubuntu
```

### React Build Error
```bash
# Clear cache and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install
npm start
```

## 📚 Documentation

- **Full README**: Read `/Users/amitkumaryadav/Desktop/nirnay-marg/README.md`
- **API Docs**: Open http://localhost:8000/docs
- **Implementation Details**: Check `IMPLEMENTATION.md`

## 🎯 Next Steps

1. ✅ Application is running
2. ✅ Try uploading a PDF
3. ✅ Review extracted data
4. ✅ Verify and approve items
5. ✅ Check dashboard
6. Read full README for advanced features
7. Integrate with your database/systems

## 🔄 Development Workflow

### Adding a New Feature

1. **Backend**: Create route in `backend/api/`
2. **Frontend**: Create component in `frontend/src/components/`
3. **API Client**: Add function in `frontend/src/api/`
4. **Test**: Try in browser

### Common Tasks

**Add new extracted field type:**
- Update `backend/database/models.py`
- Update `backend/schemas/pydantic_models.py`
- Update AI prompt in `backend/services/ai_extractor.py`

**Add new action plan logic:**
- Update `backend/services/action_plan_generator.py`
- Update rules in `_determine_action_type()` method

**Add dashboard chart:**
- Add data fetch in `frontend/src/pages/DashboardPage.jsx`
- Use Recharts library for visualization

## 📞 Support

If something isn't working:
1. Check API: http://localhost:8000/health
2. Check logs in terminal
3. Verify environment variables in .env
4. Review error messages in browser console

## 🎉 You're Ready!

The application is fully functional and ready for development, testing, and deployment.

**Happy coding! 🚀**
