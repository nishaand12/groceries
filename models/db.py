from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from sqlalchemy.dialects.postgresql import ARRAY

db = SQLAlchemy()

class Store(db.Model):
    __tablename__ = 'stores'
    
    id = db.Column(db.Integer, primary_key=True)
    merchant_id = db.Column(db.String(50), nullable=False)
    merchant_name = db.Column(db.String(100), nullable=False)
    merchant_store_code = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(255), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    postal_code = db.Column(db.String(10), nullable=False)
    province = db.Column(db.String(2), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    flyers = db.relationship('Flyer', back_populates='store', lazy=True)

    def __repr__(self):
        return f'<Store {self.name}>'

    @staticmethod
    def get_by_postal_code(postal_code):
        return Store.query.filter_by(postal_code=postal_code).all()
    
    @staticmethod
    def get_by_id(store_id):
        return Store.query.get(store_id)
    
    def save(self):
        db.session.add(self)
        db.session.commit()
        return self

class Flyer(db.Model):
    __tablename__ = 'flyers'
    
    id = db.Column(db.Integer, primary_key=True)
    merchant_flyer_id = db.Column(db.String(255), unique=True, nullable=False)
    flyer_run_id = db.Column(db.String(255))
    valid_from = db.Column(db.DateTime, nullable=False)
    valid_to = db.Column(db.DateTime, nullable=False)
    available_from = db.Column(db.DateTime)
    available_to = db.Column(db.DateTime)
    locale = db.Column(db.String(10))
    pdf_url = db.Column(db.String(255))
    postal_code = db.Column(db.String(10))
    merchant_name = db.Column(db.String(255))
    merchant_logo_url = db.Column(db.String(255))
    deep_link = db.Column(db.String(255))
    flyer_type_id = db.Column(db.String(255))
    store_id = db.Column(db.Integer, db.ForeignKey('stores.id'), nullable=True)
    
    # Relationships
    store = db.relationship('Store', back_populates='flyers', lazy=True)
    items = db.relationship('FlyerItem', back_populates='flyer', lazy=True)

    def __repr__(self):
        return f'<Flyer {self.id}>'

    @staticmethod
    def get_by_merchant_id(merchant_flyer_id):
        return Flyer.query.filter_by(merchant_flyer_id=merchant_flyer_id).first()
    
    @staticmethod
    def get_by_store(store_id):
        return Flyer.query.filter_by(store_id=store_id).all()
    
    @staticmethod
    def get_current_flyers():
        current_date = datetime.utcnow()
        return Flyer.query.filter(
            Flyer.valid_from <= current_date,
            Flyer.valid_to >= current_date
        ).all()
    
    def save(self):
        db.session.add(self)
        db.session.commit()
        return self

class FlyerItem(db.Model):
    __tablename__ = 'flyer_items'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    sale_story = db.Column(db.String(255))
    sku = db.Column(db.String(100))
    description = db.Column(db.Text)
    disclaimer_text = db.Column(db.Text)
    valid_from_timestamp = db.Column(db.DateTime, nullable=False)
    valid_to_timestamp = db.Column(db.DateTime, nullable=False)
    image_url = db.Column(db.String(255))
    valid_from = db.Column(db.Date, nullable=False)
    valid_to = db.Column(db.Date, nullable=False)
    categories = db.Column(ARRAY(db.String(100)))
    pre_price_text = db.Column(db.String(50))
    price_text = db.Column(db.String(50), nullable=False)
    post_price_text = db.Column(db.String(50))
    hosted_coupon_image = db.Column(db.String(255))
    hide_brand_in_pop = db.Column(db.Boolean, default=False)
    page_destination = db.Column(db.String(255))
    item_type = db.Column(db.Integer)
    average_rating = db.Column(db.Float)
    web_commission_url = db.Column(db.String(255))
    item_web_url = db.Column(db.String(255))
    brand = db.Column(db.String(100))
    images = db.Column(ARRAY(db.String(255)))
    original_price = db.Column(db.Numeric(10, 2))
    
    # Foreign Keys
    merchant_flyer_id = db.Column(db.String(255), db.ForeignKey('flyers.merchant_flyer_id'), nullable=False)
    
    # Relationships
    flyer = db.relationship('Flyer', back_populates='items', lazy=True) 