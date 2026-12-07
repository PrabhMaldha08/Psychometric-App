
import re
from collections import Counter

STOPWORDS = set("""a an the and or but if then so to of in on at for with from by as is are was were be been being
it its this that these those i me my mine we us our you your he him his she her they them their there here
what which who whom when where why how all any both each few more most other some such no nor not only own same
than too very can will just do does did done have has had having into about over after before under again
also up down out off would could should may might must am because while during until made got went did""".split())

POSITIVE = set("""achieved better calm clear confident completed solved success successful improved helped resolved
learned learnt grateful happy positive proud progress managed fixed motivated support supported encouraged
enjoyed effective opportunity grew growth strong strengthened agreed""".split())
NEGATIVE = set("""angry bad blame blamed difficult failed failure frustrated frustrating hate impossible lazy
stress stressed stressful terrible unfair upset useless worried worry wrong problem problems conflict
panic panicked scared sad annoyed confused""".split())
NEGATIONS = {"not", "no", "never", "didn't", "don't", "wasn't", "couldn't", "won't", "hardly"}

ACTION = set("""asked planned organised organized decided prepared practised practiced spoke talked called
contacted fixed built created started changed scheduled prioritised prioritized divided delegated
researched studied tried tested reviewed checked explained apologised apologized requested proposed
led coordinated negotiated solved improved completed finished made borrowed worked wrote met helped
handled managed arranged reached focused followed updated set made learned asked trained""".split())
LEARNING = ["learned", "learnt", "realised", "realized", "next time", "lesson", "improve", "understood", "reflect", "now i"]
SELF = {"i", "me", "my", "myself", "mine"}
OTHERS_BLAME = ["their fault", "because of them", "they didn't", "he didn't", "she didn't", "blamed", "not my fault"]


def tokenize(text):
    return re.findall(r"[a-zA-Z']+", text.lower())


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def sentiment(tokens):
    score = 0
    for i, tok in enumerate(tokens):
        polarity = 1 if tok in POSITIVE else (-1 if tok in NEGATIVE else 0)
        if polarity and any(t in NEGATIONS for t in tokens[max(0, i - 2):i]):
            polarity = -polarity
        score += polarity
    return score


def keywords(tokens, n=5):
    content = [t for t in tokens if t not in STOPWORDS and len(t) > 3]
    return [w for w, _ in Counter(content).most_common(n)]


def analyse(text):
    text = (text or "").strip()
    if not text:
        return None
    tokens = tokenize(text)
    low = text.lower()
    n_words = len(tokens)
    sents = sentences(text)
    senti = sentiment(tokens)
    self_refs = sum(1 for t in tokens if t in SELF)
    actions = sorted({t for t in tokens if t in ACTION})
    learning = [p for p in LEARNING if p in low]
    blame = [p for p in OTHERS_BLAME if p in low]

    insights = []
    if n_words < 15:
        insights.append("The answer is very short, so there is little to judge from.")
    tone = "positive" if senti > 0 else ("negative" if senti < 0 else "neutral")
    insights.append({"positive": "Describes the challenge in a constructive, positive way.",
                     "negative": "The description focuses mainly on the negative side of the challenge.",
                     "neutral": "Describes the challenge in a matter-of-fact way."}[tone])
    if len(actions) >= 2:
        insights.append(f"Action-oriented: describes concrete steps ({', '.join(actions[:4])}).")
    elif n_words >= 15:
        insights.append("Says little about the specific actions taken.")
    if blame:
        insights.append("Places responsibility mainly on other people.")
    elif self_refs >= 2:
        insights.append("Takes ownership, describing what they did personally.")
    if learning:
        insights.append("Reflects on what they learned from the experience.")

    return {
        "words": n_words,
        "sentences": len(sents),
        "avg_sentence_length": round(n_words / max(len(sents), 1), 1),
        "tone": tone,
        "sentiment_score": senti,
        "action_words": actions,
        "ownership": self_refs >= 2 and not blame,
        "learning_language": bool(learning),
        "keywords": keywords(tokens),
        "insights": insights,
    }
