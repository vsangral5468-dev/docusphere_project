import datetime

QUOTES = [
    "The only way to do great work is to love what you do. – Steve Jobs",
    "Success is not final, failure is not fatal: it is the courage to continue that counts. – Winston Churchill",
    "Don’t watch the clock; do what it does. Keep going. – Sam Levenson",
    "The future belongs to those who believe in the beauty of their dreams. – Eleanor Roosevelt",
    "It always seems impossible until it’s done. – Nelson Mandela",
    "Believe you can and you’re halfway there. – Theodore Roosevelt",
    "You miss 100% of the shots you don’t take. – Wayne Gretzky",
    "You only live once, but if you do it right, once is enough. – Mae West",
    "Whether you think you can or you think you can’t, you’re right. – Henry Ford",
    "Act as if what you do makes a difference. It does. – William James",
    "Hardships often prepare ordinary people for an extraordinary destiny. – C.S. Lewis",
    "Keep your face always toward the sunshine—and shadows will fall behind you. – Walt Whitman",
    "The best time to plant a tree was 20 years ago. The second best time is now. – Chinese Proverb",
    "What we achieve inwardly will change outer reality. – Plutarch",
    "The only limit to our realization of tomorrow is our doubts of today. – Franklin D. Roosevelt",
    "Perfection is not attainable, but if we chase perfection we can catch excellence. – Vince Lombardi",
    "Go confidently in the direction of your dreams. Live the life you have imagined. – Henry David Thoreau",
    "If opportunity doesn’t knock, build a door. – Milton Berle",
    "Quality is not an act, it is a habit. – Aristotle",
    "Don’t be pushed by your problems; be led by your dreams. – Ralph Waldo Emerson",
    "What you get by achieving your goals is not as important as what you become by achieving your goals. – Zig Ziglar",
    "Dream big and dare to fail. – Norman Vaughan",
    "It does not matter how slowly you go as long as you do not stop. – Confucius",
    "The harder the conflict, the more glorious the triumph. – Thomas Paine",
    "Believe in yourself and all that you are. – Christian D. Larson",
    "A year from now you may wish you had started today. – Karen Lamb",
    "You are never too old to set another goal or to dream a new dream. – C.S. Lewis",
    "Everything you’ve ever wanted is on the other side of fear. – George Addair",
    "Strive not to be a success, but rather to be of value. – Albert Einstein",
    "The secret of getting ahead is getting started. – Mark Twain"
]

def get_quote_of_the_day():
    idx = datetime.date.today().day % len(QUOTES)
    return QUOTES[idx]
