from fastapi import FastAPI, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import pdfplumber
import io

from reader import read_circular   # your existing AI reader

app = FastAPI()

# This lets his dashboard (on a different website) call your API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allows any website to call it (fine for hackathon)
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def home():
    return {"message": "NIYAMA API is running!"}

@app.post("/extract")
async def extract_rules(file: UploadFile):
    """Receive a PDF, read it, return the extracted rules."""
    # read the uploaded PDF
    contents = await file.read()
    text = ""
    with pdfplumber.open(io.BytesIO(contents)) as pdf:
        for page in pdf.pages:
            text += (page.extract_text() or "") + "\n"

    # run your AI reader on it
    rules = read_circular(text)

    # send the rules back
    return {"count": len(rules), "rules": rules}