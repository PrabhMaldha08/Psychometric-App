
ROLES = {
    "Sales Executive": {
        "about": "Finding and winning customers, meeting targets.",
        "traits": {"Extraversion": "High", "Emotional stability": "Average", "Agreeableness": "Average"},
        "reasoning": {"Verbal": "Average", "Numerical": "Below average"},
        "situation": "Average",
    },
    "Marketing Executive": {
        "about": "Campaigns, branding, content and market research.",
        "traits": {"Openness": "High", "Extraversion": "Average"},
        "reasoning": {"Verbal": "Above average", "Numerical": "Average"},
    },
    "Software Developer": {
        "about": "Designing, writing and testing software.",
        "traits": {"Openness": "High", "Conscientiousness": "Average"},
        "reasoning": {"Logical": "Above average", "Numerical": "Average"},
    },
    "Data Analyst": {
        "about": "Cleaning, analysing and presenting data for decisions.",
        "traits": {"Conscientiousness": "High", "Openness": "Average"},
        "reasoning": {"Numerical": "Above average", "Logical": "Above average", "Verbal": "Average"},
    },
    "Business Analyst": {
        "about": "Understanding business needs and turning them into solutions.",
        "traits": {"Openness": "Average", "Extraversion": "Average", "Conscientiousness": "Average"},
        "reasoning": {"Logical": "Above average", "Verbal": "Above average", "Numerical": "Average"},
        "situation": "Average",
    },
    "Product Manager": {
        "about": "Deciding what to build and leading teams to deliver it.",
        "traits": {"Openness": "High", "Extraversion": "Average", "Emotional stability": "Average"},
        "reasoning": {"Logical": "Above average", "Verbal": "Above average"},
        "situation": "Above average",
    },
    "Customer Support Executive": {
        "about": "Helping customers solve problems by phone, chat or email.",
        "traits": {"Agreeableness": "High", "Emotional stability": "High"},
        "reasoning": {"Verbal": "Average"},
        "situation": "Average",
    },
    "Operations Executive": {
        "about": "Running day-to-day processes, schedules and logistics.",
        "traits": {"Conscientiousness": "High", "Emotional stability": "Average"},
        "reasoning": {"Numerical": "Average", "Logical": "Average"},
    },
    "HR Executive": {
        "about": "Hiring, onboarding, employee relations and policies.",
        "traits": {"Agreeableness": "High", "Extraversion": "Average", "Emotional stability": "Average"},
        "reasoning": {"Verbal": "Above average"},
        "situation": "Above average",
    },
    "Finance / Accounts Executive": {
        "about": "Bookkeeping, budgeting, reporting and compliance.",
        "traits": {"Conscientiousness": "High", "Emotional stability": "Average"},
        "reasoning": {"Numerical": "Above average", "Logical": "Average"},
    },
    "Content Writer": {
        "about": "Writing articles, social posts, scripts and copy.",
        "traits": {"Openness": "High", "Conscientiousness": "Average"},
        "reasoning": {"Verbal": "High"},
    },
    "Graphic / UI Designer": {
        "about": "Designing visuals, layouts and user interfaces.",
        "traits": {"Openness": "High", "Conscientiousness": "Average"},
        "reasoning": {"Logical": "Average", "Verbal": "Average"},
    },
    "Teacher / Trainer": {
        "about": "Teaching, coaching and explaining ideas clearly.",
        "traits": {"Agreeableness": "High", "Extraversion": "Average", "Emotional stability": "Average"},
        "reasoning": {"Verbal": "Above average"},
        "situation": "Above average",
    },
    "Team Lead / Manager": {
        "about": "Leading people, setting priorities and resolving issues.",
        "traits": {"Emotional stability": "High", "Extraversion": "Average", "Conscientiousness": "Average", "Agreeableness": "Average"},
        "reasoning": {"Logical": "Average", "Verbal": "Above average"},
        "situation": "Above average",
    },
    "Admin / Back Office Executive": {
        "about": "Records, documentation, scheduling and coordination.",
        "traits": {"Conscientiousness": "High", "Agreeableness": "Average"},
        "reasoning": {"Verbal": "Average", "Numerical": "Average"},
    },
}

STREAMS = {  # school students: subject streams to explore after class 10
    "Science (PCM: maths focus)": {
        "traits": {"Conscientiousness": "Average", "Openness": "Average"},
        "reasoning": {"Logical": "Above average", "Numerical": "Above average"},
    },
    "Science (PCB: biology focus)": {
        "traits": {"Conscientiousness": "High", "Agreeableness": "Average"},
        "reasoning": {"Logical": "Average", "Numerical": "Average", "Verbal": "Average"},
    },
    "Commerce": {
        "traits": {"Conscientiousness": "Average", "Extraversion": "Average"},
        "reasoning": {"Numerical": "Above average", "Verbal": "Average"},
    },
    "Humanities / Arts": {
        "traits": {"Openness": "High", "Agreeableness": "Average"},
        "reasoning": {"Verbal": "Above average"},
    },
    "Creative & Design": {
        "traits": {"Openness": "High"},
        "reasoning": {"Logical": "Average", "Verbal": "Average"},
    },
}

# Interview questions to probe each requirement a candidate did not fully meet.
PROBES = {
    "Openness": "Tell me about a time you had to learn something completely new quickly. How did you approach it?",
    "Conscientiousness": "Walk me through how you plan and track your work in a busy week.",
    "Extraversion": "Describe a time you had to persuade or present to a group of people you didn't know.",
    "Agreeableness": "Tell me about a disagreement with a colleague. How did you resolve it?",
    "Emotional stability": "Describe your most stressful deadline. What did you do to stay effective?",
    "Logical": "Here is a problem with incomplete information. How would you work out the answer?",
    "Numerical": "Give an example of a decision you made using numbers or data.",
    "Verbal": "Summarise a complex document or idea you had to explain to others.",
    "Situation": "Tell me about a time you had to handle a difficult person or situation at work.",
}
