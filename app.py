from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from mysql.connector import Error
from datetime import datetime
import hashlib
import os
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a random secret key

def create_database_and_tables():
    """Create database and all tables if they don't exist"""
    try:
        # First connect without database
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password=os.getenv('password')
        )
        cursor = conn.cursor()
        
        # Create database if not exists
        cursor.execute("CREATE DATABASE IF NOT EXISTS Social_Media")
        print("✅ Database checked/created successfully!")
        
        # Use the database
        cursor.execute("USE Social_Media")
        
        # Create users table
        cursor.execute(''' 
            CREATE TABLE IF NOT EXISTS users(
                user_id INT PRIMARY KEY AUTO_INCREMENT,
                username VARCHAR(50) NOT NULL UNIQUE,
                email VARCHAR(100) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                profile_picture VARCHAR(255) DEFAULT 'default.jpg',
                bio TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        ''')
        print("✅ Users table checked/created successfully!")
        
        # Create posts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS posts(
                post_id INT PRIMARY KEY AUTO_INCREMENT,
                user_id INT,
                caption TEXT NOT NULL,
                image_url VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
            );
        ''')
        print("✅ Posts table checked/created successfully!")
        
        # Create comments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS comments(
                comment_id INT PRIMARY KEY AUTO_INCREMENT,
                post_id INT,
                user_id INT,
                comment_text TEXT NOT NULL,
                commented_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (post_id) REFERENCES posts(post_id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
            );
        ''')
        print("✅ Comments table checked/created successfully!")
        
        # Create likes table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS likes(
                like_id INT PRIMARY KEY AUTO_INCREMENT,
                post_id INT,
                user_id INT,
                liked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (post_id) REFERENCES posts(post_id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
                UNIQUE KEY unique_like (post_id, user_id)
            );
        ''')
        print("✅ Likes table checked/created successfully!")
        
        conn.commit()
        cursor.close()
        conn.close()
        
    except Error as e:
        print(f"❌ Database error: {e}")

def get_db_connection():
    """Get database connection for each request"""
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password=os.getenv('password'),
            database="Social_Media"
        )
        return conn
    except Error as e:
        print(f"❌ Connection error: {e}")
        return None

def hash_password(password):
    """Simple password hashing"""
    return hashlib.sha256(password.encode()).hexdigest()

# Create database and tables when app starts
create_database_and_tables()

# Routes
@app.route('/')
def index():
    """Home page - show all posts with likes and comments"""
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            
            # Get all posts with user info, like count, and comment count
            cursor.execute('''
                SELECT p.*, u.username, u.profile_picture,
                       COUNT(DISTINCT l.like_id) as like_count,
                       COUNT(DISTINCT c.comment_id) as comment_count,
                       EXISTS(SELECT 1 FROM likes WHERE post_id = p.post_id AND user_id = %s) as user_liked
                FROM posts p
                JOIN users u ON p.user_id = u.user_id
                LEFT JOIN likes l ON p.post_id = l.post_id
                LEFT JOIN comments c ON p.post_id = c.post_id
                GROUP BY p.post_id
                ORDER BY p.created_at DESC
            ''', (session.get('user_id', 0),))
            
            posts = cursor.fetchall()
            
            # Get comments for each post
            for post in posts:
                cursor.execute('''
                    SELECT c.*, u.username 
                    FROM comments c 
                    JOIN users u ON c.user_id = u.user_id 
                    WHERE c.post_id = %s 
                    ORDER BY c.commented_at ASC
                ''', (post['post_id'],))
                post['comments'] = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            return render_template('index.html', posts=posts, session=session)
        except Error as e:
            return f"Error: {e}"
    else:
        return "Database connection failed"

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        if password != confirm_password:
            flash("Passwords don't match!", "error")
            return render_template('register.html')
        
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor()
                hashed_password = hash_password(password)
                cursor.execute(
                    "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                    (username, email, hashed_password)
                )
                conn.commit()
                cursor.close()
                conn.close()
                flash("Registration successful! Please login.", "success")
                return redirect(url_for('login'))
            except Error as e:
                if "Duplicate entry" in str(e):
                    flash("Username or email already exists!", "error")
                else:
                    flash(f"Error: {e}", "error")
        else:
            flash("Database connection failed", "error")
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        conn = get_db_connection()
        if conn:
            try:
                cursor = conn.cursor(dictionary=True)
                hashed_password = hash_password(password)
                cursor.execute(
                    "SELECT * FROM users WHERE email = %s AND password = %s",
                    (email, hashed_password)
                )
                user = cursor.fetchone()
                cursor.close()
                conn.close()
                
                if user:
                    session['user_id'] = user['user_id']
                    session['username'] = user['username']
                    session['email'] = user['email']
                    flash("Login successful!", "success")
                    return redirect(url_for('index'))
                else:
                    flash("Invalid email or password!", "error")
            except Error as e:
                flash(f"Error: {e}", "error")
        else:
            flash("Database connection failed", "error")
    
    return render_template('login.html')

@app.route('/create_post', methods=['POST'])
def create_post():
    """Create a new post"""
    if 'user_id' not in session:
        flash("Please login to create posts", "error")
        return redirect(url_for('login'))
    
    caption = request.form['caption']
    image_url = request.form.get('image_url', '')
    
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO posts (user_id, caption, image_url) VALUES (%s, %s, %s)",
                (session['user_id'], caption, image_url)
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Post created successfully!", "success")
        except Error as e:
            flash(f"Error: {e}", "error")
    else:
        flash("Database connection failed", "error")
    
    return redirect(url_for('index'))

@app.route('/like_post/<int:post_id>')
def like_post(post_id):
    """Like or unlike a post"""
    if 'user_id' not in session:
        flash("Please login to like posts", "error")
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            
            # Check if already liked
            cursor.execute(
                "SELECT * FROM likes WHERE post_id = %s AND user_id = %s",
                (post_id, session['user_id'])
            )
            existing_like = cursor.fetchone()
            
            if existing_like:
                # Unlike
                cursor.execute(
                    "DELETE FROM likes WHERE post_id = %s AND user_id = %s",
                    (post_id, session['user_id'])
                )
                flash("Post unliked!", "info")
            else:
                # Like
                cursor.execute(
                    "INSERT INTO likes (post_id, user_id) VALUES (%s, %s)",
                    (post_id, session['user_id'])
                )
                flash("Post liked!", "success")
            
            conn.commit()
            cursor.close()
            conn.close()
        except Error as e:
            flash(f"Error: {e}", "error")
    else:
        flash("Database connection failed", "error")
    
    return redirect(url_for('index'))

@app.route('/add_comment/<int:post_id>', methods=['POST'])
def add_comment(post_id):
    """Add comment to a post"""
    if 'user_id' not in session:
        flash("Please login to comment", "error")
        return redirect(url_for('login'))
    
    comment_text = request.form['comment_text']
    
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO comments (post_id, user_id, comment_text) VALUES (%s, %s, %s)",
                (post_id, session['user_id'], comment_text)
            )
            conn.commit()
            cursor.close()
            conn.close()
            flash("Comment added successfully!", "success")
        except Error as e:
            flash(f"Error: {e}", "error")
    else:
        flash("Database connection failed", "error")
    
    return redirect(url_for('index'))

@app.route('/delete_post/<int:post_id>')
def delete_post(post_id):
    """Delete a post (only by owner)"""
    if 'user_id' not in session:
        flash("Please login to delete posts", "error")
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            
            # Check if user owns the post
            cursor.execute(
                "SELECT user_id FROM posts WHERE post_id = %s",
                (post_id,)
            )
            post = cursor.fetchone()
            
            if post and post[0] == session['user_id']:
                cursor.execute("DELETE FROM posts WHERE post_id = %s", (post_id,))
                conn.commit()
                flash("Post deleted successfully!", "success")
            else:
                flash("You can only delete your own posts!", "error")
            
            cursor.close()
            conn.close()
        except Error as e:
            flash(f"Error: {e}", "error")
    else:
        flash("Database connection failed", "error")
    
    return redirect(url_for('index'))

@app.route('/profile')
def profile():
    """User profile page"""
    if 'user_id' not in session:
        flash("Please login to view profile", "error")
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            
            # Get user info
            cursor.execute(
                "SELECT * FROM users WHERE user_id = %s",
                (session['user_id'],)
            )
            user = cursor.fetchone()
            
            # Get user's posts with like and comment counts
            cursor.execute('''
                SELECT p.*, 
                       COUNT(DISTINCT l.like_id) as like_count,
                       COUNT(DISTINCT c.comment_id) as comment_count
                FROM posts p
                LEFT JOIN likes l ON p.post_id = l.post_id
                LEFT JOIN comments c ON p.post_id = c.post_id
                WHERE p.user_id = %s
                GROUP BY p.post_id
                ORDER BY p.created_at DESC
            ''', (session['user_id'],))
            
            user_posts = cursor.fetchall()
            
            cursor.close()
            conn.close()
            
            return render_template('profile.html', user=user, posts=user_posts)
        except Error as e:
            flash(f"Error: {e}", "error")
    else:
        flash("Database connection failed", "error")
    
    return redirect(url_for('index'))

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash("Logged out successfully!", "success")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)