#!python

import os
from os.path import join

def load_word_list(fn):
    lst = []
    try:
        with open(fn) as f:
            for l in f:
                w = l.strip().split(',')[0]
                w = ''.join(c for c in w if c.isalnum())
                w = w.lower()
                if len(w) == 5:
                     lst.append(w)
    except:
        print("Error")
    
    return lst

def character_frequencies(d):
    f = {}
    for w in d:
        for c in list(w):
            if not c in f:
                f[c] = 1
            else:
                f[c] += 1
    return f

def score_words(lst, frq):
    ws = {}
    for w in lst:
        score = 0
        chars = []
        for c in w:
            if not c in chars:
                score += frq[c]
                chars.append(c)
        ws[w] = score
    return ws

def get_candidate_sorted_list(ws):
    list = [(v, k) for k, v in ws.items()]
    list.sort(reverse=True)
    return list

def make_next_guess(ws):
    maxscore = 0
    guess = "?????"

    for w in ws.keys():
        if ws[w] > maxscore:
            maxscore = ws[w]
            guess = w

    return guess

def parse_flags(fs):
    allowed_flags = ["b", "g", "y"]

    if fs == "x":
        return ["remove"]

    if len(fs) != 5:
        print("You must enter exactly 5 flags. Try again...")
        return []

    for c in fs:
        if not c in allowed_flags:
            print("Only flags allowed are b, g and y. Encountered:[{}], try again...".format(c))
            return []
    return list(fs)

def word_fits_flags(w, guess, flags):
    for i in range(5):
        l = guess[i]
        f = flags[i]
        if f == 'b':
            if l in list(w):
                return False
        elif f == 'y':
            if l not in list(w):
                return False
            if w.index(l) == i:
                return False
        else:
            if w[i] != l:
                return False
    return True

def eliminate(current_list, guess, flags):
    remaining_list = []
    for w in current_list:
        if word_fits_flags(w, guess, flags):
            remaining_list.append(w)
    return remaining_list


def show_top_n(words, n):
    k = min(n, len(words))
    print(f"There are {len(words)} candidates remaining. Here are the top {k}:")
    for i in range(k):
        print(f"{i + 1}. {words[i][1]} (score: {words[i][0]})")
    print("-----")


def play(lst):
    print("Let's play Wordle!")

    num_guesses = 0
    candidates = lst
    guesses = []

    while True:
        if not candidates:
            print("No candidates left, I give up...")
            return False

        char_freq = character_frequencies(candidates)
        word_scores = score_words(candidates, char_freq)

        clist = get_candidate_sorted_list(word_scores)
        score, guess = clist[0]

        show_top_n(clist, 10)

        # Ask the user if they want to guess or if they want the program to guess
        guess_by = ''
        while guess_by not in ['u', 'p']:
            guess_by = input("Do you want to make the guess or should I? (Enter '[u]ser' or '[p]rogram'): ")

        num_guesses += 1
        if guess_by == 'u':
            guess = input(f"Guess {num_guesses} is: ").lower()
        else:
            print(f"Guess {num_guesses} is: {guess}")

        flags = []
        while not flags:
            flag_str = input("Enter flags (b/g/y): ")
            flags = parse_flags(flag_str)

        if flags[0] == "remove":
            candidates.remove(guess)
            num_guesses -= 1
            continue

        tuple = (guess, flags)
        guesses.append(tuple)
        if flag_str == 'ggggg':
            print("Solved in {} guesses.".format(num_guesses))
            return True
        else:
            candidates = eliminate(candidates, guess, flags)


def play_old(lst):
    print("Let's play Wordle!")

    num_guesses = 0
    candidates = lst
    guesses = []

    while True:
        if not candidates:
            print("No candidates left, I give up...")
            return False

        char_freq = character_frequencies(candidates)
        word_scores = score_words(candidates, char_freq)
 
        clist = get_candidate_sorted_list(word_scores)
        score, guess = clist[0]

        show_top_n(clist, 10)

        num_guesses += 1
        print(f"Guess {num_guesses} is: {guess}")

        flags = []
        while not flags:
            flag_str = input("Enter flags (b/g/y): ")
            flags = parse_flags(flag_str)

        if flags[0] == "remove":
            candidates.remove(guess)
            num_guesses -= 1
            continue

        tuple = (guess, flags)
        guesses.append(tuple)
        if flag_str == 'ggggg':
            print("Solved in {} guesses.".format(num_guesses))
            return True
        else:
            candidates = eliminate(candidates, guess, flags)

def test(dict_path):

    master_list = load_word_list(dict_path)
    dict_len = len(master_list)

    print("Loaded {} words from dictionary.".format(dict_len))

    NUM_TESTS = 1000

    for t in range(NUM_TESTS):
        pass

def choose_dict():
    print("Please choose a dictionary to use:")
    files = [f for f in os.listdir('dicts') if f.endswith('dict')]
    if not files:
        print(f"No dictionary found.")
        return None
    else:
        for i, f in enumerate(files):
            print(f"{i + 1}. {f}")

        while True:
            choice = input(f"Enter a number to pick (1-{len(files)}), or 0 to quit: ")
            try:
                choice = int(choice)
                if choice == 0:
                    return None
                if 1 <= choice <= len(files):
                    return join('dicts', files[choice - 1])
                else:
                    print("Invalid choice. Please enter a number between 1 and", len(files))
            except ValueError:
                print("Invalid choice. Please enter a number.")

def main():
    while True:
        dict_path = choose_dict()
        if dict_path == None:
            break

        wlist = load_word_list(dict_path)
        dict_len = len(wlist)
        print(f"Loaded {dict_len} words from dictionary.")

        if play(wlist):
            print("Done.")
        else:
            print("Solution was not found")

if __name__ == '__main__':
    main()
