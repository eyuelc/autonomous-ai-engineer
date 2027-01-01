from fastapi import FastAPI

app = FastAPI(title="Bookstore Save Test")

@app.get("/")
def root():
    return {"message": "Bookstore API is running"}
