from fastapi import APIRouter, HTTPException
from app.database import reports

router = APIRouter(prefix="/report", tags=["Report"])

@router.get("/{task_id}")
async def get_report(task_id: str):
    report = await reports.find_one({"task_id": task_id}, {"_id": 0})
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report

