# Web Sordle - Wordle Solver Web Application

A web-based version of the gsordle2 Wordle solver with an interactive UI.

## Features

- **Interactive Wordle Solving**: Web interface for playing Wordle with AI assistance
- **Multiple Dictionaries**: Choose from various word lists (en5, freq, knuth, etc.)
- **Smart Suggestions**: AI-powered word suggestions based on character and positional frequency
- **Visual Feedback**: Color-coded letters (green, yellow, gray) just like real Wordle
- **Auto-Play Mode**: Watch the AI solve puzzles automatically
- **Guess History**: Track all guesses and their feedback
- **Responsive Design**: Works on desktop and mobile devices

## Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the web application:
```bash
python web_sordle.py
```

3. Open your browser and go to: http://127.0.0.1:5000

## How to Use

### Interactive Mode
1. Select a dictionary from the dropdown
2. Click "Start Game"
3. Either:
   - Click "Get Best Guess" for AI suggestion
   - Enter your own 5-letter word
4. Set feedback by clicking the B/Y/G buttons below the guess
   - **B** = Black/Gray (letter not in word)
   - **Y** = Yellow (letter in word, wrong position) 
   - **G** = Green (letter in correct position)
5. Click "Submit Guess" to continue
6. Use "Mark as Solved" when you find the answer

### Auto-Play Mode
1. Start a game with any dictionary
2. Enter the solution word in the "Auto-Play Mode" section
3. Click "Auto Solve" to watch the AI solve it automatically

## Technical Details

- **Backend**: Flask web framework
- **Frontend**: Vanilla JavaScript with responsive CSS
- **Algorithm**: Character and positional frequency analysis
- **Game State**: Server-side session management
- **UI**: Wordle-inspired dark theme design

## API Endpoints

- `POST /start_game` - Initialize game with dictionary
- `GET /get_suggestions` - Get AI word suggestions  
- `POST /make_guess` - Submit guess and feedback
- `POST /reset_game` - Reset current game
- `POST /auto_play` - Auto-solve with given solution

## Files

- `web_sordle.py` - Main Flask application
- `templates/index.html` - Web interface
- `requirements.txt` - Python dependencies
- `dicts/` - Word dictionary files (from original project)