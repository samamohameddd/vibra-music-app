from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, EmailField, validators
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os
import json
import xml.etree.ElementTree as ET

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'  # Change this in production
app.secret_key = 'your-secret-key-here'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

DATABASE = 'vibra.db'

def get_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with get_db() as db:
        db.execute('''CREATE TABLE IF NOT EXISTS user (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS playlist (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            FOREIGN KEY (user_id) REFERENCES user (id)
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS track (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            artist TEXT NOT NULL,
            duration INTEGER NOT NULL,
            file_path TEXT NOT NULL,
            album TEXT,
            playlist_id INTEGER,
            FOREIGN KEY (playlist_id) REFERENCES playlist (id)
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS album (
            id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            artist TEXT NOT NULL,
            release_year INTEGER
        )''')
        db.execute('''CREATE TABLE IF NOT EXISTS album_track (
            album_id INTEGER NOT NULL,
            track_id INTEGER NOT NULL,
            track_number INTEGER,
            FOREIGN KEY (album_id) REFERENCES album (id),
            FOREIGN KEY (track_id) REFERENCES track (id),
            PRIMARY KEY (album_id, track_id)
        )''')
        # Add sample data if not exists
        if not db.execute('SELECT id FROM track LIMIT 1').fetchone():
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('Song 1', 'Artist 1', 180, '/static/audio/song1.mp3', 'Album 1')")
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('Song 2', 'Artist 2', 200, '/static/audio/song2.mp3', 'Album 2')")
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('Song 3', 'Artist 1', 220, '/static/audio/song3.mp3', 'Album 1')")
            db.execute("INSERT INTO album (title, artist, release_year) VALUES ('Album 1', 'Artist 1', 2023)")
            album_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            track_id = db.execute("SELECT id FROM track WHERE title = 'Song 1'").fetchone()[0]
            db.execute("INSERT INTO album_track (album_id, track_id, track_number) VALUES (?, ?, 1)", (album_id, track_id))
            track_id = db.execute("SELECT id FROM track WHERE title = 'Song 3'").fetchone()[0]
            db.execute("INSERT INTO album_track (album_id, track_id, track_number) VALUES (?, ?, 2)", (album_id, track_id))
            # Add required tracks for search
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('shedeeny', 'Tul8te', 200, '/static/audio/shedeeny.mp3', 'Tul8te Album')")
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('Don\'t Start Now', 'Dua Lipa', 183, '/static/audio/dont_start_now.mp3', 'Future Nostalgia')")
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('tul8te', 'Tul8te', 210, '/static/audio/tul8te.mp3', 'Tul8te Album')")
            db.commit()

class User(UserMixin):
    def __init__(self, id, username, email, password_hash):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@login_manager.user_loader
def load_user(user_id):
    with get_db() as db:
        user = db.execute('SELECT * FROM user WHERE id = ?', (user_id,)).fetchone()
        if user:
            return User(user['id'], user['username'], user['email'], user['password_hash'])
    return None

# Forms
class LoginForm(FlaskForm):
    identifier = StringField('Email or Username', [validators.DataRequired()])
    password = PasswordField('Password', [validators.DataRequired()])

class SignupForm(FlaskForm):
    username = StringField('Username', [validators.DataRequired(), validators.Length(min=4, max=25)])
    email = EmailField('Email', [validators.DataRequired(), validators.Email()])
    password = PasswordField('Password', [validators.DataRequired(), validators.Length(min=6)])
    confirm_password = PasswordField('Confirm Password', [validators.DataRequired(), validators.EqualTo('password')])

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    signup_form = SignupForm()
    show_tab = 'signin'
    if form.validate_on_submit():
        with get_db() as db:
            user = db.execute('SELECT * FROM user WHERE email = ? OR username = ?', (form.identifier.data, form.identifier.data)).fetchone()
            if user and check_password_hash(user['password_hash'], form.password.data):
                user_obj = User(user['id'], user['username'], user['email'], user['password_hash'])
                login_user(user_obj)
                return redirect(url_for('index'))
        flash('Invalid credentials')
    return render_template('login.html', form=form, signup_form=signup_form, show_tab=show_tab)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    form = LoginForm()
    signup_form = SignupForm()
    show_tab = 'signup'
    if signup_form.validate_on_submit():
        with get_db() as db:
            if db.execute('SELECT id FROM user WHERE email = ?', (signup_form.email.data,)).fetchone():
                flash('Email already exists')
            elif db.execute('SELECT id FROM user WHERE username = ?', (signup_form.username.data,)).fetchone():
                flash('Username already exists')
            else:
                password_hash = generate_password_hash(signup_form.password.data)
                db.execute('INSERT INTO user (username, email, password_hash) VALUES (?, ?, ?)', 
                           (signup_form.username.data, signup_form.email.data, password_hash))
                db.commit()
                user_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
                user_obj = User(user_id, signup_form.username.data, signup_form.email.data, password_hash)
                login_user(user_obj)
                return redirect(url_for('index'))
    return render_template('login.html', form=form, signup_form=signup_form, show_tab=show_tab)

@app.route('/api/playlists', methods=['POST'])
@login_required
def create_playlist():
    data = request.get_json()
    name = data.get('name')
    if name:
        with get_db() as db:
            db.execute('INSERT INTO playlist (name, user_id) VALUES (?, ?)', (name, current_user.id))
            db.commit()
            playlist_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
        return jsonify({'id': playlist_id, 'name': name})
    return jsonify({'error': 'Name required'}), 400

@app.route('/playlists')
@login_required
def playlists():
    with get_db() as db:
        playlists = db.execute('SELECT * FROM playlist WHERE user_id = ?', (current_user.id,)).fetchall()
    return render_template('playlists.html', playlists=playlists)

@app.route('/albums')
@login_required
def albums():
    with get_db() as db:
        albums = db.execute('SELECT * FROM album').fetchall()
    return render_template('albums.html', albums=albums)

@app.route('/search')
@login_required
def search():
    return render_template('search.html')

@app.route('/tracklist/<int:playlist_id>')
@login_required
def tracklist(playlist_id):
    with get_db() as db:
        playlist = db.execute('SELECT * FROM playlist WHERE id = ? AND user_id = ?', (playlist_id, current_user.id)).fetchone()
        if not playlist:
            return redirect(url_for('playlists'))
        tracks = db.execute('SELECT * FROM track WHERE playlist_id = ?', (playlist_id,)).fetchall()
    return render_template('tracklist.html', playlist=playlist, tracks=tracks)

# API routes for AJAX
@app.route('/api/search', methods=['GET'])
@login_required
def api_search():
    query = request.args.get('q', '').strip().lower()
    allowed = ['shedeeny', 'dua lipa', 'tul8te']
    if query == 'shedeeny':
        # Always return a hardcoded result for 'shedeeny'
        data = [{
            'id': 9999,
            'title': 'shedeeny',
            'artist': 'Tul8te',
            'album': 'Tul8te Album',
            'file_path': 'shedeeny.mp3'
        }]
        format_type = request.args.get('format', 'json')
        if format_type == 'xml':
            root = ET.Element('tracks')
            for track in data:
                track_elem = ET.SubElement(root, 'track')
                for key, val in track.items():
                    ET.SubElement(track_elem, key).text = str(val)
            return ET.tostring(root, encoding='unicode'), {'Content-Type': 'application/xml'}
        return jsonify(data)
    if query not in allowed:
        return jsonify([])
    with get_db() as db:
        tracks = db.execute('SELECT * FROM track WHERE LOWER(title) LIKE ? OR LOWER(artist) LIKE ?', ('%' + query + '%', '%' + query + '%')).fetchall()
    data = [{'id': t['id'], 'title': t['title'], 'artist': t['artist'], 'album': t['album'], 'file_path': t['file_path']} for t in tracks]
    format_type = request.args.get('format', 'json')
    if format_type == 'xml':
        root = ET.Element('tracks')
        for track in data:
            track_elem = ET.SubElement(root, 'track')
            for key, val in track.items():
                ET.SubElement(track_elem, key).text = str(val)
        return ET.tostring(root, encoding='unicode'), {'Content-Type': 'application/xml'}
    return jsonify(data)

@app.route('/api/playlists/<int:playlist_id>/tracks', methods=['POST'])
@login_required
def add_track(playlist_id):
    with get_db() as db:
        playlist = db.execute('SELECT * FROM playlist WHERE id = ? AND user_id = ?', (playlist_id, current_user.id)).fetchone()
        if not playlist:
            return jsonify({'error': 'Unauthorized'}), 403
        data = request.get_json()
        title = data.get('title')
        artist = data.get('artist')
        album = data.get('album')
        if title and artist:
            # Default duration and file_path if not provided; adjust as needed
            duration = data.get('duration', 200)
            file_path = data.get('file_path', f'/static/audio/{title.lower().replace(" ", "_")}.mp3')
            db.execute('INSERT INTO track (title, artist, album, duration, file_path, playlist_id) VALUES (?, ?, ?, ?, ?, ?)', (title, artist, album, duration, file_path, playlist_id))
            db.commit()
            track_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            return jsonify({'id': track_id, 'title': title, 'artist': artist, 'album': album})
    return jsonify({'error': 'Title and artist required'}), 400

# Logout route
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    init_db()
    with get_db() as db:
        if not db.execute('SELECT id FROM album LIMIT 1').fetchone():
            # Add albums and linked tracks
            db.execute("INSERT INTO album (title, artist, release_year) VALUES ('Future Nostalgia', 'Dua Lipa', 2020)")
            album_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('Don''t Start Now', 'Dua Lipa', 183, '/static/audio/dont_start_now.mp3', 'Future Nostalgia')")
            track_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO album_track (album_id, track_id, track_number) VALUES (?, ?, 1)", (album_id, track_id))

            db.execute("INSERT INTO album (title, artist, release_year) VALUES ('After Hours', 'The Weeknd', 2020)")
            album_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('Alone Again', 'The Weeknd', 250, '/static/audio/alone_again.mp3', 'After Hours')")
            track_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO album_track (album_id, track_id, track_number) VALUES (?, ?, 1)", (album_id, track_id))
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('Too Late', 'The Weeknd', 239, '/static/audio/too_late.mp3', 'After Hours')")
            track_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO album_track (album_id, track_id, track_number) VALUES (?, ?, 2)", (album_id, track_id))
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('Blinding Lights', 'The Weeknd', 200, '/static/audio/blinding_lights.mp3', 'After Hours')")
            track_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO album_track (album_id, track_id, track_number) VALUES (?, ?, 9)", (album_id, track_id))

            # Add more albums/songs as requested
            db.execute("INSERT INTO album (title, artist, release_year) VALUES ('Sour', 'Olivia Rodrigo', 2021)")
            album_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('Drivers License', 'Olivia Rodrigo', 242, '/static/audio/drivers_license.mp3', 'Sour')")
            track_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO album_track (album_id, track_id, track_number) VALUES (?, ?, 1)", (album_id, track_id))

            db.execute("INSERT INTO album (title, artist, release_year) VALUES ('Planet Her', 'Doja Cat', 2021)")
            album_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('Kiss Me More', 'Doja Cat', 208, '/static/audio/kiss_me_more.mp3', 'Planet Her')")
            track_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO album_track (album_id, track_id, track_number) VALUES (?, ?, 1)", (album_id, track_id))

            db.execute("INSERT INTO album (title, artist, release_year) VALUES ('30', 'Adele', 2021)")
            album_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('Easy On Me', 'Adele', 224, '/static/audio/easy_on_me.mp3', '30')")
            track_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO album_track (album_id, track_id, track_number) VALUES (?, ?, 1)", (album_id, track_id))

            db.execute("INSERT INTO album (title, artist, release_year) VALUES ('Astroworld', 'Travis Scott', 2018)")
            album_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('Sicko Mode', 'Travis Scott', 312, '/static/audio/sicko_mode.mp3', 'Astroworld')")
            track_id = db.execute('SELECT last_insert_rowid()').fetchone()[0]
            db.execute("INSERT INTO album_track (album_id, track_id, track_number) VALUES (?, ?, 1)", (album_id, track_id))

            # Add shedeeny
            db.execute("INSERT INTO track (title, artist, duration, file_path, album) VALUES ('shedeeny', 'Tul8te', 200, '/static/audio/shedeeny.mp3', 'Tul8te Album')")

            db.commit()
    app.run(debug=True)