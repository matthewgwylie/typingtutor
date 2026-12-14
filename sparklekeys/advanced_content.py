"""Text for the advanced course, races, speed tests and Word Storm.

Everything here is plain ASCII so it can be typed on a US keyboard.
Book passages are from public-domain classics.
"""

COMMON_WORDS = """
the of and to a in is you that it he was for on are as with his they at be this have
from or one had by word but not what all were we when your can said there use an each
which she do how their if will up other about out many then them these so some her would
make like him into time has look two more write go see number no way could people my than
first water been call who oil its now find long down day did get come made may part over
new sound take only little work know place year live me back give most very after thing our
just name good sentence man think say great where help through much before line right too
mean old any same tell boy follow came want show also around form three small set put end
does another well large must big even such because turn here why ask went men read need land
different home us move try kind hand picture again change off play spell air away animal
house point page letter mother answer found study still learn should world high every near
add food between own below country plant last school father keep tree never start city earth
eye light thought head under story saw left few while along might close something seem next
hard open example begin life always those both paper together got group often run important
until children side feet car mile night walk white sea began grow took river four carry state
once book hear stop without second later miss idea enough eat face watch far really almost let
above girl sometimes mountain cut young talk soon list song being leave family
""".split()

BIGRAM_WORDS = """
the then there these other mother brother weather think thing thank three through
here where were there sure pure cure more store before score shore wore
and land hand stand band planned grand island
in into inside window winter print point mint tint pinch
on one only once long song strong among front money
at that what water late great state create plate
er her ever never river over under paper water letter better
re read real ready great tree free street three
st start stop still stand story first last most best fast
ing sing ring thing king bring spring string sting
""".split()

ALTERNATING_WORDS = """
the and for with they when both hand handle problem visual also eight girl laugh
signal island make right such than them then turn work world sight light fight
blame bush city civil dish dock duck element emblem fish form fuel giant goal half
held kept land lend lens maid map name naughty neighbor odor panel pay penal profit
quantity rich rigid risk shape slang social sorority spend sign tidy town turkey
usual visit wish worn yams
""".split()

TRICKY_WORDS = """
rhythm necessary Wednesday February separate definitely conscientious mischievous
accommodate embarrass occurrence rhinoceros chrysanthemum Mississippi bureaucracy
handkerchief silhouette pharaoh queue onomatopoeia hippopotamus archaeologist
pneumonia psychology bizarre colleague guarantee lieutenant rendezvous privilege
""".split()

TONGUE_TWISTERS = [
    "She sells seashells by the seashore.",
    "Peter Piper picked a peck of pickled peppers.",
    "How much wood would a woodchuck chuck if a woodchuck could chuck wood?",
    "Red lorry, yellow lorry, red lorry, yellow lorry.",
    "Six slippery snails slid slowly seaward.",
    "Fuzzy Wuzzy was a bear. Fuzzy Wuzzy had no hair.",
    "A proper copper coffee pot.",
    "Unique New York, you know you need unique New York.",
    "Fresh fried fish, fish fresh fried, fried fish fresh.",
    "I saw Susie sitting in a shoeshine shop.",
]

SPEED_SENTENCES = [
    "The quick brown fox jumps over the lazy dog.",
    "Practice a little every day and your speed will grow.",
    "Keep your eyes on the screen, not on your fingers.",
    "Good posture helps you type faster and longer.",
    "Accuracy comes first; speed follows close behind.",
    "Every expert was once a beginner who kept going.",
    "Smooth and steady typing beats fast and sloppy typing.",
    "Relax your shoulders and let your fingers do the work.",
    "Pack my box with five dozen liquor jugs.",
    "How vexingly quick daft zebras jump!",
    "Sphinx of black quartz, judge my vow.",
    "The five boxing wizards jump quickly.",
]

CAPITAL_SENTENCES = [
    "Maria visited Paris, Rome, and Madrid last July.",
    "The Pacific Ocean is larger than all of the land on Earth combined.",
    "Dr. Lee teaches biology at Oak Hill Middle School.",
    "NASA launched the Hubble Space Telescope in April 1990.",
    "Our team, the Silver Comets, plays every Saturday in March.",
    "Mount Everest sits on the border of Nepal and China.",
    "Harriet Tubman and Amelia Earhart were brave American women.",
    "The Amazon River flows through Brazil, Peru, and Colombia.",
]

PUNCT_SENTENCES = [
    "First, read the question; then, write your answer.",
    "Bring three things: a pencil, an eraser, and a ruler.",
    "Wait, what time does the movie start?",
    "Some birds migrate; others stay all winter.",
    "Note: the library closes early on Fridays.",
    "Yes, I finished my homework, cleaned my room, and fed the cat.",
    "The recipe needs flour, sugar, eggs, and butter; mix well.",
    "Warning: wet paint!",
]

DIALOGUE_SENTENCES = [
    "\"Are you coming to practice?\" asked Jenna.",
    "\"I'll be there by four,\" Priya replied.",
    "\"Look out!\" shouted the lifeguard.",
    "Mom said, \"Don't forget your jacket.\"",
    "\"Can we keep it?\" whispered Lucy. \"Please?\"",
    "\"That's the best idea you've had all week,\" laughed Sam.",
    "\"It's not fair,\" she said, \"but we'll try again.\"",
]

HYPHEN_SENTENCES = [
    "My great-grandmother is ninety-two years old.",
    "We need a well-known, easy-to-read book (not too long).",
    "The twenty-first century (2001 to 2100) is our century.",
    "Her self-made robot (named Bolt) won first prize.",
    "A three-legged race (with a partner) is harder than it looks.",
    "Use a dash - like this - to add a quick thought.",
]

NUMBER_SENTENCES = [
    "In 1969, Apollo 11 landed on the Moon on July 20.",
    "There are 206 bones in the adult human body.",
    "A year has 365 days, 52 weeks, and 12 months.",
    "Light travels about 186,000 miles per second.",
    "The marathon is 26.2 miles, or about 42.2 kilometers.",
    "Our class collected 1,450 cans for the food drive.",
    "Call the front desk at 555-0134 between 8 and 5.",
    "The score was 3 to 2 after 90 minutes of play.",
]

SYMBOL_SENTENCES = [
    "The book costs $12.99, but it is 25% off today.",
    "Tickets: $8 for kids & $12 for adults.",
    "Use #teamwork and #reading in your post.",
    "Send questions to help@example.com by 5 p.m.",
    "Visit www.example.org/kids for more games!",
    "Save 50% on 2 or more items (limit 4).",
    "The password must have a symbol like ! @ # or $.",
    "Rain chance: 80%; wind: 15 mph; high: 72 degrees.",
]

MATH_SENTENCES = [
    "2 + 2 = 4 and 10 - 3 = 7.",
    "5 * 6 = 30 and 20 / 4 = 5.",
    "If x > 3 and x < 9, then x could be 5.",
    "(4 + 6) * 2 = 20",
    "The area is length * width = 8 * 5 = 40.",
    "3 / 4 = 0.75 and 1 / 2 = 0.5",
    "[1, 2, 3] has 3 items; {a, b} has 2.",
]

PYTHON_SNIPPETS = [
    "print(\"Hello, world!\")",
    "name = input(\"What is your name? \")",
    "for i in range(10): print(i)",
    "if score > 100: level += 1",
    "pets = [\"cat\", \"dog\", \"bunny\"]",
    "def add(a, b): return a + b",
    "while lives > 0: play_round()",
    "colors = {\"sky\": \"blue\", \"grass\": \"green\"}",
    "total = sum([3, 5, 7])",
    "print(len(\"rainbow\"))",
]

HTML_SNIPPETS = [
    "<h1>My Amazing Website</h1>",
    "<p>Welcome to my page!</p>",
    "<img src=\"cat.png\" alt=\"My cat\">",
    "<a href=\"about.html\">About me</a>",
    "<ul><li>Art</li><li>Music</li></ul>",
    "<button id=\"go\">Click me</button>",
    "<div class=\"card\">Hello</div>",
    "<body style=\"color: purple;\">",
]

JS_SNIPPETS = [
    "let score = 0;",
    "score = score + 10;",
    "console.log(\"Game over!\");",
    "const pets = [\"cat\", \"dog\"];",
    "if (lives === 0) { endGame(); }",
    "for (let i = 0; i < 5; i++) { jump(); }",
    "function greet(name) { return \"Hi \" + name; }",
    "button.onclick = () => alert(\"Yay!\");",
]

BRACKET_DRILLS = [
    "( ) [ ] { } < >", "(hi) [hi] {hi} <hi>", "((a)) [[b]] {{c}}",
    "f(x) list[0] map{key} <tag>", "(1 + 2) * [3 - 4]", "{ \"name\": \"Ada\" }",
    "array[i] = value;", "if (a < b) { swap(a, b); }",
]

PASSAGES = {
    "alice": (
        "Alice in Wonderland",
        "Alice was beginning to get very tired of sitting by her sister on the bank, and of "
        "having nothing to do: once or twice she had peeped into the book her sister was "
        "reading, but it had no pictures or conversations in it, \"and what is the use of a "
        "book,\" thought Alice \"without pictures or conversations?\""),
    "littlewomen": (
        "Little Women",
        "\"Christmas won't be Christmas without any presents,\" grumbled Jo, lying on the rug. "
        "\"It's so dreadful to be poor!\" sighed Meg, looking down at her old dress. \"I don't "
        "think it's fair for some girls to have plenty of pretty things, and other girls "
        "nothing at all,\" added little Amy, with an injured sniff."),
    "secretgarden": (
        "The Secret Garden",
        "When Mary Lennox was sent to Misselthwaite Manor to live with her uncle everybody "
        "said she was the most disagreeable-looking child ever seen. It was true, too. She "
        "had a little thin face and a little thin body, thin light hair and a sour expression."),
    "oz": (
        "The Wonderful Wizard of Oz",
        "Dorothy lived in the midst of the great Kansas prairies, with Uncle Henry, who was a "
        "farmer, and Aunt Em, who was the farmer's wife. Their house was small, for the lumber "
        "to build it had to be carried by wagon many miles."),
    "ocean": (
        "Ocean Facts",
        "The ocean covers about 71 percent of Earth's surface, yet most of it has never been "
        "explored. Blue whales, the largest animals that have ever lived, can be longer than "
        "a basketball court. Octopuses have three hearts and blue blood, and they can change "
        "color in a fraction of a second."),
    "space": (
        "Space Facts",
        "A day on Venus is longer than its year. Jupiter is so big that more than 1,300 "
        "Earths could fit inside it. The footprints left by astronauts on the Moon could last "
        "for millions of years, because there is no wind or rain there to wipe them away."),
    "inventors": (
        "Amazing Inventors",
        "Ada Lovelace wrote what many people call the first computer program in the 1840s. "
        "Marie Curie was the first person to win Nobel Prizes in two different sciences. "
        "Katherine Johnson calculated the flight paths that helped NASA send astronauts into "
        "orbit and safely back home."),
    "animals": (
        "Amazing Animals",
        "Hummingbirds are the only birds that can fly backward. A group of flamingos is "
        "called a flamboyance. Sea otters hold hands while they sleep so they do not drift "
        "apart, and elephants can recognize themselves in a mirror."),
}
