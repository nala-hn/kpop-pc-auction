from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Numeric, Text
from sqlalchemy.orm import relationship
from .database import Base
import datetime

class Group(Base):
    __tablename__ = "groups"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    photocards = relationship("Photocard", back_populates="group")

class Rarity(Base):
    __tablename__ = "rarities"
    id = Column(Integer, primary_key=True, index=True)
    label = Column(String, unique=True, nullable=False)
    color_code = Column(String)
    photocards = relationship("Photocard", back_populates="rarity")

class Photocard(Base):
    __tablename__ = "photocards"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    image_url = Column(Text, nullable=False)
    group_id = Column(Integer, ForeignKey("groups.id"))
    rarity_id = Column(Integer, ForeignKey("rarities.id"))
    
    group = relationship("Group", back_populates="photocards")
    rarity = relationship("Rarity", back_populates="photocards")
    auction = relationship("Auction", back_populates="photocard", uselist=False)

class Auction(Base):
    __tablename__ = "auctions"
    id = Column(Integer, primary_key=True, index=True)
    photocard_id = Column(Integer, ForeignKey("photocards.id"))
    start_price = Column(Numeric, nullable=False)
    current_price = Column(Numeric, nullable=False)
    end_time = Column(DateTime, nullable=False)
    status = Column(String, default="ACTIVE")
    
    photocard = relationship("Photocard", back_populates="auction")
    bids = relationship("Bid", back_populates="auction")

class Bid(Base):
    __tablename__ = "bids"
    id = Column(Integer, primary_key=True, index=True)
    auction_id = Column(Integer, ForeignKey("auctions.id"))
    bidder_name = Column(String, nullable=False)
    amount = Column(Numeric, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    auction = relationship("Auction", back_populates="bids")