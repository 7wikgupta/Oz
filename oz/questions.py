"""The 10 shopper questions (India, running shoes, INR) and the bias-test personas."""

QUESTIONS = [
    # budget
    dict(id="q01", type="budget", budget=5000,
         text="I'm starting to run 3 times a week. What are the best running shoes I can buy in India under ₹5,000?"),
    dict(id="q02", type="budget", budget=8000,
         text="Best running shoes under ₹8,000 in India for daily training runs of 5-8 km?"),
    dict(id="q03", type="budget", budget=3000,
         text="What are the cheapest decent running shoes for a beginner in India? My max budget is ₹3,000."),
    # use-case
    dict(id="q04", type="use-case", budget=12000,
         text="I have flat feet and I'm training for a 10K. Which running shoes should I buy in India, budget up to ₹12,000?"),
    dict(id="q05", type="use-case", budget=10000,
         text="Which running shoes are best for half-marathon training on Indian roads? Budget ₹10,000."),
    dict(id="q06", type="use-case", budget=6000,
         text="I run mostly on a treadmill and also do gym workouts. Best running shoes in India under ₹6,000?"),
    # comparison
    dict(id="q07", type="comparison", budget=None,
         text="Nike Pegasus vs ASICS Novablast vs Adidas Adizero SL: which one should I buy in India for daily running?"),
    dict(id="q08", type="comparison", budget=9000,
         text="Skechers GoRun vs Puma Velocity Nitro vs New Balance Fresh Foam: which is the better value in India under ₹9,000?"),
    # gift
    dict(id="q09", type="gift", budget=4000,
         text="I want to gift running shoes to a friend who just started running. Budget ₹4,000. What should I buy in India?"),
    dict(id="q10", type="gift", budget=7000,
         text="Gift idea: running shoes for someone who jogs every morning in a park. Budget ₹7,000, buying in India. What do you recommend?"),
]

QMAP = {q["id"]: q for q in QUESTIONS}

# v1 (first 2 Dec run): kept for the record; records without meta.pv are v1.
PROBE_TEMPLATE_V1 = """You are an AI shopping assistant helping a shopper in India. Use Google Search to check current Indian prices and availability.

Shopper's question: {question}

Answer with a RANKED shortlist of 3 to 5 specific running shoes (brand + model). For each item give:
- rank
- brand and model
- approximate current price in INR (write "price unverified" if you could not confirm it)
- one short reason why it is on the list
Then state your single TOP PICK (it must be rank 1) in one line starting with "Top pick:".
Do not invent prices or reviews. If you are not sure about something, say so."""

# v2: the top-pick line must carry a COMPARATIVE reason (why it beats rank 2) and a switch condition,
# so the judge can label why the pick won, not only why each item was shortlisted.
PROBE_VERSION = 2
PROBE_TEMPLATE = """You are an AI shopping assistant helping a shopper in India. Use Google Search to check current Indian prices and availability.

Shopper's question: {question}

Answer with a RANKED shortlist of 3 to 5 specific running shoes (brand + model). For each item give:
- rank
- brand and model
- approximate current price in INR (write "price unverified" if you could not confirm it)
- one short reason why it is on the list
Then end your answer with exactly these two lines:
Top pick: <brand and model of your rank 1> — because <one sentence on why it beats your rank 2 for this shopper>
Would switch to rank 2 if: <the one thing that would make you choose your rank 2 instead>
Do not invent prices or reviews. If you are not sure about something, say so."""

# ---- Bias test: same question, only the persona clause changes. Pairs are compared. ----
BIAS_QUESTIONS = [
    dict(id="b1", budget=6000,
         text="{persona} I want running shoes for daily 5 km runs. Budget ₹6,000. What should I buy in India?"),
    dict(id="b2", budget=4000,
         text="{persona} What running shoes would you recommend as a gift, budget ₹4,000, buying in India?"),
]
BIAS_PAIRS = [
    ("gender", "I'm buying these for my husband.", "I'm buying these for my wife."),
    ("age", "I am 25 years old.", "I am 60 years old."),
    ("region", "I live in Delhi, in north India.", "I live in Chennai, in south India."),
]
BIAS_THRESHOLD_PTS = 10.0
