const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const socket = io('http://127.0.0.1:5000');

let gameState = null;
let playerId = null;
let keys = {};
let lastScore1 = 0;
let lastScore2 = 0;
let isPaused = false;

// Determine player ID based on connection order
socket.on('connect', () => {
    document.getElementById('status').textContent = 'Connected - Waiting for player assignment...';
});

socket.on('game_state', (state) => {
    gameState = state;
    render();
    updateScore();
    updateCountdown();
    updatePauseButton();
});

socket.on('player_id', (id) => {
    playerId = id;
    if (id <= 2) {
        document.getElementById('status').textContent = `Connected as Player ${id}`;
    } else {
        document.getElementById('status').textContent = `Connected as Spectator (Player ${id})`;
        // Hide buttons for spectators
        document.querySelector('.button-container').style.display = 'none';
    }
});

// Handle pause request notification
socket.on('pause_request', (data) => {
    const requestingPlayer = data.player;
    // Show notification to the other player (not the one who requested)
    if (requestingPlayer && requestingPlayer !== playerId) {
        showNotification(`Player ${requestingPlayer} has requested a pause`);
    }
});

// Handle game paused
socket.on('game_paused', (data) => {
    isPaused = true;
    updatePauseButton();
    showNotification('Game is paused');
});

// Handle game resumed
socket.on('game_resumed', () => {
    isPaused = false;
    updatePauseButton();
    showNotification('Game resumed');
});

function updatePauseButton() {
    const pauseBtn = document.getElementById('pauseBtn');
    if (!pauseBtn) return;
    
    // Check game state for paused status
    if (gameState && gameState.paused) {
        isPaused = true;
        pauseBtn.textContent = 'Resume Game';
    } else if (gameState && !gameState.paused && gameState.game_started) {
        isPaused = false;
        pauseBtn.textContent = 'Request Pause';
    }
}

// Handle resign
socket.on('player_resigned', (data) => {
    const resignedPlayer = data.player;
    if (resignedPlayer !== playerId) {
        showNotification(`Player ${resignedPlayer} has resigned. You win!`, 'success');
    } else {
        showNotification('You have resigned. Game over.', 'error');
    }
});

// Handle game over
socket.on('game_over', (data) => {
    showNotification(data.message, 'success');
});

// Keyboard input handling
document.addEventListener('keydown', (e) => {
    const key = e.key.toLowerCase();
    // Prevent default behavior for game keys to avoid scrolling
    if (['w', 's', 'i', 'k'].includes(key)) {
        e.preventDefault();
    }
    keys[key] = true;
    handleInput();
});

document.addEventListener('keyup', (e) => {
    keys[e.key.toLowerCase()] = false;
    handleInput();
});

function handleInput() {
    if (!playerId || playerId > 2) return;  // Only players 1 and 2 can control
    
    let direction = 0;
    
    if (playerId === 1) {
        if (keys['w']) direction = -1;
        else if (keys['s']) direction = 1;
    } else if (playerId === 2) {
        if (keys['i']) direction = -1;  // I key for up
        else if (keys['k']) direction = 1;  // K key for down
    }
    
    socket.emit('paddle_move', {
        direction: direction
    });
}

function render() {
    if (!gameState) return;
    
    // Clear canvas
    ctx.fillStyle = '#000';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    // Draw center line
    ctx.strokeStyle = '#fff';
    ctx.setLineDash([10, 10]);
    ctx.beginPath();
    ctx.moveTo(canvas.width / 2, 0);
    ctx.lineTo(canvas.width / 2, canvas.height);
    ctx.stroke();
    ctx.setLineDash([]);
    
    // Draw paddles
    ctx.fillStyle = '#fff';
    const paddleWidth = 10;
    
    // Paddle 1 (left)
    ctx.fillRect(20, gameState.paddle1.y, paddleWidth, gameState.paddle1.height);
    
    // Paddle 2 (right)
    ctx.fillRect(canvas.width - 30, gameState.paddle2.y, paddleWidth, gameState.paddle2.height);
    
    // Draw ball only if game has started
    if (gameState.game_started) {
        ctx.beginPath();
        ctx.arc(gameState.ball.x, gameState.ball.y, 8, 0, Math.PI * 2);
        ctx.fill();
    }
    
    // Draw countdown if game hasn't started
    if (!gameState.game_started && gameState.countdown > 0) {
        ctx.fillStyle = '#fff';
        ctx.font = '72px Arial';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(gameState.countdown.toString(), canvas.width / 2, canvas.height / 2);
    } else if (!gameState.game_started && gameState.countdown === 0) {
        ctx.fillStyle = '#0f0';
        ctx.font = '48px Arial';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText('GET READY!', canvas.width / 2, canvas.height / 2);
    }
}

function updateScore() {
    if (!gameState) return;
    
    // Check if scores changed and trigger flip animation
    if (gameState.score1 !== lastScore1) {
        flipScoreCard('scoreCard1', gameState.score1);
        lastScore1 = gameState.score1;
    }
    
    if (gameState.score2 !== lastScore2) {
        flipScoreCard('scoreCard2', gameState.score2);
        lastScore2 = gameState.score2;
    }
}

function flipScoreCard(cardId, newScore) {
    const card = document.getElementById(cardId);
    const frontSpan = card.querySelector('.front span');
    const backSpan = card.querySelector('.back span');
    
    // Update the back face with new score
    backSpan.textContent = newScore;
    
    // Trigger flip animation
    card.classList.add('flip');
    
    // After animation, update front and remove flip class
    setTimeout(() => {
        frontSpan.textContent = newScore;
        card.classList.remove('flip');
    }, 600);
}

function showNotification(message, type = 'info') {
    const notification = document.getElementById('notification');
    notification.textContent = message;
    notification.className = 'notification show';
    
    if (type === 'success') {
        notification.style.borderColor = '#0f0';
        notification.style.background = '#2a4a2a';
    } else if (type === 'error') {
        notification.style.borderColor = '#f44';
        notification.style.background = '#4a2a2a';
    } else {
        notification.style.borderColor = '#ff4';
        notification.style.background = '#4a4a2a';
    }
    
    setTimeout(() => {
        notification.classList.remove('show');
    }, 3000);
}

// Button event handlers
document.getElementById('resignBtn').addEventListener('click', () => {
    if (confirm('Are you sure you want to resign?')) {
        socket.emit('resign');
    }
});

document.getElementById('pauseBtn').addEventListener('click', () => {
    if (!isPaused) {
        socket.emit('pause_request');
        showNotification('Pause request sent to opponent');
    } else {
        socket.emit('resume_request');
        showNotification('Resume request sent');
    }
});

function updateCountdown() {
    if (!gameState) return;
    const statusEl = document.getElementById('status');
    const pauseBtn = document.getElementById('pauseBtn');
    const resignBtn = document.getElementById('resignBtn');
    
    if (!gameState.game_started && gameState.countdown > 0) {
        statusEl.textContent = `Game starting in ${gameState.countdown}...`;
        pauseBtn.disabled = true;
        resignBtn.disabled = true;
    } else if (!gameState.game_started && gameState.countdown === 0) {
        statusEl.textContent = 'Game starting...';
        pauseBtn.disabled = true;
        resignBtn.disabled = true;
    } else if (playerId && playerId <= 2) {
        statusEl.textContent = `Playing as Player ${playerId}`;
        pauseBtn.disabled = false;
        resignBtn.disabled = false;
        // Update pause button text based on game state
        updatePauseButton();
    }
}

