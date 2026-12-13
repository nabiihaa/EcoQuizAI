from fastapi import APIRouter, Depends, HTTPException, status
from schemas.history import SaveResultRequest, DashboardStatsResponse
from routes.auth import get_current_user
from db.history import save_quiz_result, get_user_stats

router = APIRouter(prefix="/api/history", tags=["Quiz History"])

@router.post("/save", status_code=status.HTTP_201_CREATED)
def save_result(req: SaveResultRequest, current_user: dict = Depends(get_current_user)):
    """Saves a completed quiz result for the authenticated user."""
    try:
        saved = save_quiz_result(
            user_id=current_user["id"],
            topic=req.topic,
            score=req.score,
            total=req.total,
            percentage=req.percentage
        )
        return {"status": "success", "data": saved}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dashboard", response_model=DashboardStatsResponse)
def get_dashboard(current_user: dict = Depends(get_current_user)):
    """Fetches user dashboard statistics and recent quiz history."""
    try:
        stats = get_user_stats(user_id=current_user["id"])
        return DashboardStatsResponse(**stats)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
