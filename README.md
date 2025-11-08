# Two-Player Pong Game 🎮

A minimal functional two-player Pong game using Flask-SocketIO backend and vanilla JavaScript frontend with real-time WebSocket communication.

## Features

- 🎯 Real-time multiplayer gameplay
- 🎨 Animated score cards with flip effects
- ⏸️ Pause/Resume functionality
- 🏁 Resign option
- 📱 Responsive notifications
- ⏱️ 10-second countdown before game starts
- 🎮 Keyboard controls for both players

## Installation

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
```

3. Activate the virtual environment:
   - On Windows: `venv\Scripts\activate`
   - On macOS/Linux: `source venv/bin/activate`

4. Install dependencies:
```bash
pip install -r requirements.txt
```

This will install:
- `flask`
- `flask-socketio`
- `python-socketio`

## Running the Game

1. Start the backend server:
```bash
cd backend
python app.py
```

The server will start on `http://127.0.0.1:5000`

2. Open the game in your browser:
   - Open `http://127.0.0.1:5000` in one browser tab
   - Open `http://127.0.0.1:5000` in a second browser tab (or a different browser)

3. Controls:
   - **Player 1** (first connection): Use `W` (up) and `S` (down) keys
   - **Player 2** (second connection): Use `I` (up) and `K` (down) keys

## How It Works

- The backend maintains a single shared game state (ball position, paddle positions, scores)
- The backend sends periodic updates at ~30 fps to all connected clients via WebSockets
- Clients send only their paddle movement inputs back to the server
- When the ball goes out of bounds, the server resets the ball and updates the score
- Both players see the same ball movement in real-time

## File Structure

```
backend/
 ├── app.py          # Flask-SocketIO server with game logic
 └── requirements.txt

frontend/
 ├── index.html      # HTML file with canvas
 └── script.js       # JavaScript client with WebSocket connection
```
