from fastapi import FastAPI
from app.routes import admin_routes, org_routes
from app.startup import run_startup_tasks

app = FastAPI(title="Org Management Service (Refined)")

# run synchronous startup tasks (index creation)
run_startup_tasks()

app.include_router(admin_routes.router)
app.include_router(org_routes.router)

@app.get("/")
async def root():
    return {"message": "Org Management Service - running"}
