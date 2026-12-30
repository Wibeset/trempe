"""The English words of the site: the same names as the French ones in build.py, in the same order.

The app will be in English at launch. Until its screens are captured in English, the FAQ says that they are French.
"""

PAGES = [
    # source, folder, title, description, breadcrumb
    ("home", "", "{{name}}: workout journal and routine builder for iPhone",
     "Build your workout routines from A to Z, or just log “legs”. Tabata, AMRAP and EMOM timers, 12 ready-made routines and your progress, on iPhone.", ""),
    ("tabata", "tabata-timer/", "Free Tabata timer online, no ads: {{name}}",
     "A free Tabata timer with no ads and no sign-up. Set the work, rest and rounds, and read it from across the room. Classic 20/10, 8 rounds by default.", "Tabata timer"),
    ("emom", "emom-timer/", "Free EMOM timer online, no ads: {{name}}",
     "A free EMOM timer with no ads and no sign-up. Choose your rounds and how long each one lasts, and hear a beep every minute on the minute.", "EMOM timer"),
    ("amrap", "amrap-timer/", "Free AMRAP timer with round counter: {{name}}",
     "A free AMRAP timer with no ads and no sign-up. Choose your minutes, tap at every round and see your score at the end.", "AMRAP timer"),
    ("assistance", "support/", "Support: {{name}}",
     "A question about {{name}}, your routines or your journal? Find the answers, and how to reach us.", "Support"),
    ("confidentialite", "privacy/", "Privacy: {{name}}",
     "{{name}} has no account and no server: your workouts stay on your iPhone. Here are the details.", "Privacy"),
    ("conditions", "terms/", "Terms of use: {{name}}",
     "The terms of use of {{name}}: the trial, the single purchase, your health and your data.", "Terms"),
]

WORDS = {
    "lang": "en",
    "locale": "en_CA",
    "updated": "December 30, 2026",
    "soon": "Coming soon",
    "soon_small": "Coming soon",
    "get": "Download on the App Store",
    "get_small": "Get the app",
    "what": "Workout journal for iPhone",
    "og_image": "og.png",
    "og_alt": "Your routine from A to Z. Or just “legs”.",
    "breadcrumb": "Breadcrumb",
    "skip": "Skip to content",
    "sections": "Sections",
    "help": "Help",
    "nav": (("toi", "All in or easy"), ("app", "The app")),
    "nav_help": (("routines", "Routines"), ("questions", "Questions")),
    "home_label": "home",
    "timers": "Free timers",
    "other_timers": "The other timers",
    "others_say": "These timers come from {{name}}, a workout journal for iPhone. In the app, you chain them in one routine, and every session is logged.",
    "see_app": "See the app",
    "start": "Start the timer",
    "length": "Length",
    "timer": "Timer",
    "close": "Close the timer",
    "sounds": "Sounds",
    "pause": "Pause",
    "add_round": "+ 1 round",
    "ready_made": "Ready-made settings",
    "less": "Less",
    "more": "More",
    "fields": {"work": "Work, in seconds", "rest": "Rest, in seconds", "rounds": "Rounds", "every": "Each round, in seconds", "minutes": "Minutes"},
    "sets": {"tabata": (("Classic 20/10", "20,10,8"), ("Beginner 15/15", "15,15,8"), ("Longer 40/20", "40,20,8")),
             "emom": (("10 minutes", "10,60"), ("20 minutes", "20,60"), ("E2MOM, 20 minutes", "10,120")),
             "amrap": (("7 minutes", "7"), ("12 minutes", "12"), ("20 minutes", "20"))},
    "tagline": "So, what did you do today?",
    "footer": "Footer",
    "home": "Home",
    "write": "Email us",
    "makers": "From the same makers",
    "made": 'Made with <span role="img" aria-label="love">♥</span> by <a href="https://wibeset.ca">Wibeset</a>, in Canada.',
}

FAQ = [
    ("Can I create my own routines?", "Yes, from A to Z. You put blocks together (warm-up, strength, Tabata, AMRAP, EMOM, cool-down), choose the exercises, sets, weights and rests, and arrange them in any order you like."),
    ("I don’t want to count anything. Is it for me?", "Yes. Tap “Legs” and it’s logged. It counts as much as anything else: for your week, your calendar and your milestones."),
    ("I’m a beginner. Where do I start?", "The first time you open the app, you choose how many times a week you want to move and whether you have equipment. {{name}} then suggests routines you can do."),
    ("Do I need equipment?", "No. Eight of the twelve included routines need nothing at all. If you have weights, there’s plenty for you too."),
    ("Can I try it before buying?", "Yes. You log {{trial}} sessions to try everything. After that it’s a single purchase, never a subscription. Without it, the timers stay free and your journal stays readable and exportable. Refunds are handled by Apple."),
    ("Is my data private?", "Yes. There’s no account, no server and no advertising. Your journal is saved on your iPhone and we never receive it."),
    ("What if I change iPhones?", "{{name}} doesn’t sync with iCloud at the moment. Your journal is part of your iPhone’s backup and comes back when you restore it."),
    ("Can I get my data out?", "Yes, at any time. The journal exports to a CSV file, which opens in Numbers or Excel."),
    ("Which devices does it run on, and in what language?", "On iPhone, with iOS 18 or later. The app will be available in English and French at launch. The screens on this page show the French version."),
]

# Poster and filters are shared with the French: name, length, exercises.
ROUTINES = {
    "huit-fois-vingt": ("Eight times twenty", "4 min", "Tabata. Jumping lunges and plank"),
    "cinq-par-cinq": ("Five by five", "5 × 5", "Strength. Squat, bench press, row"),
    "chaque-minute": ("Every minute", "12 min", "EMOM. Push-ups and squats"),
    "douze-minutes": ("Twelve minutes", "12 min", "AMRAP. Burpees, swings and squats"),
    "souffle-court": ("Out of breath", "10 min", "Tabata. High knees and jump rope"),
    "lechelle": ("The ladder", "18 min", "Pyramid. Push-ups and leg raises"),
    "dix-minutes-de-calme": ("Ten minutes of calm", "10 min", "Hips, back and shoulders"),
    "vingt-et-un": ("Twenty-one, fifteen, nine", "15 min", "For time. Thrusters and pull-ups"),
    "ventre-solide": ("Solid core", "7 min", "Tabata. Plank, mountain climbers, leg raises"),
    "haut-du-corps": ("Upper body", "3 blocks", "Strength. Shoulders, back and dips"),
    "sept-minutes": ("Seven minutes", "7 min", "AMRAP. Burpees, and that’s it"),
    "cent-pompes": ("A hundred push-ups", "15 min", "For time. Bodyweight only"),
}

FORMATS = [
    ("tabata", "Tabata", "4 min", "Short, all-out efforts, followed by even shorter rests.",
     "Eight times twenty", [("Jumping lunges", "20 s"), ("Rest", "10 s"), ("Plank", "20 s"), ("Rest", "10 s")], "Eight 20-second efforts in all."),
    ("amrap", "AMRAP", "12 min", "As many rounds as possible before time runs out, at a pace you can hold.",
     "Twelve minutes", [("Burpees", "10"), ("Swings", "15"), ("Squats", "20")], "Then you start over, until the end."),
    ("emom", "EMOM", "12 min", "One effort at the top of every minute. Whatever is left is your rest.",
     "Every minute", [("Push-ups", "12"), ("Squats", "15")], "The faster you go, the more you rest."),
    ("for-time", "For time", "15 min max", "All the work, as fast as you can, with clean movements.",
     "Twenty-one, fifteen, nine", [("Thrusters", "21, 15, 9"), ("Pull-ups", "21, 15, 9")], "Your time is saved, so you can beat it next time."),
    ("force", "Strength", "5 × 5", "Heavy sets and real rests.",
     "Five by five", [("Back squat", "5 × 5"), ("Bench press", "5 × 5"), ("Barbell row", "5 × 5")], "Two minutes of rest between sets."),
    ("pyramide", "Pyramid", "18 min", "One more rep on every rung, then back down.",
     "The ladder", [("Push-ups", "1 to 10, then 10 to 1"), ("Leg raises", "Same")], "The middle is the hardest. After that, it’s all downhill."),
    ("libre", "Open", "Up to you", "A stopwatch, and you do what you want.",
     "Whatever you feel like", [("A yoga class", ""), ("A hockey game", ""), ("An hour of climbing", "")], "Everything counts, everything can be logged."),
    ("calme", "Calm", "10 min", "Gently, without counting.",
     "Ten minutes of calm", [("Hips", "4 min"), ("Back", "3 min"), ("Shoulders", "3 min")], "For the days when your body says no."),
]

EXERCISES = ["Back squat", "Pull-ups", "Burpees", "Deadlift", "Push-ups", "Jump rope", "Hip thrust", "Plank", "Bench press", "Swings",
             "Jumping lunges", "Dips", "Rower", "Overhead press", "Mountain climbers", "Thrusters", "Barbell row", "Leg raises", "Front squat", "Curls",
             "High knees", "Leg press", "Squats", "Lateral raises", "Lunges", "Lat pulldown"]
