from fastapi import APIRouter

router = APIRouter(
    prefix="/diet",
    tags=["diet"]
)

@router.post("/classify")
async def classify_diet():
    return {
        "message": "Diet classified"
    }