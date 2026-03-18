## CryptoStylus - Stylometric Risk Profiler

**CryptoStylus** analyzes crypto messages (for example, Telegram signals) using stylometric and linguistic features to estimate scam risk.

### Backend (Flask API)

- Install dependencies:

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

- Run the API:

```bash
python app.py
```

The API runs on `http://localhost:5000`.

### Frontend (React + Vite)

- Install Node dependencies:

```bash
npm install
```

- Start the dev server:

```bash
npm run dev
```

The app will be available on `http://localhost:3000` and will call the Flask backend at `http://localhost:5000`.

