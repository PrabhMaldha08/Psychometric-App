

NAMES = ["Riya", "Aman", "Priya", "Kabir", "Meera", "Arjun", "Sana", "Rohan", "Isha", "Vikram", "Neha", "Dev"]

CODE_WORDS = ["PLANT", "TRAIN", "BRICK", "CLOUD", "STONE", "MANGO", "TIGER", "LEMON", "CHAIR", "RIVER",
              "BREAD", "PAPER", "MOUSE", "GLASS", "HOUSE", "LIGHT", "SMILE", "WATER", "OCEAN", "TABLE",
              "PENCIL", "GARDEN", "MARKET", "SILVER", "WINTER", "BASKET", "FOREST", "CANDLE"]

SYNONYMS = {
    "school": {
        "Medium": [("Big", "Large"), ("Begin", "Start"), ("Quick", "Fast"), ("Shut", "Close"), ("Brave", "Fearless"),
                   ("Little", "Small"), ("Angry", "Furious"), ("Gift", "Present"), ("Answer", "Reply"), ("Rich", "Wealthy"),
                   ("Silent", "Quiet"), ("Below", "Under"), ("Smart", "Clever"), ("Tired", "Weary"), ("Story", "Tale")],
        "Hard": [("Reluctant", "Unwilling"), ("Ancient", "Very old"), ("Courteous", "Polite"), ("Enormous", "Huge"),
                 ("Fragile", "Easily broken"), ("Vacant", "Empty"), ("Timid", "Shy"), ("Genuine", "Real"),
                 ("Precise", "Exact"), ("Abundant", "Plentiful"), ("Assist", "Help"), ("Conceal", "Hide"),
                 ("Wealthy", "Rich"), ("Gloomy", "Dark and sad"), ("Rapid", "Speedy")],
    },
    "advanced": {
        "Medium": [("Meticulous", "Thorough"), ("Candid", "Frank"), ("Pragmatic", "Practical"), ("Lucid", "Clear"),
                   ("Diligent", "Hard-working"), ("Obsolete", "Outdated"), ("Ample", "Sufficient"), ("Feasible", "Possible"),
                   ("Concise", "Brief"), ("Hostile", "Unfriendly"), ("Imminent", "About to happen"), ("Robust", "Strong"),
                   ("Vital", "Essential"), ("Lenient", "Tolerant"), ("Novel", "New and original")],
        "Hard": [("Ubiquitous", "Found everywhere"), ("Sanguine", "Optimistic"), ("Obfuscate", "Make unclear"),
                 ("Exacerbate", "Worsen"), ("Equivocal", "Ambiguous"), ("Laconic", "Using few words"), ("Cogent", "Convincing"),
                 ("Ephemeral", "Short-lived"), ("Mitigate", "Lessen"), ("Pernicious", "Harmful"), ("Gregarious", "Sociable"),
                 ("Fastidious", "Very particular"), ("Prudent", "Wise and careful"), ("Tenacious", "Persistent"),
                 ("Ostentatious", "Showy"), ("Benevolent", "Kind-hearted"), ("Candour", "Honesty")],
    },
}

ANTONYMS = {
    "school": {
        "Medium": [("Ancient", "Modern"), ("Brave", "Cowardly"), ("Generous", "Selfish"), ("Humble", "Proud"),
                   ("Arrive", "Depart"), ("Victory", "Defeat"), ("Expand", "Shrink"), ("Accept", "Refuse"),
                   ("Polite", "Rude"), ("Shallow", "Deep"), ("Borrow", "Lend"), ("Ancestor", "Descendant"),
                   ("Visible", "Invisible"), ("Natural", "Artificial")],
        "Hard": [("Scarce", "Plentiful"), ("Temporary", "Permanent"), ("Optimist", "Pessimist"), ("Expensive", "Cheap"),
                 ("Ignorant", "Knowledgeable"), ("Fertile", "Barren"), ("Transparent", "Opaque"), ("Advance", "Retreat"),
                 ("Include", "Exclude"), ("Maximum", "Minimum"), ("Praise", "Criticise"), ("Rigid", "Flexible"),
                 ("External", "Internal"), ("Majority", "Minority"), ("Former", "Latter")],
    },
    "advanced": {
        "Medium": [("Frugal", "Extravagant"), ("Prudent", "Reckless"), ("Lucid", "Obscure"), ("Verbose", "Concise"),
                   ("Benevolent", "Malevolent"), ("Optimistic", "Pessimistic"),
                   ("Diligent", "Lazy"), ("Rigid", "Flexible"), ("Candid", "Evasive"), ("Novice", "Expert"),
                   ("Abundant", "Scarce"), ("Hostile", "Friendly"), ("Mandatory", "Optional"), ("Accelerate", "Decelerate")],
        "Hard": [("Ephemeral", "Eternal"), ("Mitigate", "Aggravate"), ("Laconic", "Talkative"), ("Gregarious", "Reclusive"),
                 ("Lethargic", "Energetic"), ("Pragmatic", "Idealistic"), ("Tenacious", "Irresolute"),
                 ("Altruistic", "Self-centred"), ("Augment", "Diminish"), ("Ambiguous", "Explicit"), ("Censure", "Commend"),
                 ("Obstinate", "Compliant"), ("Frivolous", "Serious"), ("Opulent", "Impoverished"), ("Zenith", "Nadir")],
    },
}

SPELLING = {
    "school": {
        "Medium": ["necessary", "beautiful", "February", "library", "different", "tomorrow", "believe", "friend",
                   "separate", "village", "address", "balloon", "pencil", "science", "language"],
        "Hard": ["receive", "government", "environment", "neighbour", "knowledge", "committee", "beginning",
                 "disappear", "restaurant", "embarrass", "achievement", "temperature", "vegetable", "calendar"],
    },
    "advanced": {
        "Medium": ["accommodate", "entrepreneur", "occurrence", "maintenance", "guarantee", "privilege", "recommend",
                   "colleague", "independent", "questionnaire", "acknowledge", "conscientious", "millennium"],
        "Hard": ["bureaucracy", "connoisseur", "liaison", "perseverance", "acquiesce", "surveillance", "idiosyncrasy",
                 "reconnaissance", "harassment", "miscellaneous", "conscience", "occasionally", "parliament", "definitely"],
    },
}

CATEGORIES = {  # odd-one-out: three words from one category + one from another
    "fruits": ["Apple", "Mango", "Banana", "Grapes", "Papaya", "Guava", "Orange"],
    "vegetables": ["Carrot", "Spinach", "Potato", "Cabbage", "Brinjal", "Radish", "Onion"],
    "planets": ["Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Neptune"],
    "instruments": ["Guitar", "Violin", "Flute", "Tabla", "Sitar", "Piano"],
    "metals": ["Iron", "Copper", "Silver", "Gold", "Zinc", "Aluminium"],
    "body organs": ["Heart", "Lungs", "Liver", "Kidney", "Brain"],
    "birds": ["Sparrow", "Eagle", "Parrot", "Peacock", "Crow", "Pigeon"],
    "furniture": ["Table", "Chair", "Sofa", "Cupboard", "Bed", "Stool"],
    "professions": ["Doctor", "Teacher", "Engineer", "Lawyer", "Farmer", "Pilot"],
    "shapes": ["Square", "Triangle", "Circle", "Rectangle", "Pentagon", "Hexagon"],
}

ANALOGIES = [  # each list: pairs sharing one relationship
    {"name": "worker-tool", "pairs": [("Carpenter", "Saw"), ("Painter", "Brush"), ("Surgeon", "Scalpel"),
                                      ("Writer", "Pen"), ("Farmer", "Plough"), ("Tailor", "Needle"), ("Barber", "Scissors")]},
    {"name": "animal-home", "pairs": [("Bird", "Nest"), ("Bee", "Hive"), ("Lion", "Den"), ("Horse", "Stable"),
                                      ("Spider", "Web"), ("Dog", "Kennel"), ("Rabbit", "Burrow")]},
    {"name": "young", "pairs": [("Cow", "Calf"), ("Dog", "Puppy"), ("Cat", "Kitten"), ("Hen", "Chick"),
                                ("Frog", "Tadpole"), ("Sheep", "Lamb"), ("Lion", "Cub")]},
    {"name": "measure", "pairs": [("Thermometer", "Temperature"), ("Barometer", "Pressure"), ("Odometer", "Distance"),
                                  ("Clock", "Time"), ("Scale", "Weight"), ("Ammeter", "Current")]},
    {"name": "group", "pairs": [("Fish", "School"), ("Wolf", "Pack"), ("Cattle", "Herd"), ("Bee", "Swarm"),
                                ("Sheep", "Flock"), ("Ship", "Fleet")]},
    {"name": "country-capital", "pairs": [("India", "New Delhi"), ("Japan", "Tokyo"), ("France", "Paris"),
                                          ("Egypt", "Cairo"), ("Kenya", "Nairobi"), ("Canada", "Ottawa"), ("Brazil", "Brasília")]},
    {"name": "study", "pairs": [("Stars", "Astronomy"), ("Plants", "Botany"), ("Rocks", "Geology"), ("Insects", "Entomology"),
                                ("Birds", "Ornithology"), ("Weather", "Meteorology")]},
]
