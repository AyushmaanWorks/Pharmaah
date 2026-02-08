# 🎨 Frontend Dashboard Setup Guide

Complete guide to running the Pharma Intelligence Dashboard frontend.

## 📁 Project Structure

```
frontend/
├── src/
│   ├── main.jsx              # Entry point
│   ├── Dashboard.jsx         # Main dashboard component
│   └── index.css             # Tailwind CSS
├── index.html                # HTML template
├── package.json              # Dependencies
├── vite.config.js           # Vite configuration
├── tailwind.config.js       # Tailwind configuration
└── postcss.config.js        # PostCSS configuration
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Start Development Server

```bash
npm run dev
```

The dashboard will be available at: **http://localhost:3000**

### 3. Start Backend API

In a separate terminal:

```bash
# From project root directory
python api.py
```

The API will run at: **http://localhost:8000**

### 4. View Dashboard

Open your browser to: **http://localhost:3000**

## 📦 Production Build

```bash
# Build for production
npm run build

# Preview production build
npm run preview
```

## 🔧 Configuration

### API URL Configuration

Edit `Dashboard.jsx` if your API is on a different host:

```javascript
const API_BASE_URL = 'http://localhost:8000';  // Change this
```

### Port Configuration

Edit `vite.config.js` to change the dev server port:

```javascript
server: {
  port: 3000,  // Change this
}
```

## 🎯 Features

### Real-time Data
- ✅ Automatic data refresh
- ✅ Live statistics updates
- ✅ Dynamic filtering

### Search & Filters
- 🔍 Full-text search across insights
- 🎚️ Filter by impact level (Critical, High, Medium, Low)
- 🏷️ Filter by signal type
- 🏢 Filter by company

### Visualizations
- 📊 Key metrics dashboard
- 📈 Top companies bar charts
- 💊 Top drugs visualization
- 🎯 Ranked insights list

### Interactive Elements
- 🔗 Clickable links to source articles
- 📋 Company and drug tags
- ⚡ Recommended actions
- 🎨 Color-coded impact levels

## 🎨 Customization

### Theme Colors

Edit `tailwind.config.js` to customize colors:

```javascript
theme: {
  extend: {
    colors: {
      primary: '#3b82f6',
      secondary: '#10b981',
    }
  }
}
```

### Impact Level Colors

Edit `Dashboard.jsx` `getImpactColor()` function:

```javascript
const colors = {
  critical: 'bg-red-100 text-red-800',   // Change these
  high: 'bg-orange-100 text-orange-800',
  medium: 'bg-blue-100 text-blue-800',
  low: 'bg-green-100 text-green-800'
};
```

## 🐛 Troubleshooting

### "Failed to fetch" errors

**Problem**: Frontend can't connect to backend

**Solution**:
1. Ensure backend is running: `python api.py`
2. Check API_BASE_URL in Dashboard.jsx
3. Verify CORS is enabled in api.py

### Port already in use

**Problem**: Port 3000 is occupied

**Solution**:
```bash
# Kill process on port 3000
# Linux/Mac
lsof -ti:3000 | xargs kill -9

# Windows
netstat -ano | findstr :3000
taskkill /PID <PID> /F

# Or change port in vite.config.js
```

### Blank page after build

**Problem**: Production build shows blank page

**Solution**:
1. Check browser console for errors
2. Ensure API is accessible from production URL
3. Update API_BASE_URL for production environment

## 🌐 Deployment

### Deploy to Vercel

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
cd frontend
vercel
```

### Deploy to Netlify

```bash
# Build
npm run build

# Upload dist/ folder to Netlify
```

### Environment Variables

For production, create `.env`:

```
VITE_API_URL=https://your-api-domain.com
```

Then use in code:

```javascript
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
```

## 📱 Mobile Responsive

The dashboard is fully responsive and works on:
- 📱 Mobile phones
- 📱 Tablets
- 💻 Desktops
- 🖥️ Large monitors

## 🔐 Security Considerations

For production:

1. **Update CORS settings** in `api.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specific domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

2. **Use HTTPS** for API and frontend

3. **Add authentication** if needed

## 📊 Performance Tips

1. **Pagination**: Limit insights to 20-50 per page
2. **Lazy loading**: Load images/charts on scroll
3. **Caching**: Cache API responses in localStorage
4. **Debouncing**: Add debounce to search input

## 🆘 Support

Issues? Check:
1. Browser console for errors
2. Network tab for failed API calls
3. Backend logs for API errors

---

**Happy dashboarding! 📊🚀**
