"""Automatic question generation for reasoning questions.

Each template creates a fresh question from random numbers or words and calculates the
correct answer itself, so the same template gives a different question almost every time.
Every generator returns a question in the same format as the question bank.
"""
import hashlib
import math
import string

from engine import wordlists as W

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
LETTERS = string.ascii_uppercase


class Skip(Exception):
    """Raised when random values give an unusable question; the caller retries."""



def _fmt(x):
    if isinstance(x, float):
        x = round(x, 2)
        if x == int(x):
            x = int(x)
    return f"{x:,}" if isinstance(x, int) and abs(x) >= 10000 else str(x)


def _make(rng, gid, category, difficulty, question, answer, distractors, unit=""):
    """Build an MCQ with 4 unique options in random order."""
    ans = _fmt(answer) + unit
    opts, seen = [ans], {ans}
    for d in distractors:
        t = _fmt(d) + unit
        if t not in seen and not t.startswith("-"):
            opts.append(t)
            seen.add(t)
        if len(opts) == 4:
            break
    if len(opts) < 4:
        raise Skip
    rng.shuffle(opts)
    letters = "ABCD"
    qid = "G-" + gid + "-" + hashlib.md5(question.encode()).hexdigest()[:8]
    return {"id": qid, "type": "reasoning", "category": category, "difficulty": difficulty,
            "question": question, "options": dict(zip(letters, opts)),
            "answer": letters[opts.index(ans)], "generated": True}


def _near(rng, x, spread=None, n=6):
    """Plausible wrong numbers close to x (always positive, never equal to x)."""
    spread = max(2, int(spread or max(1, abs(x) // 5)))
    out = set()
    for _ in range(200):
        d = x + rng.choice([-1, 1]) * rng.randint(1, spread)
        if d != x and d > 0:
            out.add(d)
        if len(out) >= n:
            break
    k = 1
    while len(out) < n:
        out.add(x + spread + k)
        k += 1
    return list(out)


def _scale(group):
    return {"school": 1, "college": 2, "hiring": 3}[group]



def num_percent_of(rng, group, diff):
    p = rng.choice([10, 12.5, 15, 20, 25, 30, 40, 60, 75] if diff == "Medium" else [12.5, 17.5, 22.5, 35, 45, 65, 85])
    n = rng.choice(range(40, 400 * _scale(group), 40))
    ans = p * n / 100
    if ans != int(ans):
        raise Skip
    ans = int(ans)
    return _make(rng, "pct", "Numerical", diff, f"What is {_fmt(p)}% of {n}?", ans,
                 [ans + n // 10, ans - n // 20, int(n * p / 10) if p * n % 10 == 0 else ans + 5, ans + 10, ans - 10])


def num_percent_change(rng, group, diff):
    a = rng.choice(range(20, 200, 10)) * _scale(group)
    pct = rng.choice([10, 20, 25, 30, 40, 50, 60, 75])
    b = a * (100 + pct) // 100
    if a * (100 + pct) % 100:
        raise Skip
    thing = rng.choice(["The price of a book", "A shop's daily sales", "A town's population", "Monthly revenue"])
    q = f"{thing} rose from {_fmt(a)} to {_fmt(b)}. What is the percentage increase?"
    wrong = round(100 * (b - a) / b, 1)
    return _make(rng, "pctchg", "Numerical", diff, q, pct, [wrong, pct + 5, pct - 5, pct + 10], "%")


def num_successive(rng, group, diff):
    x = rng.choice([10, 20, 25, 30, 40, 50])
    y = rng.choice([10, 20, 25, 30, 40, 50])
    net = round(((1 + x / 100) * (1 - y / 100) - 1) * 100, 1)
    word = "increase" if net > 0 else "decrease"
    if net == 0:
        raise Skip
    q = f"A price rises by {x}% and then falls by {y}%. What is the overall change?"
    ans = f"{_fmt(abs(net))}% {word}"
    other = "decrease" if word == "increase" else "increase"
    d = [f"{_fmt(abs(x - y))}% {word if x != y else other}", f"{_fmt(abs(net))}% {other}",
         f"{_fmt(abs(net) + 2)}% {word}", "No change", f"{_fmt(abs(x - y) + 1)}% {word}"]
    return _make(rng, "succ", "Numerical", "Hard", q, ans, d)


def num_profit(rng, group, diff):
    cp = rng.choice(range(200, 1000 * _scale(group), 50))
    pct = rng.choice([5, 10, 12, 15, 20, 25, 30, 40])
    sp = cp * (100 + pct) / 100
    if sp != int(sp):
        raise Skip
    q = f"An item bought for ₹{_fmt(cp)} is sold for ₹{_fmt(int(sp))}. What is the profit percentage?"
    return _make(rng, "profit", "Numerical", diff, q, pct, [pct + 2, pct - 2, round(100 * (sp - cp) / sp, 1), pct + 5], "%")


def num_markup_discount(rng, group, diff):
    m = rng.choice([20, 25, 30, 40, 50, 60])
    d = rng.choice([10, 15, 20, 25])
    res = round(((1 + m / 100) * (1 - d / 100) - 1) * 100, 1)
    if res == 0:
        raise Skip
    kind = "profit" if res > 0 else "loss"
    q = f"Goods are marked {m}% above cost price and sold at a {d}% discount. What is the result?"
    other = "loss" if kind == "profit" else "profit"
    ans = f"{_fmt(abs(res))}% {kind}"
    dist = [f"{m - d}% {kind if m > d else other}", f"{_fmt(abs(res))}% {other}", f"{_fmt(abs(res) + 5)}% {kind}",
            f"{_fmt(abs(res) + 2.5)}% {kind}"]
    return _make(rng, "markup", "Numerical", "Hard", q, ans, dist)


def num_ratio_share(rng, group, diff):
    parts = [rng.randint(1, 5) for _ in range(2 if diff == "Medium" else 3)]
    if len(set(parts)) < len(parts) or math.gcd(*parts) != 1:
        raise Skip
    unit = rng.choice([5, 10, 20, 50, 100]) * _scale(group)
    total = sum(parts) * unit
    names = ["Asha", "Ben", "Chitra"][:len(parts)]
    k = rng.randrange(len(parts))
    q = f"₹{_fmt(total)} is shared among {', '.join(names)} in the ratio {':'.join(map(str, parts))}. How much does {names[k]} get?"
    ans = parts[k] * unit
    return _make(rng, "ratio", "Numerical", diff, q, ans, [p * unit for p in parts if p != parts[k]] + [ans + unit, ans - unit, total // len(parts)], "")


def num_average_removed(rng, group, diff):
    n = rng.randint(5, 10)
    a = rng.randint(12, 40)
    b = a - rng.randint(1, 4)
    removed = n * a - (n - 1) * b
    q = f"The average of {n} numbers is {a}. When one number is removed, the average of the rest is {b}. Which number was removed?"
    return _make(rng, "avg", "Numerical", "Hard", q, removed, _near(rng, removed, 6) + [a + b])


def num_train_pole(rng, group, diff):
    v = rng.choice([36, 54, 72, 90, 108])
    t = rng.choice([6, 8, 9, 10, 12, 15, 18, 20])
    L = v * 5 // 18 * t
    if diff == "Medium":
        q = f"A train {L} m long runs at {v} km/h. How many seconds does it take to pass a pole?"
        return _make(rng, "train", "Numerical", diff, q, t, [t + 2, t - 2, round(L / v, 1), t * 2], " s")
    P = rng.choice([100, 150, 200, 250, 300])
    tt = (L + P) / (v * 5 / 18)
    if tt != int(tt):
        raise Skip
    q = f"A train {L} m long runs at {v} km/h. How long does it take to cross a platform {P} m long?"
    return _make(rng, "train2", "Numerical", diff, q, int(tt), [t, int(tt) + 4, int(tt) - 3, round(P / (v * 5 / 18))], " s")


WORK_PAIRS = [(10, 15, 6), (12, 24, 8), (20, 30, 12), (6, 12, 4), (15, 30, 10), (18, 36, 12), (20, 5, 4),
              (24, 8, 6), (40, 10, 8), (60, 30, 20), (28, 21, 12), (45, 30, 18), (36, 12, 9), (21, 42, 14)]


def num_work(rng, group, diff):
    a, b, t = rng.choice(WORK_PAIRS)
    q = f"A can finish a job in {a} days and B in {b} days. How many days will they take working together?"
    return _make(rng, "work", "Numerical", "Hard", q, t, [(a + b) // 2, t + 2, t - 1, abs(a - b), t + 4])


def num_simple_interest(rng, group, diff):
    p = rng.choice(range(1000, 10001 * _scale(group), 500))
    r = rng.choice([4, 5, 6, 8, 10, 12])
    t = rng.randint(2, 5)
    si = p * r * t // 100
    if p * r * t % 100:
        raise Skip
    q = f"What is the simple interest on ₹{_fmt(p)} at {r}% a year for {t} years?"
    return _make(rng, "si", "Numerical", "Medium", q, si, [si + p * r // 100, si - p * r // 100, p * r // 100, si + 100], "")


def num_compound_interest(rng, group, diff):
    p = rng.choice(range(1000, 20001 * _scale(group), 1000))
    r = rng.choice([5, 10, 20])
    ci = p * (1 + r / 100) ** 2 - p
    if abs(ci - round(ci)) > 1e-9:
        raise Skip
    ci = int(round(ci))
    si = 2 * p * r // 100
    q = f"What is the compound interest on ₹{_fmt(p)} at {r}% a year for 2 years (compounded yearly)?"
    return _make(rng, "ci", "Numerical", "Hard", q, ci, [si, ci + p // 100, ci - p // 200, si + p * r // 200], "")


def num_ages(rng, group, diff):
    for _ in range(50):
        k, m, t = rng.randint(3, 6), rng.randint(2, 4), rng.randint(3, 12)
        if k <= m or (t * (m - 1)) % (k - m):
            continue
        son = t * (m - 1) // (k - m)
        if 4 <= son <= 20:
            q = (f"A father is {k} times as old as his son. In {t} years he will be {m} times as old as his son. "
                 f"How old is the son now?")
            return _make(rng, "age", "Numerical", "Hard", q, son, _near(rng, son, 4) + [son * k])
    raise Skip


SPEED_PAIRS = [(60, 40, 48), (30, 60, 40), (20, 30, 24), (45, 30, 36), (60, 90, 72), (50, 75, 60), (12, 24, 16), (36, 45, 40)]


def num_avg_speed(rng, group, diff):
    a, b, s = rng.choice(SPEED_PAIRS)
    d = rng.choice([60, 90, 120, 180, 240])
    q = f"A car travels {d} km at {a} km/h and returns the same way at {b} km/h. What is its average speed for the whole trip?"
    return _make(rng, "avgspd", "Numerical", "Hard", q, s, [(a + b) // 2 if (a + b) % 2 == 0 else (a + b) / 2, s + 2, s - 3, s + 5], " km/h")


def num_fraction_of(rng, group, diff):
    a, b = rng.choice([(3, 5), (2, 3), (3, 4), (4, 5), (5, 8), (2, 7)])
    c, d = rng.choice([(2, 3), (1, 2), (3, 4), (2, 5), (5, 6)])
    n = b * d * rng.randint(2, 6 * _scale(group))
    given, ans = a * n // b, c * n // d
    q = f"{a}/{b} of a number is {given}. What is {c}/{d} of the same number?"
    return _make(rng, "frac", "Numerical", diff, q, ans, [n, given, ans + d, ans - c, n // 2])


NUMERICAL = {
    "Medium": [num_percent_of, num_percent_change, num_profit, num_ratio_share, num_train_pole, num_simple_interest, num_fraction_of],
    "Hard": [num_successive, num_markup_discount, num_average_removed, num_train_pole, num_work, num_compound_interest,
             num_ages, num_avg_speed, num_ratio_share, num_percent_of],
}


# ------------------------------------------------------------------ logical
def log_number_series(rng, group, diff):
    kind = rng.choice(["arith", "geom", "square", "growdiff", "x2plus"] if diff == "Hard" else ["arith", "geom", "square", "growdiff"])
    if kind == "arith":
        a, d = rng.randint(2, 30), rng.randint(3, 15)
        seq = [a + i * d for i in range(6)]
    elif kind == "geom":
        a, r = rng.randint(1, 5), rng.choice([2, 3])
        seq = [a * r ** i for i in range(6)]
    elif kind == "square":
        s, off = rng.randint(1, 6), rng.choice([0, 1, -1, 2])
        seq = [(s + i) ** 2 + off for i in range(6)]
    elif kind == "growdiff":
        a, d, inc = rng.randint(1, 10), rng.randint(1, 4), rng.randint(1, 3)
        seq = [a]
        for i in range(5):
            seq.append(seq[-1] + d + i * inc)
    else:
        a, k = rng.randint(1, 6), rng.choice([1, 2, 3, -1])
        seq = [a]
        for _ in range(5):
            seq.append(seq[-1] * 2 + k)
    show, ans = seq[:5], seq[5]
    q = f"What comes next? {', '.join(map(str, show))}, ___"
    return _make(rng, "nseries", "Logical", diff, q, ans, _near(rng, ans, max(3, abs(ans - show[-1]) // 2)))


def log_letter_series(rng, group, diff):
    step = rng.randint(2, 5) if diff == "Medium" else None
    start = rng.randint(0, 6)
    if diff == "Medium":
        idx = [start + i * step for i in range(5)]
    else:
        d0 = rng.randint(1, 2)
        idx = [start]
        for i in range(4):
            idx.append(idx[-1] + d0 + i)
    if idx[-1] > 25:
        raise Skip
    seq = [LETTERS[i] for i in idx]
    ans = seq[-1]
    q = f"What comes next? {', '.join(seq[:-1])}, ___"
    return _make(rng, "lseries", "Logical", diff, q, ans,
                 [LETTERS[i] for i in {idx[-1] - 1, idx[-1] + 1, idx[-1] - 2, idx[-1] + 2} if 0 <= i <= 25])


def _shift(word, k):
    return "".join(LETTERS[(LETTERS.index(c) + k) % 26] for c in word)


def _shift_inc(word, start):
    return "".join(LETTERS[(LETTERS.index(c) + start + i) % 26] for i, c in enumerate(word))


def log_coding(rng, group, diff):
    w1, w2 = rng.sample(W.CODE_WORDS, 2)
    if diff == "Medium":
        k = rng.choice([1, 2, 3, -1])
        c1, ans = _shift(w1, k), _shift(w2, k)
        dist = [_shift(w2, k + 1), _shift(w2, -k), _shift(w2, k)[::-1], _shift(w2, k)[:-1] + _shift(w2, k + 1)[-1]]
    else:
        s = rng.choice([1, 2])
        c1, ans = _shift_inc(w1, s), _shift_inc(w2, s)
        dist = [_shift(w2, s), _shift_inc(w2, s + 1), _shift_inc(w2, s)[::-1], _shift(w2, s + 1)]
    q = f"If {w1} is coded as {c1}, how is {w2} coded?"
    return _make(rng, "code", "Logical", diff, q, ans, dist)


def log_clock(rng, group, diff):
    h, m = rng.randint(1, 11), rng.choice(range(5, 60, 5))
    ang = abs(30 * h - 5.5 * m)
    ang = min(ang, 360 - ang)
    q = f"What is the angle between the hour and minute hands of a clock at {h}:{m:02d}?"
    dist = [abs(30 * h - 6 * m) % 360, ang + 15, abs(ang - 15), ang + 30, ang + 7.5]
    return _make(rng, "clock", "Logical", "Hard", q, ang, dist, "°")


def log_days(rng, group, diff):
    start = rng.randrange(7)
    n = rng.randint(10, 60) if diff == "Medium" else rng.randint(61, 400)
    ans = DAYS[(start + n) % 7]
    q = f"Today is {DAYS[start]}. What day of the week will it be {n} days from today?"
    return _make(rng, "days", "Logical", diff, q, ans, [DAYS[(start + n + k) % 7] for k in (1, -1, 2, 3)])


def log_rank(rng, group, diff):
    top, bottom = rng.randint(5, 30), rng.randint(5, 30)
    name = rng.choice(W.NAMES)
    total = top + bottom - 1
    q = f"In a row of students, {name} is {top}th from the front and {bottom}th from the back. How many students are in the row?"
    return _make(rng, "rank", "Logical", "Medium", q, total, [total + 1, total - 1, total + 2, top + bottom + 1])


TRIPLES = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20), (7, 24, 25)]


def log_direction(rng, group, diff):
    a, b, c = rng.choice(TRIPLES)
    name = rng.choice(W.NAMES)
    turn = rng.choice(["right", "left"])
    q = (f"{name} walks {a} km north, turns {turn} and walks {b} km. "
         f"How far is {name} from the starting point in a straight line?")
    return _make(rng, "dir", "Logical", "Medium", q, c, [a + b, b - a if b > a else a - b, c + 1, c + 2], " km")


def log_cube(rng, group, diff):
    n = rng.randint(3, 6)
    kind = rng.choice(["two", "none", "one", "three"])
    vals = {"three": 8, "two": 12 * (n - 2), "one": 6 * (n - 2) ** 2, "none": (n - 2) ** 3}
    label = {"three": "exactly three faces", "two": "exactly two faces", "one": "exactly one face", "none": "no face"}[kind]
    q = f"A cube painted on all faces is cut into {n ** 3} equal small cubes. How many small cubes have {label} painted?"
    return _make(rng, "cube", "Logical", "Hard", q, vals[kind], [v for k, v in vals.items() if k != kind] + [n ** 2, n * 4])


def log_odd_number(rng, group, diff):
    kind = rng.choice(["square", "cube", "prime", "even_mult"])
    if kind == "square":
        pool = [i * i for i in range(4, 20)]
        odd = rng.choice([x for x in range(20, 300) if int(math.isqrt(x)) ** 2 != x])
    elif kind == "cube":
        pool = [i ** 3 for i in range(2, 10)]
        odd = rng.choice([x for x in range(10, 700) if round(x ** (1 / 3)) ** 3 != x])
    elif kind == "prime":
        pool = [p for p in range(11, 100) if all(p % d for d in range(2, int(p ** 0.5) + 1))]
        odd = rng.choice([x for x in range(21, 100, 2) if any(x % d == 0 for d in range(3, int(x ** 0.5) + 1))])
    else:
        k = rng.choice([7, 9, 11, 13])
        pool = [k * i for i in range(3, 15)]
        odd = rng.choice([x for x in range(20, 180) if x % k])
    picks = rng.sample(pool, 3)
    q = f"Which number is the odd one out? {', '.join(map(str, sorted(picks + [odd])))}"
    return _make(rng, "oddnum", "Logical", diff, q, odd, picks)


LOGICAL = {
    "Medium": [log_number_series, log_letter_series, log_coding, log_days, log_rank, log_direction, log_odd_number],
    "Hard": [log_number_series, log_letter_series, log_coding, log_clock, log_days, log_cube, log_odd_number],
}


def _level_list(group, data):
    return data["school"] if group == "school" else data["advanced"]


def verb_synonym(rng, group, diff):
    pairs = _level_list(group, W.SYNONYMS)[diff]
    word, ans = rng.choice(pairs)
    others = [p[1] for p in pairs if p[0] != word]
    q = f"Choose the word closest in meaning to \"{word.lower()}\"."
    return _make(rng, "syn", "Verbal", diff, q, ans, rng.sample(others, min(6, len(others))))


def verb_antonym(rng, group, diff):
    pairs = _level_list(group, W.ANTONYMS)[diff]
    word, ans = rng.choice(pairs)
    others = [p[1] for p in pairs if p[0] != word]
    q = f"Choose the word most opposite in meaning to \"{word.lower()}\"."
    return _make(rng, "ant", "Verbal", diff, q, ans, rng.sample(others, min(6, len(others))))


def _misspell(rng, word):
    out = set()
    w = word.lower()
    for _ in range(40):
        kind = rng.randrange(4)
        i = rng.randrange(1, len(w) - 1)
        if kind == 0 and w[i] == w[i + 1]:
            cand = w[:i] + w[i + 1:]
        elif kind == 1:
            cand = w[:i] + w[i] + w[i:]
        elif kind == 2 and "ie" in w:
            cand = w.replace("ie", "ei", 1)
        elif kind == 2 and "ei" in w:
            cand = w.replace("ei", "ie", 1)
        elif kind == 3:
            cand = w[:i] + w[i + 1] + w[i] + w[i + 2:]
        else:
            continue
        if cand != w:
            out.add(cand.capitalize())
    return list(out)


def verb_spelling(rng, group, diff):
    word = rng.choice(_level_list(group, W.SPELLING)[diff])
    q = "Which spelling is correct?"
    return _make(rng, "spell", "Verbal", diff, q, word.capitalize(), _misspell(rng, word))


def verb_odd_word(rng, group, diff):
    cats = list(W.CATEGORIES.items())
    (c1, words1), (c2, words2) = rng.sample(cats, 2)
    picks = rng.sample(words1, 3)
    odd = rng.choice(words2)
    q = f"Which word is the odd one out? {', '.join(sorted(picks + [odd]))}"
    return _make(rng, "oddword", "Verbal", "Medium", q, odd, picks)


def verb_analogy(rng, group, diff):
    rel = rng.choice(W.ANALOGIES)
    (a, b), (c, d) = rng.sample(rel["pairs"], 2)
    others = [p[1] for p in rel["pairs"] if p[1] not in (b, d)]
    q = f"{a} is to {b} as {c} is to ___"
    return _make(rng, "analogy", "Verbal", diff, q, d, rng.sample(others, min(5, len(others))))


VERBAL = {
    "Medium": [verb_synonym, verb_antonym, verb_spelling, verb_odd_word, verb_analogy],
    "Hard": [verb_synonym, verb_antonym, verb_spelling, verb_analogy],
}

GENERATORS = {"Logical": LOGICAL, "Numerical": NUMERICAL, "Verbal": VERBAL}


def generate(rng, group, category, difficulty, avoid_text=()):
    """Return one generated question; retries until a valid, unused one is produced."""
    for _ in range(200):
        fn = rng.choice(GENERATORS[category][difficulty])
        try:
            q = fn(rng, group, difficulty)
        except (Skip, ValueError, IndexError):
            continue
        q["difficulty"] = difficulty
        q["category"] = category
        q["group"] = group
        if q["question"] not in avoid_text:
            return q
    raise RuntimeError(f"Could not generate a {difficulty} {category} question")
