# Future Wallet - Phase 1 Web Application

A comprehensive financial modeling and simulation platform with a modern web interface.

## Color Scheme

- **Dark Background**: #1B211A
- **Olive Green**: #628141
- **Light Green**: #8BAE66
- **Beige**: #EBD5AB

## Architecture

### Backend (FastAPI)
- RESTful API for financial simulations
- Real-time simulation execution
- Snapshot management
- Validation framework
- Port: 8000

### Frontend (React + Vite)
- Interactive dashboard
- Real-time charts with Recharts
- Simulation configuration
- Visual metrics display
- Port: 3000

## Setup Instructions

### Prerequisites
- Python 3.9+
- Node.js 18+
- npm or yarn

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
pip install -e ..
```

3. Start the FastAPI server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install npm dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The application will be available at `http://localhost:3000`

## API Endpoints

### Simulations
- `POST /simulations` - Create and run a new simulation
- `GET /simulations/{id}` - Get simulation details
- `GET /simulations/{id}/report` - Get detailed report

### Snapshots
- `POST /simulations/{id}/snapshots` - Create snapshot
- `GET /snapshots` - List all snapshots
- `GET /snapshots/{id}` - Get snapshot details
- `POST /snapshots/{id}/branches` - Create branch from snapshot

### Validation
- `GET /validation` - Run system validation
- `GET /health` - Health check endpoint

## Features

### Dashboard
- Real-time net worth tracking
- Credit score monitoring
- Financial vibe indicator
- Risk assessment
- Interactive charts

### Simulation Builder
- Configure date range
- Set initial financial state
- Define assets and liabilities
- Multi-currency support
- Deterministic seeding

### Reporting
- Comprehensive financial metrics
- Finality score
- Health score
- Risk analysis
- Asset valuations

## Development

### Backend Development
```bash
cd backend
uvicorn main:app --reload
```

### Frontend Development
```bash
cd frontend
npm run dev
```

### Building for Production

Frontend:
```bash
npm run build
npm run preview
```

## Technology Stack

### Backend
- **FastAPI**: Modern Python web framework
- **Pydantic**: Data validation
- **Uvicorn**: ASGI server
- **CORS**: Cross-origin support

### Frontend
- **React 18**: UI framework
- **Vite**: Build tool
- **Recharts**: Data visualization
- **Axios**: HTTP client
- **Lucide React**: Icons

## Project Structure

```
future-wallet/
├── backend/
│   ├── main.py              # FastAPI application
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Header.jsx
│   │   │   ├── SimulationForm.jsx
│   │   │   ├── NetWorthChart.jsx
│   │   │   └── VibeIndicator.jsx
│   │   ├── App.jsx          # Main app component
│   │   ├── App.css          # Styles
│   │   ├── index.css        # Global styles
│   │   └── main.jsx         # Entry point
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
└── future_wallet/          # Core engine (existing)
    ├── core/
    ├── currency/
    ├── assets/
    ├── memory/
    ├── branching/
    ├── reporting/
    └── validation/
```

## Usage Example

1. Start both backend and frontend servers
2. Navigate to `http://localhost:3000`
3. Click "New Simulation" in the header
4. Configure your simulation parameters:
   - Start and end dates
   - Initial cash amounts
   - Liabilities
   - Credit score
5. Click "Create Simulation"
6. View results in the interactive dashboard

## Future Enhancements (Phase 2+)

- [ ] User authentication
- [ ] Database persistence
- [ ] Advanced asset management
- [ ] Scenario comparison tools
- [ ] Export reports (PDF, CSV)
- [ ] Real-time collaboration
- [ ] Advanced charting options
- [ ] Mobile responsive design improvements

## License

MIT License

## Support

For issues or questions, please open an issue on GitHub.
