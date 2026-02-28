from pydantic import BaseModel, Field

class PredictionRequest(BaseModel):
    airline: str = Field(..., description="Airline IATA Code, e.g., AA, DL, WN")
    distance: float = Field(..., description="Flight distance in miles")
    day_of_week: int = Field(..., ge=0, le=6, description="Day of the week (0=Monday, 6=Sunday)")
    month: int = Field(..., ge=1, le=12, description="Month of the year (1-12)")

class PredictionResponse(BaseModel):
    delay_probability: float = Field(..., description="Probability of delay > 15 mins")
    prediction: str = Field(..., description="'Delayed' or 'On Time'")
