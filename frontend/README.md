# HireReady Frontend

React-based frontend for the HireReady job readiness assessment system.

## Quick Start

### Development Mode

```bash
# Install dependencies (if not already done)
npm install

# Start development server
npm run dev
```

The app will run at http://localhost:5173

### Environment Setup

Create `.env` file:
```
VITE_API_URL=http://localhost:8000
```

## Features

- **CV Upload**: Drag-and-drop or paste CV text with role selection
- **Interactive Interview**: Real-time Q&A with AI-powered questions
- **Live Feedback**: Instant grading and suggestions
- **Comprehensive Report**: Detailed analysis with gap assessment and learning resources

## Project Structure

```
src/
├── components/
│   ├── CVUpload.jsx       # CV upload interface
│   ├── Interview.jsx      # Live interview Q&A
│   └── Report.jsx         # Final assessment report
├── api.js                 # Backend API integration
├── App.jsx                # Main application
└── index.css              # Global styles
```

## Tech Stack

- **Framework**: React 18
- **Build Tool**: Vite
- **Styling**: Vanilla CSS with CSS Variables
- **API**: Fetch API for backend communication

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build

## Design Features

- 🎨 Modern dark theme with glassmorphism
- 💫 Smooth animations and transitions
- 📱 Fully responsive design
- ♿ Accessible UI components

## Backend Integration

Ensure the backend API is running at the configured `VITE_API_URL` (default: http://localhost:8000).

Start backend:
```bash
cd ../backend
python main.py
```

## Development

The frontend uses React hooks for state management and includes:
- Step-based navigation (Upload → Interview → Report)
- Real-time API communication
- Error handling and loading states
- Progress tracking

## Building for Production

```bash
npm run build
```

Output will be in the `dist/` directory.

## Notes

- The frontend expects CORS to be enabled on the backend
- All PII is automatically redacted by the backend before storage
- Interview questions are generated in real-time by Google Gemini

## License

Academic Use - AIOT Assignment Project
