# Form Analyzer

A full-stack lifting form analyzer using computer vision and AI coaching.

## How it works

1. Upload a video of your lift in the browser
2. MediaPipe runs pose detection frame-by-frame, tracking 33 body landmarks
3. Joint angles (knee, hip) are calculated using vector math
4. Angle data is sent to a FastAPI backend
5. Claude analyzes the movement patterns and gives specific coaching feedback
6. Every session is saved to PostgreSQL

## Tech stack

- **Frontend** — MediaPipe (WebAssembly pose detection), Canvas API, vanilla JS
- **Backend** — Python, FastAPI, SQLAlchemy
- **Database** — PostgreSQL
- **AI** — Anthropic Claude
- **Deployed on** — Railway (backend + DB), Cloudflare Pages (frontend)

## Live demo

https://plateau-breaker.pages.dev/form-analyzer.html
