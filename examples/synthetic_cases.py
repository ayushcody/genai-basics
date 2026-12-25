"""Synthetic test cases: growing an eval set past the questions you thought of.

Runs offline, standard library only:

    python synthetic_cases.py

A golden set written by hand runs out at about the twentieth question, and it
is biased towards the questions the author already had in mind. This generates
candidates from the corpus, then filters them: the corpus has to be able to
answer them, they must not leak their own answer, they must not duplicate a
case you already have, and the intents have to stay balanced.
"""

import random
import re

STOPWORDS = set("""a an the is are was were do does did can could would should i my me
you your we our it its of for to in on at with and or if then than that this what
which how when where who please tell many much long often fast soon far will""".split())

CORPUS = {
    "d1": ("Delivery", "Delivery takes 2 to 4 days in Pune and Pimpri-Chinchwad, and 5 to 7 "
                       "days to other cities. Orders ship within 2 working days."),
    "d2": ("Returns", "Returns are accepted within 15 days with the receipt. Opened food "
                      "items cannot be returned."),
    "d3": ("Payment", "Payment methods are cards, UPI and cash on delivery. A refund reaches "
                      "the original payment method in 5 working days."),
    "d4": ("Warranty", "The warranty covers a kettle for 2 years. A warranty claim needs the "
                       "order id and a photo of the fault."),
    "d5": ("Contact", "Support hours are 9am to 9pm IST on WhatsApp. An escalation is "
                      "answered within 1 working day."),
    "d6": ("Stock", "Stock levels update every 15 minutes. The blue kettle is out of stock "
                    "until the first week of January."),
}

HAND_WRITTEN = [
    {"question": "How long does delivery to Pune take?", "intent": "Delivery",
     "doc": "d1", "answer": "2 to 4 days"},
    {"question": "Can I return an opened item?", "intent": "Returns", "doc": "d2",
     "answer": "Opened food items cannot be returned"},
    {"question": "How long do refunds take?", "intent": "Payment", "doc": "d3",
     "answer": "5 working days"},
    {"question": "What warranty does the kettle have?", "intent": "Warranty", "doc": "d4",
     "answer": "2 year warranty"},
]

TEMPLATES = {
    "Delivery": ["how many days does delivery to {city} take",
                 "when will my order reach {city}",
                 "how long is shipping to {city}",
                 "do you deliver to {city}"],
    "Returns": ["can i return {product} after {days} days",
                "what is the return window for {product}",
                "i want to return {product}, is that allowed"],
    "Payment": ["which payment methods do you accept",
                "how long does a refund take to reach my card",
                "can i pay cash on delivery",
                "when will my refund arrive"],
    "Warranty": ["what is the warranty on the {product}",
                 "how do i claim warranty for the {product}",
                 "is the {product} covered for {years} years"],
    "Contact": ["what are your support hours",
                "how fast is an escalation answered",
                "can i reach support on whatsapp"],
    "Stock": ["is the {product} in stock",
              "when will the {product} be back",
              "how often does stock update"],
}

SLOTS = {"city": ["Pune", "Mumbai", "Delhi", "Bengaluru", "Chennai", "Kolkata"],
         "product": ["blue kettle", "mug", "plate", "toaster", "blender"],
         "days": ["7", "15", "30"],
         "years": ["1", "2", "3"]}


def normalise(word):
    """Crude plural and past-tense stripping. Enough to compare two word sets, not a stemmer."""
    if len(word) > 4 and word.endswith("ed"):
        return word[:-2]
    if len(word) > 3 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]
    return word


def content_words(text):
    return {normalise(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOPWORDS}


def corpus_vocabulary():
    vocab = set()
    for _, text in CORPUS.values():
        vocab |= content_words(text)
    return vocab


def generate(seed=7, per_template=2):
    """Deterministic candidate generation: templates x slots, seeded so runs are comparable."""
    rng = random.Random(seed)
    cases = []
    for intent, templates in TEMPLATES.items():
        for template in templates:
            for _ in range(per_template):
                slots = {name: rng.choice(values)
                         for name, values in SLOTS.items() if "{" + name + "}" in template}
                question = template.format(**slots)
                cases.append({"question": question, "intent": intent})
    return cases


def answerable(question, vocab):
    """Proxy for 'the corpus can answer this': every content word is in the corpus, or is a slot value.

    Slot values are the test's inputs, not knowledge: the corpus answers "deliveries to other
    cities take 5 to 7 days" generically, so a question naming a new city is still answerable.
    """
    slot_values = {word for values in SLOTS.values() for value in values for word in content_words(value)}
    missing = content_words(question) - vocab - slot_values
    return (not missing), sorted(missing)


def leaks_answer(question, answer):
    """A case that contains its own answer measures string matching, not retrieval."""
    numbers = set(re.findall(r"\b\d+\b", answer))
    asked = set(re.findall(r"\b\d+\b", question))
    return bool(numbers & asked)


def similarity(a, b):
    wa, wb = content_words(a), content_words(b)
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)


def filter_cases(candidates, gold=HAND_WRITTEN, per_intent_cap=6, duplicate_at=0.8):
    """Run the funnel and report what each stage removed, because a silent filter is a bug."""
    vocab = corpus_vocabulary()
    funnel = [("generated", len(candidates))]
    kept, dropped = [], {"unanswerable": 0, "leaks_answer": 0, "duplicate": 0, "over_cap": 0}

    stage_one = []
    for case in candidates:
        ok, _missing = answerable(case["question"], vocab)
        if ok:
            stage_one.append(case)
        else:
            dropped["unanswerable"] += 1
    funnel.append(("answerable", len(stage_one)))

    stage_two = []
    for case in stage_one:
        intent_doc = next((k for k, (intent, _) in CORPUS.items() if intent == case["intent"]), None)
        answer = CORPUS[intent_doc][1] if intent_doc else ""
        if leaks_answer(case["question"], answer):
            dropped["leaks_answer"] += 1
        else:
            stage_two.append(case)
    funnel.append(("no leaked answer", len(stage_two)))

    stage_three = []
    seen = [g["question"] for g in gold]
    for case in stage_two:
        if any(similarity(case["question"], other) >= duplicate_at for other in seen):
            dropped["duplicate"] += 1
            continue
        seen.append(case["question"])
        stage_three.append(case)
    funnel.append(("not a duplicate", len(stage_three)))

    counts = {}
    for case in stage_three:
        if counts.get(case["intent"], 0) >= per_intent_cap:
            dropped["over_cap"] += 1
            continue
        counts[case["intent"]] = counts.get(case["intent"], 0) + 1
        kept.append(case)
    funnel.append(("intent balance", len(kept)))
    return {"funnel": funnel, "kept": kept, "dropped": dropped}


def coverage(cases):
    """Which documents and intents a set actually exercises."""
    docs, intents = set(), set()
    for case in cases:
        intents.add(case["intent"])
        if case.get("doc"):
            docs.add(case["doc"])
        else:
            for key, (intent, _) in CORPUS.items():
                if intent == case["intent"]:
                    docs.add(key)
    return {"docs": len(docs), "intents": len(intents), "cases": len(cases)}


def review_sample(cases, every=3):
    """A human has to read some of it. Sample on a fixed stride, not on whatever looks interesting."""
    return [case for index, case in enumerate(cases) if index % every == 0]


def main():
    print("Synthetic test cases: generate wide, filter hard, review a sample\n")
    print("Corpus: %d documents, hand-written golden set: %d cases\n"
          % (len(CORPUS), len(HAND_WRITTEN)))

    candidates = generate()
    result = filter_cases(candidates)

    print("1. The funnel")
    for stage, count in result["funnel"]:
        print("   %-18s %3d" % (stage, count))
    print("   dropped: " + ", ".join("%s %d" % (k, v) for k, v in sorted(result["dropped"].items())))
    print()

    hand, synth = coverage(HAND_WRITTEN), coverage(result["kept"])
    print("2. Coverage, hand-written against generated")
    print("   %-14s %-8s %-9s %s" % ("", "cases", "docs", "intents"))
    print("   %-14s %-8d %-9d %d" % ("hand-written", hand["cases"], hand["docs"], hand["intents"]))
    print("   %-14s %-8d %-9d %d" % ("generated", synth["cases"], synth["docs"], synth["intents"]))
    print()

    print("3. What survived, by intent")
    per_intent = {}
    for case in result["kept"]:
        per_intent[case["intent"]] = per_intent.get(case["intent"], 0) + 1
    for intent, count in sorted(per_intent.items()):
        print("   %-10s %d" % (intent, count))
    print()

    print("4. A sample of what a human would have to read")
    sample = review_sample(result["kept"])
    for case in sample:
        print("   [%s] %s" % (case["intent"], case["question"]))
    print("   %d of %d kept cases sampled for review" % (len(sample), len(result["kept"])))
    print()

    print("5. Why the filters exist, with the cases they removed")
    vocab = corpus_vocabulary()
    unanswerable = [c for c in candidates if not answerable(c["question"], vocab)[0]]
    for case in unanswerable[:2]:
        print("   unanswerable: %r, missing %s"
              % (case["question"], answerable(case["question"], vocab)[1]))
    leaked = [c for c in candidates if leaks_answer(c["question"], "within 15 days")]
    for case in leaked[:2]:
        print("   leaks its answer: %r" % case["question"])
    print()
    print("A generated set is not a better set, it is a wider one. It inherits the corpus's gaps")
    print("and the template's phrasing, so the numbers from it are only as honest as the review")
    print("sample you actually read. Keep the hand-written cases: they are your regression floor.")


if __name__ == "__main__":
    main()
