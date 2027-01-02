"""
Author: Sparsh Gupta
Date completed: 12-07-26
KBC (Kaun Banega Crorepati) - Quiz Game
----------------------------------------
An upgraded version of a simple quiz script, rebuilt with classes,
file handling, exception handling, and a few Python tricks.

Concepts demonstrated (search for the comment tags to find each one):
  [MODULE/IMPORT] [OOP] [CONSTRUCTOR] [CLASS VAR] [STATIC METHOD]
  [DOCSTRING] [F-STRING] [ENUMERATE] [LAMBDA] [LIST SLICING]
  [DICT] [EXCEPTION HANDLING] [FINALLY] [CUSTOM ERROR] [FILE I/O]
  [MATCH-CASE] [WALRUS] [FOR-ELSE] [GLOBAL VS LOCAL] [MAIN GUARD]
"""

import json          
import os            
import random         

LEADERBOARD_FILE = "leaderboard.json"   


class InvalidAnswerError(Exception):
    """Raised when the player enters something that isn't 1-4."""
    pass


class Question:
    """Represents a single quiz question with 4 options and a correct answer."""

    def __init__(self, text, options, correct_index):
        """
        text          : the question string
        options       : list of 4 option strings
        correct_index : correct answer as '1'..'4' (string, matches user input)
        """
        self.text = text
        self.options = options
        self.correct_index = correct_index

    def show(self, number):
        """Prints the question nicely. [F-STRING] [ENUMERATE]"""
        print(f"\nQuestion {number}: {self.text}")
        for i, option in enumerate(self.options, start=1):   # [ENUMERATE]
            print(f"  {i}. {option}")

    def is_correct(self, answer):
        return answer == self.correct_index


class KBCGame:
    # Prize ladder + "safe" milestones (money you keep even if you lose after this point)
    PRIZES = [1000, 5000, 10000, 20000, 50000, 100000, 250000, 500000, 1000000, 10000000]
    SAFE_LEVELS = {2, 5}   # after Q3 (index 2) and Q6 (index 5) money is locked in

    def __init__(self, player_name):
        self.player_name = player_name
        self.money = 0
        self.locked_money = 0
        self.lifelines = {"fifty_fifty": True, "skip": True}
        self.questions = self._load_questions()

    @staticmethod
    def _load_questions():
        """[STATIC METHOD] doesn't need 'self' - just builds the question bank."""
        bank = [
            Question("What is the capital of India?",
                      ["Mumbai", "Delhi", "Pune", "Kanpur"], "2"),
            Question("Which planet do we live on?",
                      ["Mars", "Pluto", "Earth", "Jupiter"], "3"),
            Question("How many weeks are there in a year?",
                      ["26", "55", "65", "52"], "4"),
            Question("What is the national animal of India?",
                      ["Tiger", "Lion", "Peacock", "Cheetah"], "1"),
            Question("How many continents are there on Earth?",
                      ["4", "7", "2", "8"], "2"),
            Question("Who wrote the Indian national anthem?",
                      ["Bankim Chandra", "Rabindranath Tagore", "Sarojini Naidu", "Mahatma Gandhi"], "2"),
            Question("What is the largest ocean on Earth?",
                      ["Atlantic", "Indian", "Arctic", "Pacific"], "4"),
            Question("Which gas do plants absorb from the air?",
                      ["Oxygen", "Nitrogen", "Carbon Dioxide", "Hydrogen"], "3"),
            Question("What is the smallest prime number?",
                      ["0", "1", "2", "3"], "3"),
            Question("Which language is this game written in?",
                      ["Java", "C++", "Python", "Ruby"], "3"),
        ]
        random.shuffle(bank)         
        return bank[:5]               

    def use_fifty_fifty(self, question):
        """Removes 2 wrong options. Returns the trimmed list of (label, option) pairs."""
        correct = question.correct_index
        wrong_indices = [str(i) for i in range(1, 5) if str(i) != correct]
        remove = random.sample(wrong_indices, 2)
        remaining = [(str(i), opt) for i, opt in enumerate(question.options, start=1)
                     if str(i) not in remove]
        return remaining

    def ask_question(self, index):
        """Handles one question: display, get input, validate, check answer."""
        question = self.questions[index]
        question.show(index + 1)

        while True:
            try:
                
                if index >= 2 and any(self.lifelines.values()):
                    self._offer_lifeline(question)

                answer = input("\nYour answer (1-4), or 'q' to quit: ").strip()

                if answer.lower() == "q":
                    return None 

                if answer not in {"1", "2", "3", "4"}:
                    raise InvalidAnswerError(f"'{answer}' is not a valid option.")

            except InvalidAnswerError as e:
                print(f"  {e} Please enter a number from 1 to 4.")
                continue
            else:
                
                return question.is_correct(answer)
            finally:
                pass  

    def _offer_lifeline(self, question):
        choice = input(
            "Use a lifeline? (f = 50-50, s = skip question, enter = no): "
        ).strip().lower()

        match choice:                    
            case "f" if self.lifelines["fifty_fifty"]:
                self.lifelines["fifty_fifty"] = False
                remaining = self.use_fifty_fifty(question)
                print("Remaining options:")
                for label, opt in remaining:
                    print(f"  {label}. {opt}")
            case "s" if self.lifelines["skip"]:
                self.lifelines["skip"] = False
                print("Question skipped won't count against you (auto pass this round).")
            case _:
                pass  

    def play(self):
        print("=" * 45)
        print(f"WELCOME TO KBC, {self.player_name}!".center(45))
        print("=" * 45)

        for i in range(len(self.questions)):    
            result = self.ask_question(i)

            if result is None:
                print("\nYou chose to quit. Taking your locked-in money home.")
                break

            if result:
                self.money = self.PRIZES[i]
                print(f" Correct! You're now at ₹{self.money:,}")
                if i in self.SAFE_LEVELS:
                    self.locked_money = self.money
                    print(f" This amount is now SAFE: ₹{self.locked_money:,}")
            else:
                print("❌ Wrong answer! Game over.")
                self.money = self.locked_money   
                break
        else:
            
            print("\n🎉 You answered every question! You're a Crorepati!")

        print("=" * 45)
        print(f"Final winnings for {self.player_name}: ₹{self.money:,}".center(45))
        print("=" * 45)

        self._update_leaderboard()

    
    def _update_leaderboard(self):
        board = self._read_leaderboard()
        board[self.player_name] = max(board.get(self.player_name, 0), self.money)

        with open(LEADERBOARD_FILE, "w") as f:     
            json.dump(board, f, indent=2)

    @staticmethod
    def _read_leaderboard():
        if not os.path.exists(LEADERBOARD_FILE):   
            return {}
        try:
            with open(LEADERBOARD_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

    @staticmethod
    def show_leaderboard():
        board = KBCGame._read_leaderboard()
        if not board:
            print("\nNo scores yet. Be the first to play!")
            return

        print("\n🏆 LEADERBOARD 🏆")
       
        ranked = sorted(board.items(), key=lambda pair: pair[1], reverse=True)
        for rank, (name, score) in enumerate(ranked, start=1):   
            print(f"  {rank}. {name} - ₹{score:,}")



def main():
    """Entry point: shows a menu and lets the player pick an action."""
    while True:
        print("\n1. Play KBC")
        print("2. View Leaderboard")
        print("3. Exit")
        choice = input("Choose an option: ").strip()

        match choice:                       
            case "1":
                name = input("Enter your name: ").strip() or "Player"
                game = KBCGame(name)        
                game.play()
            case "2":
                KBCGame.show_leaderboard()
            case "3":
                print("Thanks for playing! Goodbye ")
                break
            case _:
                print("Invalid choice, try again.")


if __name__ == "__main__":     
    main()                      
