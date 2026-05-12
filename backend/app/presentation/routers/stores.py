from fastapi import APIRouter, Depends, HTTPException

from app.application.store_service import StoreService
from app.presentation.deps import get_store_service
from app.presentation.schemas import StoreCreate, StoreOut

router = APIRouter(prefix="/stores", tags=["stores"])


@router.get("/", response_model=list[StoreOut])
def list_stores(svc: StoreService = Depends(get_store_service)):
    return [StoreOut(id=s.id, name=s.name, address=s.address, created_at=s.created_at) for s in svc.list_stores()]


@router.post("/", response_model=StoreOut, status_code=201)
def create_store(body: StoreCreate, svc: StoreService = Depends(get_store_service)):
    s = svc.create_store(name=body.name, address=body.address)
    return StoreOut(id=s.id, name=s.name, address=s.address, created_at=s.created_at)


@router.get("/{store_id}", response_model=StoreOut)
def get_store(store_id: str, svc: StoreService = Depends(get_store_service)):
    s = svc.get_store(store_id)
    if not s:
        raise HTTPException(404, "Store not found")
    return StoreOut(id=s.id, name=s.name, address=s.address, created_at=s.created_at)
