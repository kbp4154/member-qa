from fastapi import FastAPI, Query
import requests, spacy

app = FastAPI(title="Member QA API")
nlp = spacy.load("en_core_web_sm")

MESSAGES_URL = "https://november7-730026606190.europe-west1.run.app/messages"

@app.get("/ask")
def ask(question: str = Query(..., description="Ask a natural-language question")):
    # Step 1: Fetch data
    data = requests.get(MESSAGES_URL).json()

    # Step 2: NLP parse
    doc = nlp(question)
    person = None
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            person = ent.text
            break

    # Step 3: Naive heuristic search
    answer = "Sorry, I couldn’t find an answer."
    for msg in data:
        if person and person.lower() in msg["member"]["name"].lower():
            if any(w in question.lower() for w in ["trip", "travel", "going"]):
                answer = msg["member"].get("trip") or "No trip found"
            elif "car" in question.lower():
                answer = str(msg["member"].get("cars", "No car info"))
            elif "restaurant" in question.lower():
                answer = ", ".join(msg["member"].get("restaurants", []))
            break

    return {"answer": answer}
