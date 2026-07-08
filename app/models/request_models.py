from pydantic import BaseModel, Field


class AgentRequest(BaseModel):

    request: str = Field(
        ...,
        min_length=10,
        description="Natural language request."
    )


class AgentResponse(BaseModel):

    status: str

    document_type: str

    execution_plan: list

    reflection: str

    document_name: str

    download_path: str

    processing_time: str