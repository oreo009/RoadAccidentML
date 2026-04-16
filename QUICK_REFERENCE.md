# 🚀 Quick Reference Guide

## One-Line Commands

### Setup & Installation
```bash
# Full setup from scratch
cd frontend/vite-project && npm install --legacy-peer-deps && cd ../../backend && npm install

# Start frontend
cd frontend/vite-project && npm run dev

# Start backend
cd backend && npm start
```

### Development
```bash
# Build frontend for production
npm run build

# Lint frontend code
npm run lint

# Format code
npx prettier --write "src/**/*.{js,jsx,css}"
```

## File Locations

| File | Purpose | Location |
|------|---------|----------|
| Main App | Root component | `src/App.jsx` |
| Pages | Page components | `src/pages/` |
| Components | Reusable components | `src/components/` |
| Styles | Global CSS | `src/index.css` |
| Config | Tailwind config | `tailwind.config.js` |
| Server | Backend server | `backend/server.js` |
| API Docs | API reference | `BACKEND_API.md` |

## Component Tree

```
App.jsx
├── Navbar.jsx
├── Hero.jsx (or)
└── DashboardPage.jsx
    ├── DashboardCards.jsx
    │   ├── Top metric cards
    │   └── Charts (LineChart, BarChart)
    ├── InputPanel.jsx
    │   └── Form inputs & validation
    ├── ResultPanel.jsx
    │   └── RiskIndicator.jsx
    ├── Info cards
    └── Footer.jsx
```

## Common Tasks

### Add New Component
```javascript
// components/YourComponent.jsx
import { motion } from "framer-motion";

export default function YourComponent() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="bg-gradient-to-br from-blue-500/10 to-purple-500/10 border border-white/10 rounded-xl p-6"
    >
      {/* Component content */}
    </motion.div>
  );
}
```

### Make API Call
```javascript
import axios from 'axios';

const callAPI = async (data) => {
  try {
    const response = await axios.post('http://localhost:5000/predict', data);
    return response.data;
  } catch (error) {
    console.error('API error:', error);
  }
};
```

### Add Animation
```javascript
import { motion } from "framer-motion";

<motion.div
  initial={{ opacity: 0, y: 20 }}
  animate={{ opacity: 1, y: 0 }}
  transition={{ duration: 0.6, delay: 0.2 }}
>
  Content
</motion.div>
```

### Add Tailwind Styling
```jsx
<div className="
  bg-gradient-to-br from-blue-500/10 to-purple-500/10
  border border-white/10
  rounded-xl
  p-6
  backdrop-blur-md
  hover:border-blue-500/30
  transition
">
  Content
</div>
```

## Port Configuration

| Service | Port | URL |
|---------|------|-----|
| Frontend (Dev) | 5173 | http://localhost:5173 |
| Frontend (Preview) | 4173 | http://localhost:4173 |
| Backend API | 5000 | http://localhost:5000 |
| AI Service | 8000 | http://localhost:8000 |

## Environment Variables

### Frontend (.env.local)
```
VITE_API_URL=http://localhost:5000
VITE_DEBUG_MODE=false
```

### Backend (.env)
```
PORT=5000
NODE_ENV=development
```

## API Reference (Quick)

### POST /predict
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"trafficLevel": 5, "weather": "rainy", "timeOfDay": "evening", "roadType": "urban", "speed": 45}'
```

### Response
```json
{
  "riskScore": 65,
  "trafficImpact": 50,
  "weatherImpact": 60,
  "speedImpact": 30,
  "timeImpact": 67
}
```

## Dependencies at a Glance

| Package | Version | Use |
|---------|---------|-----|
| react | 19.2.4 | UI library |
| vite | 8.0.4 | Build tool |
| tailwindcss | 3.4.1 | Styling |
| framer-motion | 12.38.0 | Animations |
| recharts | 3.8.1 | Charts |
| axios | 1.14.0 | HTTP client |
| lucide-react | 0.340.0 | Icons |
| react-hot-toast | 2.6.0 | Notifications |
| express | Latest | Web server |

## CSS Classes Quick Reference

### Layout
```
flex gap-4           - Flexbox with gap
grid grid-cols-3     - 3-column grid
container mx-auto    - Max-width container
```

### Colors
```
bg-black             - Black background
text-white           - White text
text-white/60        - White at 60% opacity
```

### Styling
```
rounded-xl           - Large border radius
border border-white/10 - Subtle border
backdrop-blur-md     - Glass effect
shadow-lg            - Large shadow
```

### Responsive
```
sm:flex              - Flex on small screens
md:grid-cols-2       - 2 columns on medium
lg:w-1/2             - Half width on large
```

### Animations
```
hover:scale-105      - Scale on hover
transition           - Smooth transition
animate-spin         - Spinning animation
```

## Keyboard Shortcuts

| Action | Shortcut |
|--------|----------|
| Format Code | Ctrl+Shift+P > Format |
| Terminal | Ctrl+` |
| Command Palette | Ctrl+Shift+P |
| Quick Open | Ctrl+P |
| Full Screen | F11 |

## Git Commands

```bash
# Check status
git status

# Add all changes
git add .

# Commit changes
git commit -m "feat: description"

# Push to remote
git push origin main

# Pull latest
git pull origin main
```

## Common Errors & Fixes

| Error | Solution |
|-------|----------|
| Port in use | `taskkill /PID <PID> /F` |
| Dependencies error | `npm install --legacy-peer-deps` |
| Build fails | `rm -rf node_modules && npm install` |
| CORS error | Check backend CORS config |
| API not responding | Verify backend server is running |

## Performance Tips

✅ Use React.memo for expensive components
✅ Implement code splitting with dynamic imports
✅ Optimize images with appropriate formats
✅ Minimize unnecessary re-renders
✅ Use CSS classes instead of inline styles
✅ Implement lazy loading for routes
✅ Cache API responses

## Debug Tricks

```javascript
// Log component renders
console.log('Component rendered', props);

// Check API response
axios.post(...).then(res => console.log(res.data));

// Check state changes
console.log('State:', state);

// Measure performance
console.time('operation');
// ... code ...
console.timeEnd('operation');
```

## Resources

📖 [React Docs](https://react.dev)
📖 [Vite Docs](https://vitejs.dev)
🎨 [Tailwind CSS](https://tailwindcss.com/docs)
✨ [Framer Motion](https://www.framer.com/motion/)
📊 [Recharts](https://recharts.org)
📚 [Express.js](https://expressjs.com)

## Helpful Links

🔗 [Project Repository](.)
📄 [README](./README.md)
📘 [Setup Guide](./SETUP_GUIDE.md)
🔌 [API Documentation](./BACKEND_API.md)

---

**Need more help? Check the full documentation files!** 📚
