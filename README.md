# SocialMedia - Flask Social Networking Application

A lightweight social media platform built with Flask and MySQL, featuring user authentication, post creation, likes, and comments.

## 🌟 Features

- **User Authentication**
  - User registration with email and password
  - Secure login system with session management
  - Password hashing using SHA-256

- **Post Management**
  - Create posts with captions and optional images
  - View all posts from all users in a feed
  - Delete your own posts
  - View posts with timestamps

- **Engagement Features**
  - **Likes**: Like/unlike posts from other users
  - **Comments**: Add comments to posts and view all comments
  - **Interaction Metrics**: Track likes and comment counts on each post

- **User Profile**
  - View user profile with username, email, and bio
  - See all your posts in one place
  - View member since date
  - Post statistics (count of posts)

- **Responsive Design**
  - Bootstrap 5 styling for mobile-friendly UI
  - Clean and intuitive user interface
  - Dark navigation bar with easy navigation

## 🛠️ Technology Stack

- **Backend**: Flask (Python web framework)
- **Database**: MySQL
- **Frontend**: HTML, Jinja2 templating, Bootstrap 5
- **Authentication**: Session-based with SHA-256 password hashing

## 📋 Requirements

- Python 3.7+
- MySQL Server
- Flask
- mysql-connector-python

## 🚀 Installation

### 1. Clone or download the project
```bash
cd DBMS
```

### 2. Install dependencies
```bash
pip install flask mysql-connector-python
```

### 3. Setup MySQL Database
- Ensure MySQL Server is running on `localhost`
- Default credentials in the app are:
  - User: `root`
  - Password: `Chintu-2005`
  
⚠️ **Important**: Update these credentials in `app.py` before production use!

### 4. Run the application
```bash
python app.py
```

The app will automatically create the database and tables on first run.

### 5. Access the application
Open your browser and navigate to:
```
http://localhost:5000
```

## 📁 Project Structure

```
DBMS/
├── app.py                 # Main Flask application
├── README.md             # This file
└── templates/
    ├── base.html         # Base template with navbar
    ├── index.html        # Home feed page
    ├── login.html        # Login page
    ├── register.html     # Registration page
    └── profile.html      # User profile page
```

## 🗄️ Database Schema

### Users Table
- `user_id`: Primary key (auto-increment)
- `username`: Unique username
- `email`: Unique email address
- `password`: Hashed password
- `profile_picture`: User profile picture URL
- `bio`: User biography
- `created_at`: Account creation timestamp

### Posts Table
- `post_id`: Primary key (auto-increment)
- `user_id`: Foreign key to users table
- `caption`: Post content
- `image_url`: Optional image URL
- `created_at`: Post creation timestamp

### Comments Table
- `comment_id`: Primary key (auto-increment)
- `post_id`: Foreign key to posts table
- `user_id`: Foreign key to users table
- `comment_text`: Comment content
- `commented_at`: Comment timestamp

### Likes Table
- `like_id`: Primary key (auto-increment)
- `post_id`: Foreign key to posts table
- `user_id`: Foreign key to users table
- `liked_at`: Like timestamp
- Unique constraint on (post_id, user_id) to prevent duplicate likes

## 🔐 Security Notes

⚠️ **Important Security Considerations**:

1. **Change the secret key** in `app.py`:
   ```python
   app.secret_key = 'your_secret_key_here'  # Change this!
   ```

2. **Update database credentials** before deploying:
   - Update `host`, `user`, and `password` in `get_db_connection()` and `create_database_and_tables()`

3. **Use environment variables** for sensitive data (recommended for production)

4. **Enable HTTPS** in production

5. **Implement stronger password hashing** (bcrypt recommended over SHA-256)

## 📝 Usage Guide

### Register a New Account
1. Click "Register" in the navigation bar
2. Enter username, email, and password
3. Confirm your password
4. Click "Register"

### Login
1. Click "Login" in the navigation bar
2. Enter your email and password
3. Click "Login"

### Create a Post
1. On the home page, fill in the "Create a Post" form
2. Enter your caption
3. (Optional) Add an image URL
4. Click "Post"

### Like a Post
- Click the ❤️ heart icon on any post to like/unlike it
- Like count updates in real-time

### Comment on a Post
1. Scroll to the Comments section
2. Enter your comment text
3. Click "Post"
4. Your comment appears immediately

### View Your Profile
- Click "Profile" in the navigation bar
- See all your posts and profile information

### Logout
- Click "Logout" in the navigation bar

## 🐛 Troubleshooting

### Database Connection Error
- Ensure MySQL Server is running
- Check your username and password in `app.py`
- Verify MySQL is listening on `localhost:3306`

### Port Already in Use
- Flask runs on port 5000 by default
- Change the port: `app.run(debug=True, port=5001)`

### Import Errors
- Reinstall dependencies: `pip install -r requirements.txt`

## 📈 Future Enhancements

- Follow/unfollow users
- Search functionality
- Direct messaging
- User notifications
- Post editing capability
- Profile picture upload
- User recommendations
- Trending posts/hashtags
- Email verification
- Password reset functionality

## 📄 License

This project is open source and available under the MIT License.


