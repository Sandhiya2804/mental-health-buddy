
import random
import sqlite3
import os
import datetime

MOTIVATIONAL_QUOTES = [
    "Believe in yourself and all that you are.",
    "You are stronger than you think.",
    "Every day is a new beginning.",
    "You are capable of amazing things.",
    "Keep going, you are doing great!",
    "This too shall pass.",
    "You have overcome challenges before, you can do it again.",
    "Small steps every day lead to big changes.",
    "You are not alone."
]

JOURNALING_PROMPTS = [
    "What are three things you are grateful for today?",
    "Describe a moment when you felt truly at peace.",
    "What is something you are proud of?",
    "Write about a challenge you overcame.",
    "How do you take care of yourself when stressed?",
    "What are 3 things that made you smile today?",
    "What is one thing you can do for yourself this week?"
]

def get_motivational_quote():
    return random.choice(MOTIVATIONAL_QUOTES)

def get_journaling_prompt():
    # Rotate through prompts by date
    today = datetime.date.today().toordinal()
    idx = today % len(JOURNALING_PROMPTS)
    return JOURNALING_PROMPTS[idx]

def init_db():
    conn = sqlite3.connect('buddy_data.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS mood (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        mood INTEGER
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS chat_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        user_input TEXT,
        bot_response TEXT
    )''')
    conn.commit()
    conn.close()

def save_user_mood(mood):
    conn = sqlite3.connect('buddy_data.db')
    c = conn.cursor()
    c.execute("INSERT INTO mood (date, mood) VALUES (?, ?)", (str(datetime.date.today()), mood))
    conn.commit()
    conn.close()

def save_chat_history(user_input, bot_response):
    conn = sqlite3.connect('buddy_data.db')
    c = conn.cursor()
    c.execute("INSERT INTO chat_history (timestamp, user_input, bot_response) VALUES (?, ?, ?)",
              (datetime.datetime.now().isoformat(), user_input, bot_response))
    conn.commit()
    conn.close()

def show_history():
    conn = sqlite3.connect('buddy_data.db')
    c = conn.cursor()
    c.execute("SELECT timestamp, user_input, bot_response FROM chat_history ORDER BY id DESC LIMIT 10")
    rows = c.fetchall()
    if not rows:
        print("Buddy: No chat history found.")
    else:
        print("Buddy: Here are your last 10 interactions:")
        for row in rows:
            print(f"[{row[0]}] You: {row[1]} | Buddy: {row[2]}")
    conn.close()

def chat():
    init_db()
    print("Hello! I'm your Mental Health Buddy. How can I support you today?")
    print("Type 'quote' for a motivational quote, 'journal' for a journaling prompt, 'mood' to rate your mood, 'history' to view your chat history, or 'exit' to leave.")
    while True:
        user_input = input("You: ").strip()
        lowered = user_input.lower()
        bot_response = ""
        if lowered == 'quote':
            quote = get_motivational_quote()
            print("Buddy:", quote)
            bot_response = quote
        elif lowered == 'journal':
            prompt = get_journaling_prompt()
            print("Buddy:", prompt)
            bot_response = prompt
        elif lowered == 'mood':
            print("Buddy: On a scale of 1-10, how would you rate your mood today?")
            while True:
                mood_input = input("Your mood (1-10): ").strip()
                if mood_input.isdigit() and 1 <= int(mood_input) <= 10:
                    save_user_mood(int(mood_input))
                    print("Buddy: Thank you for sharing. Your mood has been recorded.")
                    bot_response = f"Mood recorded: {mood_input}"
                    break
                else:
                    print("Buddy: Please enter a number between 1 and 10.")
        elif lowered == 'history':
            show_history()
            bot_response = "Displayed chat history."
        elif lowered == 'exit':
            print("Buddy: Take care! Remember, you are not alone.")
            bot_response = "Session ended."
            save_chat_history(user_input, bot_response)
            break
        elif any(word in lowered for word in ['anxious', 'sad', 'stressed', 'upset', 'worried', 'down', 'depressed', 'angry', 'overwhelmed']):
            resp = "I'm sorry you're feeling that way. Here's a quote for you: 'This too shall pass.'"
            print(f"Buddy: {resp}")
            print("Buddy: Would you like a journaling prompt to help process your feelings? (yes/no)")
            follow_up = input("You: ").strip().lower()
            if follow_up == 'yes':
                prompt = get_journaling_prompt()
                print("Buddy:", prompt)
                bot_response = f"{resp} | Prompt: {prompt}"
            else:
                bot_response = resp
        else:
            resp = "I'm here to listen. Tell me more or type 'quote', 'journal', 'mood', 'history', or 'exit'."
            print(f"Buddy: {resp}")
            bot_response = resp
        if lowered != 'history':
            save_chat_history(user_input, bot_response)

if __name__ == "__main__":
    chat()
