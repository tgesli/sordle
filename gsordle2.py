#!/usr/bin/env python3
import os
from os.path import join
from typing import List, Dict, Tuple
import random

# ANSI escape codes for colors
GREEN = "\033[92m"
YELLOW = "\033[93m"
GRAY = "\033[90m"
RESET = "\033[0m"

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
            # Use global frequency for unique letters
            if c not in seen:
                score += global_freq.get(c, 0)
                seen.add(c)
            # Add positional frequency to reward common letters in specific positions
            score += pos_freq[i].get(c, 0)
        scores[word] = score
    return scores

def get_candidate_sorted_list(scores: Dict[str, int]) -> List[Tuple[int, str]]:
    return sorted(((score, word) for word, score in scores.items()), reverse=True)

def parse_flags(flag_str: str) -> List[str]:
    allowed_flags = {"b", "g", "y"}
    if flag_str == "x":
        return ["remove"]
    if len(flag_str) != 5:
        print("Enter exactly 5 flags (b, g, y) or 'x' to remove guess.")
        return []
    if any(c not in allowed_flags for c in flag_str):
        print("Only flags allowed are b, g, and y.")
        return []
    return list(flag_str)

def word_fits_flags(word: str, guess: str, flags: List[str]) -> bool:
    # Build minimum occurrence requirements from greens and yellows.
    required_counts = {}
    for i, (g, f) in enumerate(zip(guess, flags)):
        if f in ("g", "y"):
            required_counts[g] = required_counts.get(g, 0) + 1

    # Check greens: letter must match at the given position.
    for i, (g, f) in enumerate(zip(guess, flags)):
        if f == "g" and word[i] != g:
            return False

    # Check yellows: letter must be present but not in that position.
    for i, (g, f) in enumerate(zip(guess, flags)):
        if f == "y":
            if word[i] == g or g not in word:
                return False

    # For blacks: if the letter isn't required elsewhere, it should not appear.
    for i, (g, f) in enumerate(zip(guess, flags)):
        if f == "b" and g not in required_counts:
            if g in word:
                return False

    # Finally, ensure each required letter appears at least as many times.
    for letter, count in required_counts.items():
        if word.count(letter) < count:
            return False

    return True

def eliminate(candidates: List[str], guess: str, flags: List[str]) -> List[str]:
    return [word for word in candidates if word_fits_flags(word, guess, flags)]

def colorize_guess(guess: str, flags: List[str]) -> str:
    colored = ""
    for letter, flag in zip(guess, flags):
        if flag == "g":
            colored += f"{GREEN}{letter}{RESET}"
        elif flag == "y":
            colored += f"{YELLOW}{letter}{RESET}"
        else:
            colored += f"{GRAY}{letter}{RESET}"
    return colored

def show_top_n(candidates: List[Tuple[int, str]], n: int) -> None:
    top = candidates[:min(n, len(candidates))]
    print(f"{len(candidates)} candidates remaining. Top {len(top)}:")
    for idx, (score, word) in enumerate(top, 1):
        print(f"{idx}. {word} (score: {score})")
    print("-----")

def play(words: List[str]) -> bool:
    print("Let's play Wordle!")
    num_guesses = 0
    candidates = words[:]  # Copy the list
    history: List[Tuple[str, List[str]]] = []

    while candidates:
        freq = character_frequencies(candidates)
        scores = score_words(candidates, freq)
        sorted_candidates = get_candidate_sorted_list(scores)
        guess = sorted_candidates[0][1]
        show_top_n(sorted_candidates, 10)

        mode = ""
        while mode not in {"u", "p"}:
            mode = input("Choose mode: [u]ser makes guess or [p]rogram guess: ").strip().lower()

        num_guesses += 1
        if mode == "u":
            guess = input(f"Enter guess {num_guesses}: ").strip().lower()
        else:
            print(f"Program guess {num_guesses}: {guess.upper()}")

        flag_input = ""
        flags: List[str] = []
        while not flags:
            flag_input = input("Enter feedback flags (b=black, y=yellow, g=green), 'ggggg' if correct, or 'x' to remove guess: ").strip().lower()
            if flag_input == "ggggg":
                print(f"Solved in {num_guesses} guesses!")
                return True
            flags = parse_flags(flag_input)

        print("Feedback:", colorize_guess(guess, flags))

        if flags[0] == "remove":
            if guess in candidates:
                candidates.remove(guess)
            num_guesses -= 1
            continue

        history.append((guess, flags))
        candidates = eliminate(candidates, guess, flags)

    print("No candidates left. Failed to solve.")
    return False

def auto_play(words: List[str]) -> None:
    solution = input("Enter the solution word for auto-play mode: ").strip().lower()
    if len(solution) != 5 or solution not in words:
        print("Invalid solution word. Must be 5 letters and in the dictionary.")
        return
    print("Auto-play mode activated. Simulating game with the provided solution...")
    num_guesses = 0
    candidates = words[:]  # Copy the list
    history: List[Tuple[str, List[str]]] = []

    while candidates:
        freq = character_frequencies(candidates)
        scores = score_words(candidates, freq)
        sorted_candidates = get_candidate_sorted_list(scores)
        guess = sorted_candidates[0][1]
        num_guesses += 1
        print(f"Auto guess {num_guesses}: {guess}")

        # Simulate feedback: first pass for greens.
        solution_chars = list(solution)
        guess_chars = list(guess)
        feedback = [None] * 5
        for i in range(5):
            if guess_chars[i] == solution_chars[i]:
                feedback[i] = "g"
                solution_chars[i] = None  # Mark letter as used

        # Second pass for yellows and blacks.
        for i in range(5):
            if feedback[i] is None:
                if guess_chars[i] in solution_chars:
                    feedback[i] = "y"
                    solution_chars[solution_chars.index(guess_chars[i])] = None
                else:
                    feedback[i] = "b"

        print("Feedback:", colorize_guess(guess, feedback))
        history.append((guess, feedback))
        if guess == solution:
            print(f"Solved in {num_guesses} guesses!")
            return
        candidates = eliminate(candidates, guess, feedback)

    print("Auto-play failed to solve the puzzle.")


def choose_dict() -> str:
    dict_dir = "dicts"
    try:
        files = [f for f in os.listdir(dict_dir) if f.endswith("dict")]
    except OSError as e:
        print(f"Error accessing '{dict_dir}' directory: {e}")
        return ""
    if not files:
        print("No dictionary found.")
        return ""
    
    for idx, filename in enumerate(files, 1):
        print(f"{idx}. {filename}")
    
    while True:
        try:
            choice = int(input(f"Select dictionary (1-{len(files)}) or 0 to quit: "))
            if choice == 0:
                return ""
            if 1 <= choice <= len(files):
                return join(dict_dir, files[choice - 1])
            print("Invalid choice.")
        except ValueError:
            print("Enter a valid number.")

def main():
    while True:
        dict_path = choose_dict()
        if not dict_path:
            break
        words = load_word_list(dict_path)
        if not words:
            print("No valid words loaded.")
            continue
        print(f"Loaded {len(words)} words.")
        mode = ""
        while mode not in {"1", "2", "0"}:
            mode = input("Choose mode: [1] Interactive play, [2] Auto-play, [0] Quit: ").strip()
        if mode == "0":
            break
        if mode == "1":
            solved = play(words)
            print("Game over." if solved else "Puzzle not solved.")
        elif mode == "2":
            auto_play(words)
        print("-----\n")

if __name__ == "__main__":
    main()
