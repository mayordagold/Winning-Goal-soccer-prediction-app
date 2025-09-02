from app import db
from datetime import datetime

class Prediction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, nullable=False)
    home_team = db.Column(db.String(100), nullable=False)
    away_team = db.Column(db.String(100), nullable=False)
    league = db.Column(db.String(100), nullable=False)
    bet_type = db.Column(db.String(50), nullable=False)
    pick = db.Column(db.String(50), nullable=False)
    odds = db.Column(db.Float, nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    value = db.Column(db.Float, nullable=False)
    risk = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date.isoformat(),
            'homeTeam': self.home_team,
            'awayTeam': self.away_team,
            'league': self.league,
            'betType': self.bet_type,
            'pick': self.pick,
            'odds': self.odds,
            'confidence': self.confidence,
            'value': self.value,
            'risk': self.risk
        }

class PerformanceRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.DateTime, nullable=False)
    match = db.Column(db.String(150), nullable=False)
    pick = db.Column(db.String(50), nullable=False)
    odds = db.Column(db.Float, nullable=False)
    stake = db.Column(db.Float, default=1.0)
    result = db.Column(db.String(20), nullable=False)  # 'won', 'lost', 'push'
    profit = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date.isoformat(),
            'match': self.match,
            'pick': self.pick,
            'odds': self.odds,
            'stake': self.stake,
            'result': self.result,
            'profit': self.profit
        }