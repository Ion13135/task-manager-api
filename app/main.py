from fastapi import FastAPI
from app.routers import auth, tasks, users

app = FastAPI(title="Task Manager API", version="0.6.0")

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(tasks.router)

# ... Keep the rest (/, /health, /about, /hello/{name}) exactly as it is ...


@app.get("/")
def read_root():
    """Root endpoint - returns a welcome message."""
    return {"message": "Hello, Backend!"}


@app.get("/health")
def health_check():
    """Health check endpoint - used to verify the server is running."""
    return {"status": "ok"}


# --- Paste your homework endpoints (/about and /hello/{name}) below ---

@app.get("/about")
def get_about():
    """Returns information about the app."""
    return {"app": "Task Manager API", "author": "Ion"}

@app.get("/hello/{name}")
def say_hello(name: str):
    """Returns a personalized greeting."""
    return {"message": f"Hello, {name}!"}

