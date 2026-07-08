from fastapi import FastAPI

from app.routes.agent_routes import router

app = FastAPI(

    title="Fluid AI Autonomous Agent",

    version="1.0.0",

    description="Autonomous AI Agent Assignment"

)

app.include_router(router)


@app.get("/")
def home():

    return {

        "message": "Fluid AI Autonomous Agent",

        "status": "Running"

    }


@app.get("/health")
def health():

    return {

        "status": "Healthy"

    }