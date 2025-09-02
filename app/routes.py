from flask import Blueprint, jsonify, request, current_app
from app import db
from app.models import Prediction, PerformanceRecord
from datetime import datetime, timedelta
import json

main = Blueprint('main', __name__)

@main.route('/')
def serve_frontend():
    return current_app.send_static_file('index.html')

@main.route('/api/predictions', methods=['GET'])
def get_predictions():
    bet_type = request.args.get('bet_type', 'all')
    min_confidence = float(request.args.get('min_confidence', 70))
    max_odds = float(request.args.get('max_odds', 2.30))
    min_odds = float(request.args.get('min_odds', 1.60))
    limit = int(request.args.get('limit', 10))
    
    # Base query
    query = Prediction.query.filter(
        Prediction.confidence >= min_confidence,
        Prediction.odds >= min_odds,
        Prediction.odds <= max_odds,
        Prediction.date >= datetime.utcnow()
    )
    
    # Filter by bet type if specified
    if bet_type != 'all':
        query = query.filter(Prediction.bet_type == bet_type)
    
    # Get results
    predictions = query.order_by(Prediction.confidence.desc()).limit(limit).all()
    
    return jsonify({
        'success': True,
        'data': [p.to_dict() for p in predictions],
        'count': len(predictions)
    })

@main.route('/api/performance', methods=['GET'])
def get_performance():
    days = int(request.args.get('days', 30))
    
    start_date = datetime.utcnow() - timedelta(days=days)
    records = PerformanceRecord.query.filter(
        PerformanceRecord.date >= start_date
    ).order_by(PerformanceRecord.date.desc()).all()
    
    # Calculate performance metrics
    total_bets = len(records)
    wins = len([r for r in records if r.result == "won"])
    losses = len([r for r in records if r.result == "lost"])
    pushes = len([r for r in records if r.result == "push"])
    
    total_stake = sum([r.stake for r in records])
    total_profit = sum([r.profit for r in records])
    
    win_rate = (wins / total_bets * 100) if total_bets > 0 else 0
    roi = (total_profit / total_stake * 100) if total_stake > 0 else 0
    
    return jsonify({
        'success': True,
        'records': [r.to_dict() for r in records],
        'metrics': {
            'totalBets': total_bets,
            'wins': wins,
            'losses': losses,
            'pushes': pushes,
            'winRate': round(win_rate, 1),
            'totalProfit': round(total_profit, 2),
            'roi': round(roi, 1)
        }
    })

@main.route('/api/update_predictions', methods=['POST'])
def update_predictions():
    # This endpoint would be called by a scheduled job to update predictions
    # For now, we'll just return a success message
    # In production, this would call your prediction model
    
    return jsonify({
        'success': True,
        'message': 'Predictions updated successfully'
    })

@main.route('/api/add_result', methods=['POST'])
def add_result():
    data = request.get_json()
    
    try:
        record = PerformanceRecord(
            date=datetime.fromisoformat(data['date']),
            match=data['match'],
            pick=data['pick'],
            odds=float(data['odds']),
            stake=float(data.get('stake', 1.0)),
            result=data['result'],
            profit=float(data['profit'])
        )
        
        db.session.add(record)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Result added successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Error adding result: {str(e)}'
        }), 400

@main.route('/api/seed_data', methods=['POST'])
def seed_data():
    """Endpoint to seed sample data for testing"""
    try:
        # Clear existing data
        db.session.query(Prediction).delete()
        db.session.query(PerformanceRecord).delete()
        
        # Add sample predictions
        sample_predictions = [
            Prediction(
                date=datetime.utcnow() + timedelta(days=1),
                home_team="Man City",
                away_team="Leeds",
                league="Premier League",
                bet_type="straight",
                pick="1",
                odds=1.65,
                confidence=72,
                value=5.8,
                risk="low"
            ),
            Prediction(
                date=datetime.utcnow() + timedelta(days=1),
                home_team="Barcelona",
                away_team="Getafe",
                league="La Liga",
                bet_type="double",
                pick="1X",
                odds=1.45,
                confidence=85,
                value=4.7,
                risk="low"
            ),
            Prediction(
                date=datetime.utcnow() + timedelta(days=2),
                home_team="Bayern Munich",
                away_team="Stuttgart",
                league="Bundesliga",
                bet_type="ou",
                pick="Over 2.5",
                odds=1.80,
                confidence=75,
                value=6.2,
                risk="medium"
            )
        ]
        
        for pred in sample_predictions:
            db.session.add(pred)
        
        # Add sample performance records
        sample_performance = [
            PerformanceRecord(
                date=datetime.utcnow() - timedelta(days=5),
                match="Liverpool vs Brentford",
                pick="1",
                odds=1.70,
                stake=1.0,
                result="won",
                profit=0.70
            ),
            PerformanceRecord(
                date=datetime.utcnow() - timedelta(days=6),
                match="AC Milan vs Udinese",
                pick="1X",
                odds=1.55,
                stake=1.0,
                result="won",
                profit=0.55
            ),
            PerformanceRecord(
                date=datetime.utcnow() - timedelta(days=7),
                match="Dortmund vs Bayern",
                pick="Over 2.5",
                odds=1.65,
                stake=1.0,
                result="won",
                profit=0.65
            )
        ]
        
        for record in sample_performance:
            db.session.add(record)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Sample data seeded successfully'
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Error seeding data: {str(e)}'
        }), 500