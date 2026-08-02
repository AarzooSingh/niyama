"""
test_accuracy.py  —  measures how good NIYAMA's AI reader is.

WHAT IT DOES (in plain words):
  1. Reads the human answer key (answer_key.txt) — the correct answers.
  2. Asks the AI to read each rule and give ITS answer.
  3. Compares the two and counts how many match.
  4. Prints two scores:
       ACCURACY = how often the AI was exactly right
       SAFETY   = right OR it flagged the rule for human review (so a human would catch it)

HOW TO RUN (for the Rulebook person):
  Just type:   python test_accuracy.py
  Make sure answer_key.txt and reader.py are in the same folder.
"""

from reader import read_circular   # Aarzoo's AI reader

FLAG_THRESHOLD = 85   # if the AI's confidence is below this, it's "flagged for human review"


def load_answer_key(filename="answer_key.txt"):
    """Read the human answer key file into a list."""
    rules = []
    with open(filename, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            # skip blank lines and comments
            if not line or line.startswith("#"):
                continue
            # each line is:  clause | frequency | text
            parts = line.split("|")
            if len(parts) != 3:
                continue
            rules.append({
                "clause": parts[0].strip(),
                "correct_frequency": parts[1].strip(),
                "text": parts[2].strip(),
            })
    return rules


def normalise(word):
    """Make frequencies comparable: lowercase, strip spaces, treat 'yearly'='annual'."""
    w = str(word).strip().lower()
    if w in ("yearly", "annually"):
        w = "annual"
    if w == "half yearly":
        w = "half-yearly"
    return w


def main():
    answer_key = load_answer_key()
    if not answer_key:
        print("No rules found in answer_key.txt. Add some rules first.")
        return

    print(f"Testing the AI on {len(answer_key)} rules from the answer key...\n")

    correct = 0
    wrong = 0
    wrong_but_flagged = 0

    for item in answer_key:
        # ask the AI to read just this one rule's text
        ai_rules = read_circular(item["text"])
        if not ai_rules:
            print(f"  Clause {item['clause']}: AI returned nothing -> counted as WRONG")
            wrong += 1
            continue

        ai = ai_rules[0]   # the AI's answer for this rule
        ai_freq = normalise(ai.get("how_often", ""))
        true_freq = normalise(item["correct_frequency"])
        confidence = ai.get("confidence", 100)
        flagged = confidence < FLAG_THRESHOLD

        if ai_freq == true_freq:
            correct += 1
            print(f"  Clause {item['clause']}: AI said '{ai.get('how_often')}', truth '{item['correct_frequency']}'  -> CORRECT (conf {confidence}%)")
        else:
            wrong += 1
            if flagged:
                wrong_but_flagged += 1
                print(f"  Clause {item['clause']}: AI said '{ai.get('how_often')}', truth '{item['correct_frequency']}'  -> WRONG but FLAGGED for review (conf {confidence}%) — safe")
            else:
                print(f"  Clause {item['clause']}: AI said '{ai.get('how_often')}', truth '{item['correct_frequency']}'  -> WRONG and NOT flagged (conf {confidence}%) — needs attention")

    total = len(answer_key)
    accuracy = correct / total * 100
    safety = (correct + wrong_but_flagged) / total * 100

    print("\n" + "=" * 50)
    print("RESULTS")
    print("=" * 50)
    print(f"Total rules tested:  {total}")
    print(f"Correct:             {correct}")
    print(f"Wrong:               {wrong}  (of which {wrong_but_flagged} were flagged for review)")
    print()
    print(f"ACCURACY = {correct}/{total} = {accuracy:.0f}%")
    print(f"   (how often the AI was exactly right)")
    print()
    print(f"SAFETY   = {correct + wrong_but_flagged}/{total} = {safety:.0f}%")
    print(f"   (AI was right, OR knew to flag it for a human)")
    print("=" * 50)
    print("\nUse these two numbers in the pitch, deck, and video!")


if __name__ == "__main__":
    main()