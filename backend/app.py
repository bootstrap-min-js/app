from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import hashlib
import re

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///subscriptions.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database Model
class Subscription(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mac_address = db.Column(db.String(17), unique=True, nullable=False)
    start_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    end_date = db.Column(db.DateTime, nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'mac_address': self.mac_address,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

# Helper function to validate MAC address
def validate_mac_address(mac):
    mac_pattern = r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$'
    return bool(re.match(mac_pattern, mac))

# Initialize database
with app.app_context():
    db.create_all()

# Routes

@app.route('/api/subscription', methods=['POST'])
def create_subscription():
    """Create a new subscription"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    mac_address = data.get('mac_address')
    duration_days = data.get('duration_days', 30)
    
    if not mac_address:
        return jsonify({'error': 'MAC address is required'}), 400
    
    if not validate_mac_address(mac_address):
        return jsonify({'error': 'Invalid MAC address format'}), 400
    
    # Check if subscription already exists
    existing = Subscription.query.filter_by(mac_address=mac_address).first()
    if existing:
        return jsonify({'error': 'Subscription already exists for this MAC address'}), 409
    
    start_date = datetime.utcnow()
    end_date = start_date + timedelta(days=duration_days)
    
    subscription = Subscription(
        mac_address=mac_address.upper(),
        start_date=start_date,
        end_date=end_date
    )
    
    db.session.add(subscription)
    db.session.commit()
    
    return jsonify({
        'message': 'Subscription created successfully',
        'subscription': subscription.to_dict()
    }), 201

@app.route('/api/subscription/<mac_address>', methods=['GET'])
def get_subscription(mac_address):
    """Get subscription details by MAC address"""
    if not validate_mac_address(mac_address):
        return jsonify({'error': 'Invalid MAC address format'}), 400
    
    subscription = Subscription.query.filter_by(mac_address=mac_address.upper()).first()
    
    if not subscription:
        return jsonify({'error': 'Subscription not found'}), 404
    
    # Check if subscription is expired
    if datetime.utcnow() > subscription.end_date:
        subscription.is_active = False
        db.session.commit()
    
    return jsonify({'subscription': subscription.to_dict()}), 200

@app.route('/api/subscription/<mac_address>', methods=['PUT'])
def update_subscription(mac_address):
    """Update subscription duration"""
    if not validate_mac_address(mac_address):
        return jsonify({'error': 'Invalid MAC address format'}), 400
    
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    subscription = Subscription.query.filter_by(mac_address=mac_address.upper()).first()
    
    if not subscription:
        return jsonify({'error': 'Subscription not found'}), 404
    
    duration_days = data.get('duration_days')
    if duration_days:
        # Extend from current end date or now if expired
        base_date = max(subscription.end_date, datetime.utcnow())
        subscription.end_date = base_date + timedelta(days=duration_days)
        subscription.is_active = True
        subscription.updated_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'message': 'Subscription updated successfully',
        'subscription': subscription.to_dict()
    }), 200

@app.route('/api/subscription/<mac_address>', methods=['DELETE'])
def delete_subscription(mac_address):
    """Delete a subscription"""
    if not validate_mac_address(mac_address):
        return jsonify({'error': 'Invalid MAC address format'}), 400
    
    subscription = Subscription.query.filter_by(mac_address=mac_address.upper()).first()
    
    if not subscription:
        return jsonify({'error': 'Subscription not found'}), 404
    
    db.session.delete(subscription)
    db.session.commit()
    
    return jsonify({'message': 'Subscription deleted successfully'}), 200

@app.route('/api/subscription/<mac_address>/verify', methods=['GET'])
def verify_subscription(mac_address):
    """Verify if a subscription is active"""
    if not validate_mac_address(mac_address):
        return jsonify({'error': 'Invalid MAC address format'}), 400
    
    subscription = Subscription.query.filter_by(mac_address=mac_address.upper()).first()
    
    if not subscription:
        return jsonify({
            'is_valid': False,
            'message': 'No subscription found'
        }), 200
    
    if datetime.utcnow() > subscription.end_date:
        subscription.is_active = False
        db.session.commit()
        return jsonify({
            'is_valid': False,
            'message': 'Subscription expired',
            'expired_date': subscription.end_date.isoformat()
        }), 200
    
    if not subscription.is_active:
        return jsonify({
            'is_valid': False,
            'message': 'Subscription is deactivated'
        }), 200
    
    days_remaining = (subscription.end_date - datetime.utcnow()).days
    
    return jsonify({
        'is_valid': True,
        'message': 'Subscription is active',
        'days_remaining': days_remaining,
        'end_date': subscription.end_date.isoformat()
    }), 200

@app.route('/api/subscriptions', methods=['GET'])
def list_subscriptions():
    """List all subscriptions"""
    subscriptions = Subscription.query.all()
    return jsonify({
        'subscriptions': [s.to_dict() for s in subscriptions],
        'total': len(subscriptions)
    }), 200

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
