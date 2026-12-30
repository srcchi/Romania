import { createRoot } from 'react-dom/client'
import '@fontsource/gentium-plus/400.css'
import '@fontsource/gentium-plus/400-italic.css'
import '@fontsource/gentium-plus/700.css'
import '@fontsource/source-sans-3/400.css'
import '@fontsource/source-sans-3/600.css'
import 'maplibre-gl/dist/maplibre-gl.css'
import './style.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(<App />)
