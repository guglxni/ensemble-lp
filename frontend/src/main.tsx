import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import '@fontsource-variable/space-grotesk/wght.css';
import '@fontsource/ibm-plex-mono/latin-400.css';
import '@fontsource/ibm-plex-mono/latin-500.css';
import { Site } from './site/Site';
import { hostedEntryHash } from './site/router';
import './styles/app.css';
import './styles/site.css';
import './styles/live.css';
import './styles/studio.css';

const entry = hostedEntryHash(window.location.hash, import.meta.env.VITE_HOSTED_DEMO === 'true');
if (entry) {
  window.history.replaceState(null, '', `${window.location.pathname}${window.location.search}${entry}`);
}

const root = document.getElementById('root');
if (!root) throw new Error('Missing root element');
createRoot(root).render(<StrictMode><Site /></StrictMode>);
