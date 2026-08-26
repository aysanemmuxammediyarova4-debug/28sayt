from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = 'event_booking_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modellar
class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(50), nullable=False)        # Konsert, Konferensiya, Sport, Teatr
    location = db.Column(db.String(150), nullable=False)      # O'tkaziladigan joy
    date = db.Column(db.String(50), nullable=False)          # Masalan: 2026-09-15 18:00
    price = db.Column(db.Float, nullable=False)              # Chipta narxi (so'm)
    available_tickets = db.Column(db.Integer, nullable=False)# Bo'sh chiptalar soni
    image_url = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text, nullable=False)
    bookings = db.relationship('Booking', backref='event', lazy=True, cascade="all, delete")

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('event.id'), nullable=False)
    customer_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    ticket_count = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Float, nullable=False)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    category = request.args.get('category')
    search = request.args.get('search')
    
    query = Event.query
    if category:
        query = query.filter_by(category=category)
    if search:
        query = query.filter(Event.title.contains(search) | Event.location.contains(search))
        
    events = query.order_by(Event.id.desc()).all()
    return render_template('index.html', events=events, selected_category=category, search=search)

@app.route('/event/<int:event_id>', methods=['GET', 'POST'])
def event_detail(event_id):
    event = Event.query.get_or_404(event_id)
    
    if request.method == 'POST':
        customer_name = request.form['customer_name']
        phone = request.form['phone']
        ticket_count = int(request.form['ticket_count'])
        
        if ticket_count > event.available_tickets:
            flash("Kechirasiz, yetarli miqdorda chipta qolmagan!")
            return redirect(url_for('event_detail', event_id=event.id))
            
        total_price = ticket_count * event.price
        
        # Bron yaratish va mavjud chiptalarni kamaytirish
        booking = Booking(
            event_id=event.id,
            customer_name=customer_name,
            phone=phone,
            ticket_count=ticket_count,
            total_price=total_price
        )
        event.available_tickets -= ticket_count
        
        db.session.add(booking)
        db.session.commit()
        return render_template('event_detail.html', event=event, success=True, booking=booking)
        
    return render_template('event_detail.html', event=event)

@app.route('/add', methods=['GET', 'POST'])
def add_event():
    if request.method == 'POST':
        title = request.form['title']
        category = request.form['category']
        location = request.form['location']
        date = request.form['date']
        price = float(request.form['price'])
        available_tickets = int(request.form['available_tickets'])
        image_url = request.form['image_url']
        description = request.form['description']

        new_event = Event(
            title=title, category=category, location=location,
            date=date, price=price, available_tickets=available_tickets,
            image_url=image_url, description=description
        )
        db.session.add(new_event)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('add_event.html')

if __name__ == '__main__':
    app.run(debug=True)