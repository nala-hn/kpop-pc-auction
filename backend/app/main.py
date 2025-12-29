from fastapi import FastAPI, Depends, WebSocket, WebSocketDisconnect, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
from .database import engine, Base, get_db
from . import models
from .websocket_manager import manager
import json
from fastapi.middleware.cors import CORSMiddleware

Base.metadata.create_all(bind=engine)

app = FastAPI(title="K-Pop Auction API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PhotocardCreate(BaseModel):
    name: str
    image_url: str
    group_id: int
    rarity_id: int

class PhotocardResponse(PhotocardCreate):
    id: int
    class Config:
        from_attributes = True

@app.get("/")
def read_root():
    return {"message": "Server is running!", "status": "online"}

@app.post("/setup-master-data")
def setup_master_data(db: Session = Depends(get_db)):
    """Mengisi data awal untuk Group dan Rarity"""
    if not db.query(models.Group).first():
        groups = [models.Group(name="NewJeans"), models.Group(name="aespa"), models.Group(name="IVE")]
        db.add_all(groups)

    if not db.query(models.Rarity).first():
        rarities = [
            models.Rarity(label="Common", color_code="#9ca3af"),
            models.Rarity(label="Rare", color_code="#3b82f6"),
            models.Rarity(label="Super Rare", color_code="#ef4444")
        ]
        db.add_all(rarities)
    
    db.commit()
    return {"message": "Master data created!"}

@app.post("/photocards", response_model=PhotocardResponse)
def create_photocard(pc: PhotocardCreate, db: Session = Depends(get_db)):
    """Menyimpan metadata photocard (URL Cloudinary) ke Postgres"""
    new_pc = models.Photocard(
        name=pc.name,
        image_url=pc.image_url,
        group_id=pc.group_id,
        rarity_id=pc.rarity_id
    )
    db.add(new_pc)
    db.commit()
    db.refresh(new_pc)
    return new_pc

@app.get("/photocards", response_model=List[PhotocardResponse])
def get_all_photocards(db: Session = Depends(get_db)):
    """Mengambil semua daftar photocard untuk Gallery"""
    return db.query(models.Photocard).all()

@app.websocket("/ws/auction/{auction_id}")
async def websocket_endpoint(websocket: WebSocket, auction_id: str):
    await manager.connect(websocket, auction_id)
    try:
        await websocket.send_json({"type": "INFO", "message": f"Connected to room {auction_id}"})
        
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get("type") == "NEW_BID":
                response = {
                    "type": "BID_UPDATE",
                    "bidder": message.get("user"),
                    "amount": message.get("amount")
                }
                await manager.broadcast_to_room(auction_id, response)
                
    except WebSocketDisconnect:
        manager.disconnect(websocket, auction_id)
    except Exception as e:
        print(f"Error: {e}")
        manager.disconnect(websocket, auction_id)