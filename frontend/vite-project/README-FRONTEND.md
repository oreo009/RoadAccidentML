# 🚀 AI Accident Risk Prediction System - Frontend

A modern, premium React-based frontend for an AI-powered accident risk prediction system. Built with cutting-edge technologies for optimal performance and stunning UI/UX.

## ✨ Features

### 🎨 Modern Design
- **Dark Theme with Glassmorphism** - Premium, modern aesthetic with blur effects
- **Smooth Gradient Animations** - Blue, purple, and neon color schemes
- **Fully Responsive** - Desktop, tablet, and mobile optimized
- **Micro-interactions** - Hover effects, smooth transitions, and engaging animations

### 📊 Core Functionality
- **Real-time Prediction** - AI-based accident risk analysis
- **Interactive Dashboard** - Live metrics and statistics
- **Risk Indicator** - Speedometer-style risk gauge visualization
- **Data Charts** - Risk trends and contributing factors analysis
- **Smart Recommendations** - AI-powered safety suggestions

### 🎯 Key Sections

1. **Hero Section** - Eye-catching landing page with particle animation
2. **Navbar** - Responsive navigation with logo and menu
3. **Dashboard** - Comprehensive metrics display with live data
4. **Input Panel** - Intuitive form for condition input
5. **Result Panel** - Risk score display with recommendations
6. **Alert System** - Toast notifications for real-time alerts
7. **Charts** - Recharts-based data visualization
8. **Footer** - Professional footer with links and social media

## 🛠️ Tech Stack

- **React 19** - Latest React with hooks
- **Vite** - Lightning-fast build tool
- **Tailwind CSS** - Utility-first CSS framework
- **Framer Motion** - Smooth JavaScript animations
- **Recharts** - Responsive chart library
- **Axios** - HTTP client for API calls
- **Lucide React** - Beautiful icon library
- **React Hot Toast** - Elegant notifications

## 📋 Prerequisites

- Node.js 16+ 
- npm or yarn
- Backend API running on `http://localhost:5000`

## 🚀 Installation & Setup

### 1. Install Dependencies
```bash
cd frontend/vite-project
npm install --legacy-peer-deps
```

### 2. Start Development Server
```bash
npm run dev
```
The frontend will be available at `http://localhost:5173`

### 3. Build for Production
```bash
npm run build
```

### 4. Preview Production Build
```bash
npm run preview
```

## 📂 Project Structure

```
src/
├── components/
│   ├── Navbar.jsx              # Navigation bar
│   ├── Hero.jsx                # Landing page with animations
│   ├── InputPanel.jsx          # Prediction input form
│   ├── ResultPanel.jsx         # Results and recommendations
│   ├── RiskIndicator.jsx       # Speedometer risk visualization
│   ├── DashboardCards.jsx      # Metrics cards and charts
│   └── Footer.jsx              # Footer section
├── pages/
│   └── DashboardPage.jsx       # Main dashboard page
├── App.jsx                      # Root component
├── main.jsx                     # Entry point
├── index.css                    # Global styles
└── assets/                      # Static assets
```

## 🎯 API Integration

The frontend connects to the backend API at `http://localhost:5000/predict`

### Request Format
```json
{
  "trafficLevel": 5,
  "weather": "clear",
  "timeOfDay": "day",
  "roadType": "highway",
  "speed": 60
}
```

### Response Format
```json
{
  "riskScore": 42,
  "trafficImpact": 50,
  "weatherImpact": 10,
  "speedImpact": 20,
  "timeImpact": 15
}
```

## 🎨 Design Features

### Glassmorphism Effects
- Semi-transparent cards with backdrop blur
- Subtle gradient overlays
- Glowing borders on hover

### Color Scheme
- **Primary**: Blue (#3B82F6)
- **Secondary**: Purple (#A855F7)
- **Accent**: Pink (#EC4899)
- **Background**: Black (#000000)
- **Text**: White with variable opacity

### Animations
- Particle background effects
- Smooth page transitions
- Micro-interactions on buttons and cards
- Floating animations on elements
- Animated number counters
- Loading spinners

## 📱 Responsive Breakpoints

- **Mobile**: < 640px
- **Tablet**: 640px - 1024px
- **Desktop**: 1024px+

All components are fully optimized for each breakpoint.

## 🔄 State Management

The app uses React's built-in `useState` and `useEffect` hooks for state management. For larger apps, consider Redux or Zustand.

## 🛡️ Error Handling

- Network error fallback with mock data
- Form validation with error messages
- Try-catch blocks for API calls
- User-friendly toast notifications

## 🚨 Mock Data Fallback

If the backend is unavailable, the frontend automatically generates mock predictions based on the input parameters, allowing for uninterrupted testing.

## 🌐 Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers (iOS Safari, Chrome Mobile)

## 📊 Performance Optimization

- React 19 automatic batching
- Framer Motion GPU-accelerated animations
- Optimized chart rendering
- Lazy component loading
- Image optimization

## 🔐 Security

- Environment variables for API endpoints
- CORS handling with axios
- Input validation on forms
- XSS protection with React's built-in security

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Check and kill process on port 5173
lsof -i :5173
kill -9 <PID>
```

### Dependencies Issue
```bash
rm -rf node_modules package-lock.json
npm install --legacy-peer-deps
```

### Hot Module Replacement Not Working
```bash
npm run dev -- --host
```

## 📝 Environment Variables

Create a `.env` file in the project root:
```
VITE_API_URL=http://localhost:5000
```

Then use in your code:
```javascript
const apiUrl = import.meta.env.VITE_API_URL;
```

## 🚀 Deployment

### Vercel
```bash
npm i -g vercel
vercel
```

### Netlify
```bash
npm i -g netlify-cli
netlify deploy --prod --dir=dist
```

### Docker
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install --legacy-peer-deps
COPY . .
RUN npm run build
EXPOSE 5173
CMD ["npm", "run", "dev"]
```

## 📚 Additional Resources

- [React Documentation](https://react.dev)
- [Tailwind CSS Docs](https://tailwindcss.com)
- [Framer Motion Docs](https://www.framer.com/motion)
- [Recharts Docs](https://recharts.org)
- [Lucide Icons](https://lucide.dev)

## 🤝 Contributing

Contributions are welcome! Please follow the existing code style and component structure.

## 📄 License

This project is part of the AI Accident Risk Prediction System. All rights reserved.

## 👨‍💻 Author

Built with ❤️ for safer roads.

---

**Ready to predict accidents? Start the dev server and get going! 🚀**
