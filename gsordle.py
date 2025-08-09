#!/usr/bin/env python3

import os
from os.path import join
from typing import List, Dict, Tuple

def load_word_list(fn: str) -> List[str]:
    words = []
    try:
        with open(fn, encoding="utf-8") as f:
            for line in f:
                # Assumes CSV format, taking first comma-separated field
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

def score_words(words: List[str], freq: Dict[str, int]) -> Dict[str, int]:
    scores = {}
    for word in words:
        # Score is the sum of frequencies of unique letters in the word.
        scores[word] = sum(freq[c] for c in set(word))
    return scores

def get_candidate_sorted_list(scores: Dict[str, int]) -> List[Tuple[int, str]]:
    # Returns list of (score, word) tuples, sorted descending by score.
    return sorted(((score, word) for word, score in scores.items()), reverse=True)

def parse_flags(flag_str: str) -> List[str]:
    allowed_flags = {"b", "g", "y"}
    if flag_str == "x":
        return ["remove"]
    if len(flag_str) != 5:
        print("Enter exactly 5 flags.")
        return []
    if any(c not in allowed_flags for c in flag_str):
        print("Only flags allowed are b, g, and y.")
        return []
    return list(flag_str)

def word_fits_flags(word: str, guess: str, flags: List[str]) -> bool:
    for i in range(5):
        letter = guess[i]
        flag = flags[i]
        if flag == "b":
            # Exclude word if it contains letter (could be refined to account for duplicates)
            if letter in word:
                return False
        elif flag == "y":
            # Must contain letter, but not at position i.
            if letter not in word or word[i] == letter:
                return False
        elif flag == "g":
            if word[i] != letter:
                return False
    return True

def eliminate(candidates: List[str], guess: str, flags: List[str]) -> List[str]:
    return [word for word in candidates if word_fits_flags(word, guess, flags)]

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
            mode = input("Make the guess yourself or let the program choose? ([u]ser/[p]rogram): ").strip().lower()

        num_guesses += 1
        if mode == "u":
            guess = input(f"Guess {num_guesses}: ").strip().lower()
        else:
            print(f"Guess {num_guesses}: {guess}")

        flag_input = ""
        flags: List[str] = []
        while not flags:
            flag_input = input("Enter flags (b/g/y), 'ggggg' if correct, or 'x' to remove guess: ").strip().lower()
            if flag_input == "ggggg":
                print(f"Solved in {num_guesses} guesses.")
                return True
            flags = parse_flags(flag_input)

        if flags[0] == "remove":
            if guess in candidates:
                candidates.remove(guess)
            num_guesses -= 1
            continue

        history.append((guess, flags))
        candidates = eliminate(candidates, guess, flags)

    print("No candidates left. Failed to solve.")
    return False

def choose_dict() -> str:
    dict_dir = "dicts"
    try:
        files = [f for f in os.listdir(dict_dir) if f.endswith("dict")]
    except OSError as e:
        print(f"Error accessing '{dict_dir}' folder: {e}")
        return ""
    if not files:
        print("No dictionary found.")
        return ""
    
    for idx, filename in enumerate(files, 1):
        print(f"{idx}. {filename}")
    
    while True:
        try:
            choice = int(input(f"Pick a dictionary (1-{len(files)}) or 0 to quit: "))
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
        word_list = load_word_list(dict_path)
        if not word_list:
            print("No valid words loaded. Try another dictionary.")
            continue
        print(f"Loaded {len(word_list)} words.")
        solved = play(word_list)
        print("Done." if solved else "Solution not found.")

if __name__ == "__main__":
    main()
