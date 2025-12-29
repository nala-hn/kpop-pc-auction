from fastapi import FastAPI, Depends, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from .database import engine, Base, get_db
from . import models
import json
from .websocket_manager import manager

Base.metadata.create_all(bind=engine)

app = FastAPI(title="K-Pop Auction API")

@app.get("/")
def read_root():
    return {"message": "Server is running!"}

@app.post("/setup-master-data")
def setup_master_data(db: Session = Depends(get_db)):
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

@app.websocket("/ws/auction/{auction_id}")
async def websocket_endpoint(websocket: WebSocket, auction_id: str):
    await manager.connect(websocket, auction_id)
    try:
        await websocket.send_json({"message": f"Welcome to auction room {auction_id}"})
        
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