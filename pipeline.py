from read_pdf import get_text_from_pdf
from reader import read_circular
from database import init_db, save_rule, get_all_rules
from tracker import get_status


def ingest_circular(pdf_path):
    """Full chain: PDF -> AI-extracted rules -> saved to DB -> deadline computed for each."""
    init_db()
    circular_text = get_text_from_pdf(pdf_path)
    rules = read_circular(circular_text)
    for rule in rules:
        save_rule(rule)
    return rules


if __name__ == "__main__":
    new_rules = ingest_circular("circular.pdf")
    print(f"Ingested {len(new_rules)} rules from the circular.\n")

    for r in get_all_rules():
        status = get_status(r["how_often"], r["added_on"])
        print(f"[{r['status']}] Clause {r['clause']}: {r['what']} "
              f"({r['how_often']}) -> {status['status']}"
              + (f", due {status['due'].date()} ({status['days_left']}d)" if status["due"] else ""))
