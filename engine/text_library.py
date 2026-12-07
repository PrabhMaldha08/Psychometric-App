

def band_group(band):
    return {"High": "high", "Above average": "high", "Average": "mid"}.get(band, "low")


REASONING = {
    "Overall": {
        "high": "{name} shows strong reasoning ability and handled the harder questions well.",
        "mid": "{name} shows sound reasoning ability, solving most medium questions and some hard ones.",
        "low": "{name}'s reasoning score suggests the harder questions were a challenge at this stage.",
    },
    "Logical": {
        "high": "Spots patterns and rules quickly and draws correct conclusions from given facts.",
        "mid": "Follows patterns and logical statements reliably when the steps are clear.",
        "low": "Finds multi-step patterns and logical statements harder to work through.",
    },
    "Numerical": {
        "high": "Works confidently with numbers, percentages and multi-step calculations.",
        "mid": "Handles everyday calculations well; longer word problems take more effort.",
        "low": "Would benefit from practice with percentages, ratios and word problems.",
    },
    "Verbal": {
        "high": "Understands vocabulary, grammar and written meaning precisely.",
        "mid": "Has a good working vocabulary and understands most written instructions.",
        "low": "Would benefit from building vocabulary and reading more carefully for meaning.",
    },
}

REASONING_TIPS = {
    "school": {
        "Logical": "Try number-pattern puzzles, Sudoku and logic games for 15 minutes a few times a week.",
        "Numerical": "Practise mental maths and word problems on fractions, percentages and time.",
        "Verbal": "Read a short article daily and note down 3 new words with their meanings.",
    },
    "college": {
        "Logical": "Practise syllogisms, seating arrangements and coding-decoding from aptitude test books.",
        "Numerical": "Revise time-and-work, profit-and-loss and probability with timed practice sets.",
        "Verbal": "Read editorials and practise error-spotting and vocabulary sets.",
    },
    "hiring": {
        "Logical": "Structured problem-solving practice (case questions, data sufficiency) would help.",
        "Numerical": "Practice with business numbers such as growth rates, margins and ratios would help.",
        "Verbal": "Focus on precise business writing and reading reports for key inferences.",
    },
}

SITUATION = {
    "high": "Chooses mature, constructive responses to everyday situations: talks problems through, takes responsibility and treats others fairly.",
    "mid": "Usually chooses sensible responses, though in some situations picks a less effective option.",
    "low": "Often picks responses that avoid the problem or could create conflict; guided discussion of real situations would help.",
}

TRAITS = {
    "Openness": {
        "High": {"school": "Curious and imaginative; enjoys new activities and ideas.",
                 "college": "Enjoys exploring new ideas and different points of view.",
                 "hiring": "Open to new tools, ideas and ways of working."},
        "Average": {"school": "Enjoys some new things but also likes the familiar.",
                    "college": "Balances interest in new ideas with liking proven approaches.",
                    "hiring": "Adapts to change when needed while valuing proven methods."},
        "Low": {"school": "Prefers familiar routines and activities.",
                "college": "Prefers familiar, structured approaches to new or abstract ideas.",
                "hiring": "Prefers clear, established processes over frequent change."},
    },
    "Conscientiousness": {
        "High": {"school": "Organised and responsible; finishes what they start.",
                 "college": "Plans ahead and meets deadlines reliably.",
                 "hiring": "Plans work carefully, checks details and follows through on commitments."},
        "Average": {"school": "Usually organised, though sometimes needs reminders.",
                    "college": "Generally organised, with occasional last-minute work.",
                    "hiring": "Generally reliable; may benefit from clear priorities on busy days."},
        "Low": {"school": "May need routines and reminders to stay organised.",
                "college": "Tends to leave things late; planning tools would help.",
                "hiring": "May work more flexibly than systematically; clear deadlines help."},
    },
    "Extraversion": {
        "High": {"school": "Outgoing and confident with other children.",
                 "college": "Energised by people and comfortable taking the lead.",
                 "hiring": "Outgoing and confident presenting and building relationships."},
        "Average": {"school": "Comfortable both in groups and on their own.",
                    "college": "Comfortable in groups and when working alone.",
                    "hiring": "Works well both with others and independently."},
        "Low": {"school": "Prefers smaller groups or quiet activities.",
                "college": "Prefers working independently or in small groups.",
                "hiring": "Prefers focused, independent work to constant interaction."},
    },
    "Agreeableness": {
        "High": {"school": "Kind and helpful; shares and forgives easily.",
                 "college": "Considerate and willing to compromise.",
                 "hiring": "Cooperative, supportive and gives others credit."},
        "Average": {"school": "Usually friendly, and also stands up for themselves.",
                    "college": "Cooperative while still standing firm when needed.",
                    "hiring": "Balances cooperation with standing firm on important points."},
        "Low": {"school": "May find sharing or giving in harder.",
                "college": "Direct and competitive; may find compromise harder.",
                "hiring": "Direct and challenging; may need to watch how feedback lands."},
    },
    "Emotional stability": {
        "High": {"school": "Stays calm when things go wrong.",
                 "college": "Handles exam pressure and setbacks calmly.",
                 "hiring": "Stays calm under pressure and recovers quickly from setbacks."},
        "Average": {"school": "Mostly calm, sometimes worried before tests.",
                    "college": "Mostly steady, with some stress at busy times.",
                    "hiring": "Generally steady, though pressure can build at peak times."},
        "Low": {"school": "Can get upset or worried easily; reassurance helps.",
                "college": "Feels stress and worry strongly; coping strategies would help.",
                "hiring": "Feels pressure strongly; a supportive environment helps performance."},
    },
}

AUDIENCE_LINE = {
    "school": "This report is for parents and teachers to support {name}'s learning.",
    "college": "This report shows {name}'s readiness for placements and further study.",
    "hiring": "This report supports the hiring decision and should be used with an interview.",
}

CAREER_HINTS = {  # college: suggested directions from strongest areas
    "Logical": "analytics, programming, consulting",
    "Numerical": "finance, data analysis, operations",
    "Verbal": "content, law, communications, HR",
    "Openness": "research, design, innovation roles",
    "Conscientiousness": "project management, audit, operations",
    "Extraversion": "sales, marketing, client-facing roles",
    "Agreeableness": "HR, counselling, customer success, teaching",
    "Emotional stability": "high-pressure roles such as operations, healthcare, support",
}

SITUATION_SUMMARY = {
    "high": "usually chooses mature, constructive responses",
    "mid": "usually chooses sensible responses, with a few less effective choices",
    "low": "often chooses responses that avoid the problem or could cause conflict",
}

LABELS = {"Logical": "Logical reasoning", "Numerical": "Numerical reasoning", "Verbal": "Verbal reasoning",
          "Situation": "Situation judgement"}

ROLE_FIT = {
    "strong": "Strong fit for {role}: meets {met} of {total} role requirements.",
    "partial": "Partial fit for {role}: meets {met} of {total} role requirements. Probe the gaps in the interview.",
    "weak": "Weak fit for {role}: meets {met} of {total} role requirements.",
}

PROVISIONAL = ("Bands are provisional: they use fixed score cut-offs because fewer than {n} results exist for this group. "
               "Percentiles will appear automatically once enough real results are collected.")

RECOMMENDATION = {
    "recommend": ("Recommended for interview", "Scores and role fit meet the bar for this role."),
    "consider": ("Consider: probe the gaps", "Meets part of the bar. Use the interview questions below to check the gaps."),
    "not": ("Not recommended for this role now", "Scores and role fit are below the bar for this role. Another role may fit better."),
    "review": ("Review required", "The way the test was taken looks unusual. Retest or review before deciding."),
}

COMPETENCY_RESULT = {3: "Handled well", 2: "Reasonable", 1: "Partly effective", 0: "Ineffective"}

NEXT_STEPS = {
    "school": [
        "Share this report with the student and talk about one strength and one area to practise.",
        "Use the practice suggestions for 4-6 weeks, then retake the test to see progress.",
        "Treat stream suggestions as a starting point; discuss them with a school counsellor.",
    ],
    "college": [
        "Focus placement preparation on the areas to develop listed above.",
        "Explore the best-matching roles through internships or projects.",
        "Retake the test after preparation to track improvement.",
    ],
    "hiring": [
        "Use the interview questions to check any requirement that was not fully met.",
        "Combine this result with the interview and references; don't decide on test scores alone.",
        "If response-quality checks were raised, retest under supervision.",
    ],
}
