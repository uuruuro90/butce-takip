import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter } from 'react-router';
import App from './App';
import { KimlikSaglayici } from './KimlikSaglayici';
import './index.css';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      <KimlikSaglayici>
        <App />
      </KimlikSaglayici>
    </BrowserRouter>
  </StrictMode>,
);
