#!/usr/bin/env python3
from flask import Flask, render_template, request, jsonify, session
import os
from os.path import join
from typing import List, Dict, Tuple
import uuid

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Core game logic from gsordle2.py
def load_word_list(fn: str) -> List[str]:
    words = []
    try:
        with open(fn, encoding="utf-8") as f:
            for line in f:
                word = line.strip().split(",")[0]
                word = "".join(c for c in word if c.isalnum()).lower()
                if len(word) == 5:
                    words.append(word)
    except IOError as e:
        print(f"Error reading file '{fn}': {e}")
    return words

def character_frequencies(words: List[str]) -> Dict[str, int]:
    freq = {}
    for word in words:
        for c in word:
            freq[c] = freq.get(c, 0) + 1
    return freq

def positional_frequencies(candidates: List[str]) -> List[Dict[str, int]]:
    pos_freq = [{} for _ in range(5)]
    for word in candidates:
        for i, c in enumerate(word):
            pos_freq[i][c] = pos_freq[i].get(c, 0) + 1
    return pos_freq

def score_words(candidates: List[str], global_freq: Dict[str, int]) -> Dict[str, int]:
    pos_freq = positional_frequencies(candidates)
    scores = {}
    for word in candidates:
        score = 0
        seen = set()
        for i, c in enumerate(word):
            if c not in seen:
                score += global_freq.get(c, 0)
                seen.add(c)
            score += pos_freq[i].get(c, 0)
        scores[word] = score
    return scores

def get_candidate_sorted_list(scores: Dict[str, int]) -> List[Tuple[int, str]]:
    return sorted(((score, word) for word, score in scores.items()), reverse=True)

def word_fits_flags(word: str, guess: str, flags: List[str]) -> bool:
    required_counts = {}
    for i, (g, f) in enumerate(zip(guess, flags)):
        if f in ("g", "y"):
            required_counts[g] = required_counts.get(g, 0) + 1

    for i, (g, f) in enumerate(zip(guess, flags)):
        if f == "g" and word[i] != g:
            return False

    for i, (g, f) in enumerate(zip(guess, flags)):
        if f == "y":
            if word[i] == g or g not in word:
                return False

    for i, (g, f) in enumerate(zip(guess, flags)):
        if f == "b" and g not in required_counts:
            if g in word:
                return False

    for letter, count in required_counts.items():
        if word.count(letter) < count:
            return False

    return True

def eliminate(candidates: List[str], guess: str, flags: List[str]) -> List[str]:
    return [word for word in candidates if word_fits_flags(word, guess, flags)]

def get_available_dictionaries():
    dict_dir = "dicts"
    try:
        files = [f for f in os.listdir(dict_dir) if f.endswith("dict")]
        return [(join(dict_dir, f), f) for f in files]
    except OSError:
        return []

# Game state management
games = {}

class GameState:
    def __init__(self, word_list: List[str]):
        self.word_list = word_list
        self.candidates = word_list[:]
        self.history = []
        self.num_guesses = 0
        self.solved = False

@app.route('/')
def index():
    dicts = get_available_dictionaries()
    return render_template('index.html', dictionaries=dicts)

@app.route('/start_game', methods=['POST'])
def start_game():
    dict_path = request.json.get('dictionary')
    if not dict_path:
        return jsonify({'error': 'No dictionary selected'}), 400
    
    word_list = load_word_list(dict_path)
    if not word_list:
        return jsonify({'error': 'Failed to load dictionary'}), 400
    
    game_id = str(uuid.uuid4())
    games[game_id] = GameState(word_list)
    session['game_id'] = game_id
    
    return jsonify({
        'game_id': game_id,
        'word_count': len(word_list),
        'status': 'started'
    })

@app.route('/get_suggestions')
def get_suggestions():
    game_id = session.get('game_id')
    if not game_id or game_id not in games:
        return jsonify({'error': 'No active game'}), 400
    
    game = games[game_id]
    if not game.candidates:
        return jsonify({'suggestions': [], 'remaining': 0})
    
    freq = character_frequencies(game.candidates)
    scores = score_words(game.candidates, freq)
    sorted_candidates = get_candidate_sorted_list(scores)
    
    top_10 = [(score, word) for score, word in sorted_candidates[:10]]
    
    return jsonify({
        'suggestions': top_10,
        'remaining': len(game.candidates),
        'top_guess': sorted_candidates[0][1] if sorted_candidates else None
    })

@app.route('/make_guess', methods=['POST'])
def make_guess():
    game_id = session.get('game_id')
    if not game_id or game_id not in games:
        return jsonify({'error': 'No active game'}), 400
    
    game = games[game_id]
    data = request.json
    guess = data.get('guess', '').lower().strip()
    flags = data.get('flags', [])
    
    if len(guess) != 5:
        return jsonify({'error': 'Guess must be 5 letters'}), 400
    
    if len(flags) != 5 or not all(f in ['b', 'g', 'y'] for f in flags):
        return jsonify({'error': 'Invalid flags'}), 400
    
    game.num_guesses += 1
    game.history.append((guess, flags))
    
    if flags == ['g', 'g', 'g', 'g', 'g']:
        game.solved = True
        return jsonify({
            'solved': True,
            'guesses': game.num_guesses,
            'message': f'Solved in {game.num_guesses} guesses!'
        })
    
    game.candidates = eliminate(game.candidates, guess, flags)
    
    return jsonify({
        'remaining': len(game.candidates),
        'solved': False,
        'guess_number': game.num_guesses
    })

@app.route('/reset_game', methods=['POST'])
def reset_game():
    game_id = session.get('game_id')
    if game_id and game_id in games:
        game = games[game_id]
        game.candidates = game.word_list[:]
        game.history = []
        game.num_guesses = 0
        game.solved = False
        return jsonify({'status': 'reset'})
    return jsonify({'error': 'No active game'}), 400

@app.route('/auto_play', methods=['POST'])
def auto_play():
    game_id = session.get('game_id')
    if not game_id or game_id not in games:
        return jsonify({'error': 'No active game'}), 400
    
    game = games[game_id]
    solution = request.json.get('solution', '').lower().strip()
    
    if len(solution) != 5 or solution not in game.word_list:
        return jsonify({'error': 'Invalid solution word'}), 400
    
    # Reset game state
    game.candidates = game.word_list[:]
    game.history = []
    game.num_guesses = 0
    game.solved = False
    
    moves = []
    
    while game.candidates and not game.solved:
        freq = character_frequencies(game.candidates)
        scores = score_words(game.candidates, freq)
        sorted_candidates = get_candidate_sorted_list(scores)
        guess = sorted_candidates[0][1]
        game.num_guesses += 1
        
        # Simulate feedback
        solution_chars = list(solution)
        guess_chars = list(guess)
        feedback = [None] * 5
        
        # First pass for greens
        for i in range(5):
            if guess_chars[i] == solution_chars[i]:
                feedback[i] = "g"
                solution_chars[i] = None
        
        # Second pass for yellows and blacks
        for i in range(5):
            if feedback[i] is None:
                if guess_chars[i] in solution_chars:
                    feedback[i] = "y"
                    solution_chars[solution_chars.index(guess_chars[i])] = None
                else:
                    feedback[i] = "b"
        
        moves.append({
            'guess': guess,
            'flags': feedback,
            'guess_number': game.num_guesses
        })
        
        game.history.append((guess, feedback))
        
        if guess == solution:
            game.solved = True
            break
            
        game.candidates = eliminate(game.candidates, guess, feedback)
    
    return jsonify({
        'moves': moves,
        'solved': game.solved,
        'total_guesses': game.num_guesses
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    debug = os.environ.get('FLASK_ENV') == 'development'
    app.run(debug=debug, port=port, host='0.0.0.0')