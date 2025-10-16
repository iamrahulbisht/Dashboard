# CodeCache Dashboard

A real-time monitoring dashboard for CodeCache proxy-cache service with beautiful UI, live updates, and comprehensive analytics.

## 🚀 Features

- **Real-time Updates**: Live data streaming via WebSocket
- **Beautiful UI**: Modern design with dark/light mode toggle
- **Responsive Design**: Works on desktop and mobile
- **Interactive Charts**: Real-time area charts with animations
- **File Management**: Recent files list with sorting and filtering
- **Statistics Cards**: Animated counters with sparkline charts
- **Docker Support**: Easy deployment with Docker Compose

## 📋 Requirements

- Node.js 16+ and npm
- Python 3.8+
- Docker and Docker Compose (optional)

## 🛠️ Quick Start

### Option 1: One-Click Start (Recommended)

```bash
# Run the startup script
start.bat
```

### Option 2: Manual Setup

#### Backend Setup

```bash
cd backend
pip install Flask Flask-SocketIO Flask-CORS requests
python app_final.py
```

The backend will be available at `http://localhost:5000`

#### Frontend Setup

```bash
cd frontend
npm install
npm start
```

The frontend will be available at `http://localhost:3000`

### Option 3: Docker

```bash
docker-compose up --build
```

## 📁 Project Structure

```
codecache-dashboard/
├── backend/
│   ├── app_final.py          # Main Flask application
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database operations
│   ├── proxy_server.py      # Proxy server logic
│   ├── lru_cache.py         # LRU cache implementation
│   ├── rate_limiter.py      # Rate limiting
│   ├── vulnerability_scanner.py # Security scanning
│   ├── precache_engine.py   # Pre-caching engine
│   ├── cleanup_analyzer.py  # Cache cleanup analysis
│   ├── requirements.txt     # Python dependencies
│   └── pyproject.toml       # Black formatter config
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Dashboard.jsx      # Main dashboard
│   │   │   ├── StatsCard.jsx      # Statistics cards
│   │   │   ├── RealtimeChart.jsx  # Real-time charts
│   │   │   ├── RecentFiles.jsx    # Recent files list
│   │   │   └── DarkModeToggle.jsx # Theme toggle
│   │   ├── App.js           # Main app component
│   │   └── index.js         # Entry point
│   ├── package.json         # Node dependencies
│   ├── .eslintrc.js         # ESLint configuration
│   └── .prettierrc          # Prettier configuration
├── docker-compose.yml       # Docker Compose setup
├── start.bat               # Windows startup script
└── README.md               # This file
```

## 🔧 API Endpoints

### REST API

- `GET /api/stats` - Get current cache statistics
- `GET /api/health` - Health check endpoint

### WebSocket Events

- `stats_update` - Real-time statistics updates (emitted every second)
- `connect` - Client connection event
- `disconnect` - Client disconnection event
- `request_stats` - Request current statistics

## 🎨 UI Components

### StatsCard
- Animated count-up numbers
- Sparkline mini-charts
- Hover effects and animations
- Color-coded themes

### RealtimeChart
- Area chart with gradient fills
- Real-time data updates
- Custom tooltips and legends
- Dark/light mode support

### RecentFiles
- Sortable file list
- File type icons and colors
- Real-time updates
- Responsive design

### DarkModeToggle
- Smooth theme transitions
- Animated toggle switch
- System preference detection

## 🐳 Docker Configuration

The project includes Docker configuration for easy deployment:

- **Backend**: Flask app with all dependencies
- **Frontend**: React app with nginx
- **Nginx**: Reverse proxy and static file serving

## 🧪 Development

### Code Quality

The project uses several tools for code quality:

- **ESLint**: JavaScript linting
- **Prettier**: Code formatting
- **Black**: Python code formatting
- **PropTypes**: React prop validation

### Running Tests

```bash
# Frontend tests
cd frontend
npm test

# Backend tests
cd backend
python -m pytest
```

### Code Formatting

```bash
# Format frontend code
cd frontend
npm run format

# Format backend code
cd backend
black .
```

## 📊 Data Model

The dashboard displays real-time cache statistics:

```javascript
{
  hits: number,           // Cache hits
  misses: number,         // Cache misses
  totalSize: number,      // Total cache size (MB)
  bandwidthSaved: number, // Bandwidth saved (MB)
  recentFiles: [          // Recent cached files
    {
      url: string,
      size: number,       // Size in KB
      timestamp: string
    }
  ],
  chartData: [            // Chart data points
    {
      time: string,
      hits: number,
      misses: number
    }
  ]
}
```

## 🎯 Features Implemented

### ✅ Core Requirements
- [x] React.js functional components with Hooks
- [x] Tailwind CSS with modern styling
- [x] Dark-mode toggle with smooth transitions
- [x] Responsive grid layout
- [x] Real-time WebSocket updates
- [x] Animated components and transitions
- [x] Docker configuration
- [x] Comprehensive documentation

### ✅ Advanced Features
- [x] Sparkline mini-charts in StatsCard
- [x] Neumorphic design elements
- [x] Advanced animations with Framer Motion
- [x] Interactive charts with Recharts
- [x] File sorting and filtering
- [x] Real-time data streaming
- [x] Code quality tools (ESLint, Prettier, Black)
- [x] PropTypes validation

## 🚀 Deployment

### Production Deployment

1. **Build the frontend**:
   ```bash
   cd frontend
   npm run build
   ```

2. **Deploy with Docker**:
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

3. **Configure environment variables**:
   ```bash
   cp backend/.env.example backend/.env
   # Edit .env with your configuration
   ```

## 🔧 Configuration

### Backend Configuration

Edit `backend/config.py` to customize:

- Cache size limits
- Database settings
- Rate limiting
- P2P sync settings

### Frontend Configuration

Edit `frontend/src/config.js` to customize:

- API endpoints
- WebSocket URLs
- Theme settings
- Chart configurations

## 📝 License

This project is licensed under the MIT License.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📞 Support

For support and questions:

- Create an issue on GitHub
- Check the documentation
- Review the troubleshooting guide

## 🎉 Acknowledgments

- React.js for the frontend framework
- Flask for the backend framework
- Recharts for beautiful charts
- Framer Motion for animations
- Tailwind CSS for styling