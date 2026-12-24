import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import auth, maps, progress

app = FastAPI(title="Из Грязи в Князи API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # для разработки; в проде укажите домен
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health():
    return {"status": "ok"}


app.include_router(auth.router)
app.include_router(maps.router)
app.include_router(progress.router)

if __name__ == "__main__":
    uvicorn.run(app, reload=True)