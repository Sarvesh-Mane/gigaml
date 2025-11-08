from flask import Flask, send_from_directory, request
from flask_socketio import SocketIO, emit
import math
import random

app = Flask(__name__)
app.config['SECRET_KEY'] = 'pong-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

# Game state
game_state = {
    'ball': {'x': 400, 'y': 300, 'vx': 5, 'vy': 3},
    'paddle1': {'y': 250, 'height': 100},
    'paddle2': {'y': 250, 'height': 100},
    'score1': 0,
    'score2': 0,
    'width': 800,
    'height': 600,
    'countdown': 10,
    'game_started': False,
    'paused': False
}

# Track connected players and their IDs
player_sessions = {}  # Maps session_id to player_id
next_player_id = 1
countdown_started = False

def reset_ball():
    """Reset ball to center with random velocity"""
    game_state['ball']['x'] = game_state['width'] / 2
    game_state['ball']['y'] = game_state['height'] / 2
    angle = random.uniform(-math.pi/4, math.pi/4) + random.choice([0, math.pi])
    speed = 5
    game_state['ball']['vx'] = speed * math.cos(angle)
    game_state['ball']['vy'] = speed * math.sin(angle)

def update_game():
    """Update game physics"""
    # Don't update game if countdown is active or game is paused
    if not game_state['game_started'] or game_state['paused']:
        return
    
    ball = game_state['ball']
    paddle1 = game_state['paddle1']
    paddle2 = game_state['paddle2']
    
    # Update ball position
    ball['x'] += ball['vx']
    ball['y'] += ball['vy']
    
    # Ball collision with top/bottom walls
    if ball['y'] <= 0 or ball['y'] >= game_state['height']:
        ball['vy'] = -ball['vy']
        ball['y'] = max(0, min(game_state['height'], ball['y']))
    
    # Ball collision with paddles
    paddle_width = 10
    paddle1_x = 20
    paddle2_x = game_state['width'] - 30
    
    # Paddle 1 collision (left side)
    if (ball['x'] <= paddle1_x + paddle_width and 
        ball['vx'] < 0 and
        ball['y'] >= paddle1['y'] and 
        ball['y'] <= paddle1['y'] + paddle1['height']):
        ball['vx'] = -ball['vx']
        ball['x'] = paddle1_x + paddle_width
        # Add some spin based on where ball hits paddle
        relative_y = (ball['y'] - paddle1['y']) / paddle1['height']
        ball['vy'] += (relative_y - 0.5) * 2
    
    # Paddle 2 collision (right side)
    if (ball['x'] >= paddle2_x and 
        ball['vx'] > 0 and
        ball['y'] >= paddle2['y'] and 
        ball['y'] <= paddle2['y'] + paddle2['height']):
        ball['vx'] = -ball['vx']
        ball['x'] = paddle2_x
        # Add some spin based on where ball hits paddle
        relative_y = (ball['y'] - paddle2['y']) / paddle2['height']
        ball['vy'] += (relative_y - 0.5) * 2
    
    # Ball out of bounds - score and reset
    if ball['x'] < 0:
        game_state['score2'] += 1
        reset_ball()
    elif ball['x'] > game_state['width']:
        game_state['score1'] += 1
        reset_ball()
    
    # Limit ball speed
    max_speed = 10
    ball['vx'] = max(-max_speed, min(max_speed, ball['vx']))
    ball['vy'] = max(-max_speed, min(max_speed, ball['vy']))

@app.route('/')
def index():
    return send_from_directory('../frontend', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('../frontend', path)

@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    global next_player_id, countdown_started
    # Assign player ID (1 or 2)
    if len(player_sessions) < 2:
        player_id = next_player_id
        player_sessions[request.sid] = player_id
        next_player_id = 2 if next_player_id == 1 else 1
        print(f"Player {player_id} connected: {request.sid}")
        emit('player_id', player_id)
        
        # Start countdown when first player connects
        if not countdown_started and len(player_sessions) == 1:
            countdown_started = True
            game_state['game_started'] = False
            game_state['countdown'] = 10
            start_countdown()
    else:
        # Game full, assign spectator (player 3+)
        player_id = len(player_sessions) + 1
        player_sessions[request.sid] = player_id
        print(f"Spectator {player_id} connected: {request.sid}")
        emit('player_id', player_id)
    emit('game_state', game_state)

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    global next_player_id, countdown_started
    if request.sid in player_sessions:
        player_id = player_sessions.pop(request.sid)
        print(f"Player {player_id} disconnected: {request.sid}")
        # Reset next_player_id if a player slot opens up
        if player_id <= 2:
            # Find which player slots are available
            active_players = [pid for pid in player_sessions.values() if pid <= 2]
            if 1 not in active_players:
                next_player_id = 1
            elif 2 not in active_players:
                next_player_id = 2
            
            # If no players left, reset countdown
            if len([pid for pid in player_sessions.values() if pid <= 2]) == 0:
                countdown_started = False
                game_state['game_started'] = False
                game_state['countdown'] = 10

@socketio.on('paddle_move')
def handle_paddle_move(data):
    """Handle paddle movement from client"""
    # Get player ID from session
    if request.sid not in player_sessions:
        return
    player_id = player_sessions[request.sid]
    
    # Only players 1 and 2 can control paddles
    if player_id not in [1, 2]:
        return
    
    direction = data.get('direction', 0)  # -1 up, 1 down, 0 stop
    
    paddle_speed = 5
    paddle = game_state['paddle1'] if player_id == 1 else game_state['paddle2']
    
    # Update paddle position
    paddle['y'] += direction * paddle_speed
    
    # Keep paddle within bounds
    paddle['y'] = max(0, min(game_state['height'] - paddle['height'], paddle['y']))

@socketio.on('resign')
def handle_resign():
    """Handle player resignation"""
    if request.sid not in player_sessions:
        return
    player_id = player_sessions[request.sid]
    
    if player_id not in [1, 2]:
        return
    
    # Determine winner
    winner = 2 if player_id == 1 else 1
    
    # Notify all clients
    socketio.emit('player_resigned', {'player': player_id, 'winner': winner})
    socketio.emit('game_over', {
        'message': f'Player {player_id} resigned. Player {winner} wins!'
    })
    
    # Pause the game
    game_state['paused'] = True
    game_state['game_started'] = False
    print(f"Player {player_id} resigned. Player {winner} wins!")

@socketio.on('pause_request')
def handle_pause_request():
    """Handle pause request from a player"""
    if request.sid not in player_sessions:
        return
    player_id = player_sessions[request.sid]
    
    if player_id not in [1, 2]:
        return
    
    # Notify all other players (exclude the sender)
    socketio.emit('pause_request', {'player': player_id}, skip_sid=request.sid)
    print(f"Player {player_id} requested a pause")
    
    # Automatically pause the game (you can modify this to require both players to agree)
    if game_state['game_started']:
        game_state['paused'] = True
        socketio.emit('game_paused', {'player': player_id}, broadcast=True)
        print("Game paused")

@socketio.on('resume_request')
def handle_resume_request():
    """Handle resume request from a player"""
    if request.sid not in player_sessions:
        return
    player_id = player_sessions[request.sid]
    
    if player_id not in [1, 2]:
        return
    
    # Resume the game if it was paused
    if game_state['paused'] and game_state['game_started']:
        game_state['paused'] = False
        socketio.emit('game_resumed', broadcast=True)
        print("Game resumed")

def countdown_loop():
    """Countdown loop that runs before game starts"""
    import time
    global countdown_started
    
    while game_state['countdown'] > 0:
        time.sleep(1)
        game_state['countdown'] -= 1
        socketio.emit('game_state', game_state)
        print(f"Countdown: {game_state['countdown']}")
    
    # Start the game
    game_state['game_started'] = True
    game_state['countdown'] = 0
    reset_ball()
    socketio.emit('game_state', game_state)
    print("Game started!")

def start_countdown():
    """Start the countdown in a separate thread"""
    import threading
    countdown_thread = threading.Thread(target=countdown_loop, daemon=True)
    countdown_thread.start()

def game_loop():
    """Main game loop running at ~30 fps"""
    import threading
    import time
    
    while True:
        update_game()
        socketio.emit('game_state', game_state)
        time.sleep(1.0 / 30)  # ~30 fps

if __name__ == '__main__':
    reset_ball()
    game_state['game_started'] = False
    game_state['countdown'] = 10
    # Start game loop in background thread
    import threading
    game_thread = threading.Thread(target=game_loop, daemon=True)
    game_thread.start()
    
    socketio.run(app, host='127.0.0.1', port=5000, debug=True)
