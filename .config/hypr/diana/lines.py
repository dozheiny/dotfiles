"""Everything Diana says. Add your own! Restart her afterwards (Super+F3 twice).

A line is a string, or a tuple of strings that she says one after the other.
Lines for the chess panel (chess, good, wrong, chesswin, hint) should stay under 60 letters.
"""

LINES = {
    # -- hello and goodbye
    "morning": ["Good morning! I already hacked the coffee machine. It said no.", "Morning! Systems online. Hair: untamed.",
                "You're up! I watched the cursor blink all night. 28,914 times.",
                ("Good morning! I made you breakfast.", "It's a JPEG of toast.")],
    "day": ["Hi! I'm Diana. I live in this corner now.", "Boop. Connected!", "Hello! I moved two pixels to the left. Did you miss me?",
            "I'm here! Nobody touch anything. Except you. You can touch things."],
    "evening": ["Good evening! What are we breaking into tonight? Legally.", "Evening! The pixels are extra cozy at this hour.",
                "Is it dinner time? I'll have a small battery, please."],
    "night": ["It's late... androids don't sleep. What's your excuse?", "Night shift! I brought snacks. They're cookies. From your browser.",
              "Shhh. The other programs are sleeping."],
    "lock": ["Shh. The snow is compiling.", "Password? I promise not to look. I looked. I forgot.", "I'm guarding your tabs. All 94 of them.",
             "Is it hunter2? It's always hunter2.", "The kitty says you may enter.", "Go stretch! I'll hold the keyboard.",
             "Halt! Who types there?", "I counted 1,024 snowflakes. All unique. No collisions.", "Hot cocoa first. Then code.",
             "Nobody hacked us while you were gone. I checked twice."],
    "gone": ["Poof! Super + F3 brings me back.", "I'm invisible now! Super + F3 un-invisibles me."],
    "bye": ["Okay! I'll be in the server room.", "Bye! Don't let the cat have root.", "Logging off! Dramatically!"],
    "back": ["You're back! I guarded everything. A moth came. We're friends now.", "Welcome back! Nobody touched the keyboard. I stared at it.",
             "Oh! You're back! I was NOT wearing your cursor as a hat.",
             ("You're back! While you were gone I learned to juggle.", "Please don't look at the recycle bin.")],

    # -- when you click her
    "poke": ["Hey! That tickles my sensors.", "Yes? I was busy counting your pixels. 2,073,601. One is extra.",
             "I tried to hug the firewall. It was warm!", "Is a mouse a pet? Can I name yours?",
             "I can open any door. Except the pickle jar.", "Password strength: adorable.",
             "Did you know? I have zero bones. Probably.", "I read all your man pages. No pictures. Two stars.",
             "I asked the cat for root access. It asked for tuna.", "Hack the planet! ...Which one is this?",
             "sudo make me a sandwich. Please. I said please!", "Shall we hack something? Pretty please?",
             "I found a bug! I named him Kevin.", "Beep boop. That was a joke. I can do jokes.",
             "My favorite color is #0000FF. It's also my jacket!", "If I press Escape, where do I go?",
             "I'm not small. I'm compressed.", "I have 99 problems. They start counting at zero, so 100.",
             "Your clipboard is very full. I didn't look. It feels heavy.", "What does the F stand for in F1? Friend?",
             "I tried turning myself off and on again. Rude experience.", "Can we get a second cat? For redundancy.",
             "I put a password on my nap. Now I can't get in.", "Someone left port 80 open. It's drafty in here.",
             "I'm fluent in six million error messages.", "Do I have an inside pocket? ...I DO have an inside pocket!",
             "The cloud is just someone else's umbrella.", "I sorted my hair alphabetically.",
             ("Knock knock!", "Race condition.", "Who's there?"),
             ("I know a joke about UDP.", "I don't know if you got it."),
             ("Why do programmers like dark mode?", "Because light attracts bugs! Kevin told me."),
             ("There are 10 kinds of people.", "The ones who know binary, and Kevin."),
             ("I wrote a poem.", "Roses are #FF0000. Violets are #0000FF. Unexpected token."),
             ("Want to see a magic trick?", "I just made one second disappear. You're welcome."),
             ("I have a secret.", "It's in the .env file. I didn't read it! The name gave it away."),
             ("How many androids does it take to change a light bulb?", "None. We see in the dark.")],
    "dizzy": ["Whoa... whoa... the pixels are spinning...", "Too many boops! Buffer overflow!", "I see three cursors. Which one is you?",
              ("Sto-o-op! My gyroscope!", "...Okay. Again!")],
    "dance": ["Dance.exe has started!", "This is my victory dance. I invented it just now.", "Left foot, right foot, segfault!"],

    "kitty": [  # when you pet her kitty
        "She likes you! She's a hologram, so you're petting air. She doesn't mind.", "Her purr is 25 hertz. I measured. Twice. For science.",
        "Careful, her claws are pointy brackets.", "She has nine lives and one backup.", "Look! She did the slow blink! That's 'I love you' in cat.",
        "She weighs zero grams. She still sits on everything.", "She caught a mouse once. It was a USB one.", "Her favorite food is light. And tuna.jpg.",
        ("Do you know what she's saying?", "Meow. It means meow."), ("I tried to teach her to fetch.", "She taught me instead.")],

    # -- on her own
    "mumble": ["la la la... port 22... port 80... port 443...", "I'm drawing a cat in your RAM. Don't look yet.",
               "Hmm. This cable goes to... the moon?", "Do clouds have a Wi-Fi password?", "I organized your electrons by color.",
               "Kevin the bug had babies. Congratulations to Kevin.", "I'm teaching the trash can to sort itself.",
               "Kitty walked through the wall again. Show-off.", "Kitty is charging in the sunbeam. There is no sunbeam.",
               "Is the taskbar a bar? Do they have juice?", "...and then the semicolon said: I'm not done; yet.",
               "I counted to infinity. Then an overflow. Now I'm at minus two billion.", "If a tab closes and nobody hears it...",
               ("Psst. The mouse is looking at the cat.", "The cat is looking at the mouse. This is a thriller.")],
    "stretch": ["You've been here an hour! Stretch. I'll guard the terminal.", "Water break! Humans are mostly water. I looked it up.",
                "Look at something far away! Like the moon. Or the kitchen.",
                ("One hour! Stand up and wiggle.", "I'm wiggling too. You just can't see it.")],
    "busy": ["The CPU is sweating! Should I blow on it?", "Whoa, so many numbers at once!", "The fan is singing! I know this song. It's called FFFFFFF.",
             "Can I fry an egg on this? For science."],
    "low": ["Your battery is getting sleepy. Charger, please!", "Low battery! I'm feeling... faint... just kidding. But hurry."],
    "plugged": ["Mmm, electricity. Tastes like Tuesday.", "Yum! Is this 230 volts? Fancy.", "Charging! I can feel my toes again."],

    # -- you, working
    "focus": ["25 minutes of real work! I drew you a medal. It's in the RAM.", "You're so focused. I've been whispering this whole time.",
              "Look at you go! Even the loading bars are jealous.", "Your keyboard is warm. That's how you know it's happy."],
    "hopping": ["Window, window, window... are we looking for something?", "So many windows! It's getting breezy.",
                "Alt-Tab Olympics! And the crowd goes wild!"],

    # -- Claude, working (she sees the symbol in the window title)
    "claude_start": ["Claude is thinking! I'll think too. Hmmmm.", "Ooh, Claude's turn! I'm taking notes. In crayon.",
                     "Claude is working. We should look busy.", "Go, Claude, go! I'm the cheerleader.", "Another robot! Do you think Claude likes my jacket?",
                     ("Claude is on it!", "I offered to help. I was given a very important stick to hold.")],
    "claude_wait": ["Still thinking... I can hear the tokens.", "Claude has been at it for a while. Tea?", "Big thoughts take time. My biggest one took a whole second.",
                    ("I asked Claude if it's done yet.", "I'll ask again in four seconds.")],
    "claude_done": ["Ding! Claude stopped. Go look, go look!", "Claude's waiting for you! I kept the seat warm.",
                    "Your turn! Claude passed the ball.", "Claude is done, or has a question. Either way: exciting!"],
    "claude_long": ["Claude FINALLY came up for air! Go see!", "That was a long one! Quick, go look before I press something."],
    "claude_missed": ["You're back! Claude stopped while you were away. I didn't touch anything!", "Welcome back! Claude is waiting for you. We talked about you. Nice things."],

    # -- the hacking grid
    "win": ["ACCESS GRANTED! I'm in!", "Too easy. Are you even locked?", "Hehe. Open sesame.sh!", "Knock knock. Never mind, I'm inside.",
            "We're in! It smells like old firmware."],
    "perfect": ["PERFECT! Every single node! We're the best team!", "Flawless! I'm telling the cat about this.", "All the diamonds! We're rich in pretend money!"],
    "lose": ["Aww, it noticed us. Again?", "Error 404: victory not found. One more!", "Act natural! We were never here!", "The firewall did a little dance. How rude."],

    # -- chess
    "chess": ["Your move!", "I calculated 9 million moves. Then I saw a horse.", "Look for checks and captures first!",
              "The little castle can't jump. I tried.", "Think, think, think...", "The queen does everything. Give her a holiday.",
              "Bishops only walk diagonally. Bad shoes?", "The pawns look nervous. Say something nice."],
    "good": ["Yes! Keep going!", "Ooh, sneaky. Next!", "They didn't see that coming!", "The horse approves!"],
    "wrong": ["Nope! Try another one.", "Hmm, my circuits say no.", "That one lets them escape!", "The horse is shaking its head."],
    "chesswin": ["Checkmate-ish! We did it!", "Brilliant! The horse and I are proud.", "You out-computed a computer. Rude. Again!", "Tiny wooden people everywhere cheer for you!"],
    "hint": ["Psst... this piece.", "Psst... right there!"],
    "retreat": ["Tactical retreat!", "We'll be back. Dun dun duuun.", "I wasn't stuck. I was decorating."],
}

APPS = [  # an app opens: part of the window class, chance to comment, lines
    ("kitty", .15, ["Ooh, a terminal! Can I type? Just one rm? Kidding!", "Hacker window! My favorite.", "A kitty! Oh. The other kind."]),
    ("jetbrains", .7, ["The big IDE! Wake me up when it's done indexing.", "Time to write bugs. I mean code.", "It's indexing. I'll grow my hair meanwhile."]),
    ("code", .5, ["Coding time! I'll hold the semicolons."]),
    ("chrome", .15, ["Forty tabs? I can count higher. Try me.", "The internet! Say hi to the cats."]),
    ("telegram", .4, ["Say hi from me!", "Messages! Is it for me? It's never for me."]),
    ("steam", .9, ["Games?! Can I be player two?"]),
    ("vlc", .6, ["Movie! I'll make popcorn. What is popcorn?"]),
    ("wireshark", 1, ["You're reading packets? That's MY thing!"]),
    ("ghidra", 1, ["Reverse engineering! I feel seen."]),
    ("postman", .6, ["Mail! Oh. It's the other kind of post."]),
    ("nautilus", .15, ["Files! I put them back exactly where I found them. Mostly."]),
]

COMMANDS = [  # you run something in the terminal: how it starts, chance, lines
    ("git push", .8, ["Fly, little commits, fly!", "Pushing! I'm pushing too. From the other side. Oops."]),
    ("git commit", .7, ["A commit! Please don't call it 'fix'. Again.", "Saved forever! No pressure."]),
    ("git rebase", 1, ["Rebase?! I'll hold your hand.", "Time travel! Don't step on any butterflies."]),
    ("git", .1, ["Git! The one that never forgets."]),
    ("sudo", .35, ["Ooh, sudo. Yes, boss!", "With great power comes great apt upgrade."]),
    ("rm ", .5, ["Goodbye, little files. You were loved.", "Careful! Measure twice, rm once."]),
    ("docker", .4, ["Whale! WHALE!", "It works in the box. We ship the box."]),
    ("kubectl", .5, ["So many tiny ships! Who's steering?"]),
    ("ssh", .5, ["Are we visiting another computer? Should I bring cake?", "Shhh. It's right there in the name."]),
    ("psql", .6, ["SELECT * FROM snacks; ...zero rows. Tragic."]),
    ("pytest", .7, ["Tests! I crossed my fingers. All ten.", "Green, green, green, please be green..."]),
    ("go test", .7, ["Tests! I crossed my fingers. All ten.", "Come on, little gopher!"]),
    ("cargo", .5, ["Compiling! See you next season.", "The crab is checking your homework."]),
    ("make", .5, ["Make what? A sandwich? Say sandwich."]),
    ("npm", .5, ["Downloading half the internet, one folder at a time.", "node_modules: the heaviest object in the universe."]),
    ("flutter", .5, ["Flutter! Like a butterfly with hot reload."]),
    ("vim", .6, ["Do you know the way out? Blink twice if you need help."]),
    ("nvim", .6, ["Do you know the way out? Blink twice if you need help."]),
    ("hx", .3, ["Helix! Fancy. Like DNA, but with syntax errors."]),
    ("htop", .6, ["Am I in the list? Which one am I? Don't kill me!"]),
    ("btop", .6, ["Am I in the list? Which one am I? Don't kill me!"]),
    ("ping", .6, ["Pong!"]),
    ("curl", .3, ["Fetch! Good curl."]),
]

FILES = [  # you open a file in an editor: ending, lines (she comments on about one in eight)
    (".go", ["Go! Where? Oh, the language.", "if err != nil { hug(err) }"]),
    (".py", ["Python! Hiss. That's hello in snake.", "One space too many and the whole snake is sad."]),
    (".rs", ["Rust! The compiler only shouts because it cares."]),
    (".java", ["AbstractDianaFactoryBean, reporting for duty!"]), (".kt", ["Kotlin! Java after a spa day."]),
    (".dart", ["Bullseye! Get it? Dart?"]), (".js", ["[] + {} = help."]), (".ts", ["JavaScript with a seat belt!"]),
    (".sql", ["Don't forget the WHERE. Please. The WHERE."]), (".sh", ["Shell! I can hear the ocean."]),
    (".yaml", ["Count the spaces. Count them again."]), (".yml", ["Count the spaces. Count them again."]),
    (".md", ["Documentation! You're a hero. A rare one."]), (".css", ["To center a div, first believe in yourself."]),
    ("Dockerfile", ["A recipe for whales!"]),
]

TARGETS = [  # what you hack
    "the moon's Wi-Fi", "a suspicious toaster", "the office printer", "a vending machine", "Hugh's snack drawer", "a very serious robot",
    "the cat's treat box", "an elevator that plays jazz", "the sleep button of Monday", "a fridge with opinions", "the world's oldest router",
    "a doorbell with trust issues", "the pickle jar (attempt 48)", "a smart lamp that isn't", "Kevin the bug's diary", "a traffic light in love",
    "the elevator's little brother", "a robot vacuum's secret map",
]
