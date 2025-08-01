from extensions import db
from datetime import datetime
import uuid

class Video(db.Model):
    __tablename__ = 'videos'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='PENDING')
    input_key = db.Column(db.String(512), nullable=False)
    output_key = db.Column(db.String(512))
    source_language = db.Column(db.String(10))
    target_language = db.Column(db.String(10), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
