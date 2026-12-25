# 
from pydantic import BaseModel, Field, ConfigDict


class ChatRequest(BaseModel):
    """Données envoyées par le frontend pour interroger SAVIA."""

    model_config = ConfigDict(str_strip_whitespace=True)

    question: str = Field(
        ...,
        min_length=2,
        max_length=2000,
        description="Question posée à l'assistant SAVIA.",
        examples=["Comment résoudre un bourrage papier ?"],
    )

    thread_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=100,
        description="Identifiant de la conversation existante.",
    )
