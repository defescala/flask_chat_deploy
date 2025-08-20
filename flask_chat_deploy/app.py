import os
from flask import Flask, render_template, session, request, redirect, url_for
from flask_socketio import SocketIO, send, join_room, leave_room
import random, string

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, template_folder=os.path.join(BASE_DIR, 'templates'))
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'supersecretkey')
socketio = SocketIO(app)

rooms = {}

@app.route('/', methods=['GET', 'POST'])
def home():
    session.clear()
    if request.method == 'POST':
        name = request.form.get('name')
        room = request.form.get('room') or ''.join(random.choices(string.ascii_uppercase, k=6))
        session['name'] = name
        session['room'] = room
        if room not in rooms:
            rooms[room] = {'messages': []}
        return redirect(url_for('chat'))
    return render_template('home.html')

@app.route('/chat')
def chat():
    name = session.get('name')
    room = session.get('room')
    if not name or not room or room not in rooms:
        return redirect(url_for('home'))
    messages = rooms[room]['messages']
    return render_template('chat.html', name=name, room=room, messages=messages)

@socketio.on('connect')
def on_connect():
    name = session.get('name')
    room = session.get('room')
    if not name or not room:
        return
    join_room(room)
    send({'sender': '', 'message': f'{name} joined.'}, room=room)

@socketio.on('message')
def on_message(data):
    name = session.get('name')
    room = session.get('room')
    if not name or not room or not data.get('message'):
        return
    msg = {'sender': name, 'message': data['message']}
    rooms[room]['messages'].append(msg)
    send(msg, room=room)

@socketio.on('disconnect')
def on_disconnect():
    name = session.get('name')
    room = session.get('room')
    if not name or not room:
        return
    leave_room(room)
    send({'sender': '', 'message': f'{name} left.'}, room=room)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    socketio.run(app, host='0.0.0.0', port=port)
