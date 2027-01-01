from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import APIKeyHeader
from pydantic import BaseModel

from app.validation import OperationInput, OperationType
from app.auth import verify_api_key
from app.services import CalculatorService
from app.persistence import CalculationRepository

router = APIRouter()

api_key_header = APIKeyHeader(name="Authorization", auto_error=False)

class CalculateRequest(BaseModel):
    operand_a: float
    operand_b: float

class CalculateResponse(BaseModel):
    result: float

def get_calculator_service(
    db=Depends(CalculationRepository.get_session),
    api_key: str = Depends(verify_api_key)
) -> CalculatorService:
    return CalculatorService(db)

@router.post("/add", response_model=CalculateResponse)
def add(
    req: CalculateRequest,
    service: CalculatorService = Depends(get_calculator_service)
):
    result = service.perform("add", req.operand_a, req.operand_b)
    return CalculateResponse(result=result)

@router.post("/subtract", response_model=CalculateResponse)
def subtract(
    req: CalculateRequest,
    service: CalculatorService = Depends(get_calculator_service)
):
    result = service.perform("subtract", req.operand_a, req.operand_b)
    return CalculateResponse(result=result)

@router.post("/multiply", response_model=CalculateResponse)
def multiply(
    req: CalculateRequest,
    service: CalculatorService = Depends(get_calculator_service)
):
    result = service.perform("multiply", req.operand_a, req.operand_b)
    return CalculateResponse(result=result)

@router.post("/divide", response_model=CalculateResponse)
def divide(
    req: CalculateRequest,
    service: CalculatorService = Depends(get_calculator_service)
):
    if req.operand_b == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Division by zero is not allowed."
        )
    result = service.perform("divide", req.operand_a, req.operand_b)
    return CalculateResponse(result=result)

@router.get("/history", response_model=list[CalculateResponse])
def history(
    service: CalculatorService = Depends(get_calculator_service)
):
    records = service.get_history()
    return [CalculateResponse(result=r.result) for r in records]