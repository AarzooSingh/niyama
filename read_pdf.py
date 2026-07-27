import pdfplumber
from reader import read_circular   # reuse the Reader you built

def get_text_from_pdf(filename):
    text = ""
    with pdfplumber.open(filename) as pdf:
        for page in pdf.pages:
            text = text + (page.extract_text() or "") + "\n"
    return text


if __name__ == "__main__":
    circular_text = get_text_from_pdf("circular.pdf")
    print("--- Text found in PDF: ---")
    print(circular_text)
    print("--------------------------\n")

    rules = read_circular(circular_text)
    print(f"Found {len(rules)} rules:\n")
    for r in rules:
        print(f"Clause {r['clause']}: {r['who']} must {r['what']} — {r['how_often']}")