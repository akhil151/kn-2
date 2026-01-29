# 🌱 Outcome-Driven Environmental Impact Tracker

A comprehensive sustainability platform with authentication, MongoDB persistence, and AI-powered insights.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- MongoDB (local or Atlas)
- Gemini API Key (optional but recommended)

### Backend Setup

1. **Install Dependencies**
```bash
cd backend
pip install -r requirements.txt
```

2. **Environment Configuration**
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. **Required Environment Variables**
```env
MONGODB_URI=mongodb://localhost:27017/impact_tracker
JWT_SECRET_KEY=your-256-bit-secret-key-here
GEMINI_API_KEY=your-gemini-api-key  # Optional but recommended
```

4. **Start Backend**
```bash
python main.py
```
Backend runs on http://localhost:8001

### Frontend Setup

1. **Install Dependencies**
```bash
cd frontend
npm install
```

2. **Environment Configuration**
```bash
cp .env.example .env
# Edit .env with your backend URL
```

3. **Start Frontend**
```bash
npm run dev
```
Frontend runs on http://localhost:5173

## 🔐 Authentication System

### User Types
- **Individual User**: Personal sustainability tracking
- **Organization User**: Team/company-wide impact measurement

### Features
- JWT-based authentication
- Optional authentication (works anonymously)
- Password hashing with bcrypt
- Token management with auto-refresh

## 📊 Data Architecture

### Collections
- `users` - Authentication and user profiles
- `organizations` - Organization metadata
- `impact_records` - Calculated environmental impacts
- `committed_actions` - User action commitments

### Data Flow
1. User inputs consumption data
2. System calculates emissions using standard factors
3. AI generates contextual insights (with fallback)
4. Results persist to MongoDB (if authenticated)
5. Action commitments tracked per user

## 🤖 AI Integration

### Gemini AI Features
- Context-aware explanations
- User-type specific insights
- Weather-informed analysis
- Graceful fallback to rule-based logic

### Fallback Behavior
- System works completely without AI
- Deterministic insights if Gemini unavailable
- No UI blocking on AI failures

## 🏗️ Architecture

### Backend (FastAPI)
- RESTful API with automatic docs
- Beanie ODM for MongoDB
- JWT authentication middleware
- CORS enabled for frontend

### Frontend (React + Vite)
- Context-based state management
- Responsive Tailwind CSS design
- Progressive authentication UX
- Real-time calculation updates

### Database (MongoDB)
- Flexible document storage
- User data isolation
- Aggregation for organization metrics
- Indexed queries for performance

## 🚀 Deployment

### Production Environment Variables

#### Backend (.env)
```env
MONGODB_URI=mongodb+srv://user:pass@cluster.mongodb.net/impact_tracker
JWT_SECRET_KEY=your-production-256-bit-key
GEMINI_API_KEY=your-gemini-key
NODE_ENV=production
PORT=8001
```

#### Frontend (.env)
```env
VITE_BACKEND_URL=https://your-api-domain.com
```

### MongoDB Atlas Setup
1. Create cluster at mongodb.com
2. Get connection string
3. Update MONGODB_URI in backend/.env

### Gemini API Setup
1. Visit https://aistudio.google.com
2. Create API key
3. Update GEMINI_API_KEY in backend/.env

### Deployment Options

#### Option 1: Railway/Render
```bash
# Backend: Deploy to Railway with MongoDB Atlas
# Frontend: Deploy to Vercel/Netlify with backend URL
```

#### Option 2: Docker
```bash
# Docker files included in project root
docker-compose up -d
```

## 🧪 Testing

### Manual Testing Checklist

1. **Authentication Flow**
   - [ ] Individual signup works
   - [ ] Organization signup with member count
   - [ ] Login/logout functionality
   - [ ] Anonymous usage (no account)

2. **Core Features**
   - [ ] Manual input → calculation → results
   - [ ] PDF upload → extraction → calculation
   - [ ] Action commitment → progress tracking
   - [ ] Navigation between all pages

3. **AI Integration**
   - [ ] AI insights appear in Context page
   - [ ] System works with invalid/missing API key
   - [ ] Fallback insights display correctly

4. **Data Persistence**
   - [ ] User data persists after login/logout
   - [ ] Organization vs individual data separation
   - [ ] Action progress saved correctly

### API Testing
```bash
# Test API endpoints
curl http://localhost:8001/
curl -X POST http://localhost:8001/auth/signup -d '{...}'
curl -X POST http://localhost:8001/calculate -d '{...}'
```

## 📐 Calculation Methods

### Emission Factors (India)
- Electricity: 0.82 kg CO₂/kWh (national grid average)
- Transport: Car 0.12 kg/km, Bike 0.08 kg/km, Public 0.04 kg/km
- AC: Additional factor based on hours and efficiency
- Waste: Methane factor by waste type

### Organization Logic
- Aggregates individual inputs
- Normalizes by member count for comparisons
- No individual tracking (privacy-focused)

## 🔧 Configuration

### Feature Flags (Backend)
```python
# In main.py - customize as needed
ENABLE_AI = True  # Disable for faster deployment
REQUIRE_AUTH = False  # Set True to force login
ENABLE_PDF = True  # Disable PDF upload if problematic
```

### UI Customization (Frontend)
```css
/* In index.css - update branding */
:root {
  --primary-color: #10b981;  /* Green theme */
  --secondary-color: #3b82f6; /* Blue accents */
}
```

## 🆘 Troubleshooting

### Common Issues

1. **MongoDB Connection Failed**
   - Check MONGODB_URI format
   - Verify network access (Atlas IP whitelist)
   - Ensure database name exists

2. **AI Insights Not Showing**
   - Check GEMINI_API_KEY is valid
   - Verify API quota not exceeded
   - System will fallback automatically

3. **Authentication Issues**
   - Verify JWT_SECRET_KEY is set
   - Check token expiration (30 min default)
   - Clear localStorage if persistent issues

4. **PDF Upload Fails**
   - Check file size (< 10MB)
   - Verify file format (PDF/image)
   - Extraction may fail on complex bills

### Logs
```bash
# Backend logs
python main.py  # Check console output

# Frontend logs
# Check browser console for errors
```

## 📋 Production Checklist

- [ ] Environment variables set correctly
- [ ] MongoDB connection string updated
- [ ] JWT secret key changed from default
- [ ] CORS origins configured for production domain
- [ ] Gemini API key valid and quota sufficient
- [ ] Frontend build process works
- [ ] All API endpoints accessible
- [ ] Authentication flow tested
- [ ] Data persistence verified

## 🎯 Key Features

✅ **Authentication**: JWT-based with organization support  
✅ **Database**: MongoDB with Beanie ODM  
✅ **AI Integration**: Gemini API with fallback  
✅ **PDF Processing**: Bill data extraction  
✅ **Real-time Calculations**: Immediate impact feedback  
✅ **Progress Tracking**: Action commitment system  
✅ **Responsive Design**: Mobile-first interface  
✅ **Anonymous Usage**: Works without account  
✅ **Error Handling**: Graceful degradation  
✅ **Type Safety**: Pydantic models and TypeScript  

## 🔮 Future Enhancements

- Multi-language support
- Carbon offset marketplace integration
- Team collaboration features
- Advanced analytics dashboard
- Mobile app (React Native)
- Third-party integrations (smart meters, etc.)

---

**Built for hackathon demo and production deployment** 🚀