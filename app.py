from flask import Flask, render_template, request, redirect, flash, url_for
from pymongo import MongoClient
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "your-secret-key-here")  # Required for flash messages

# Local MongoDB connection
MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017/")
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)  # 5 second timeout
    # Test connection
    client.admin.command('ping')
    print("✅ Connected to MongoDB locally!")
    db = client["portfolio"]
    collection = db["messages"]
except Exception as e:
    print(f"❌ MongoDB connection error: {e}")
    print("⚠️  Make sure MongoDB is running locally (mongod)")
    client = None
    db = None
    collection = None

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        try:
            if collection is None:
                flash("Database connection error. Please try again later.", "error")
                return redirect(url_for('contact'))
            
            data = {
                "name": request.form["name"],
                "email": request.form["email"],
                "message": request.form["message"],
                "timestamp": datetime.now()
            }
            collection.insert_one(data)
            flash("Your message has been sent successfully!", "success")
            return redirect(url_for('home'))
        except Exception as e:
            print(f"Error saving message: {e}")
            flash("An error occurred. Please try again.", "error")
            return redirect(url_for('contact'))
    return render_template("contact.html")

@app.route("/test-db")
def test_db():
    """Optional route to test database connection"""
    if collection is not None:
        try:
            count = collection.count_documents({})
            return f"✅ MongoDB connected! Total messages: {count}"
        except:
            return "❌ MongoDB connected but cannot access collection"
    return "❌ MongoDB not connected"

if __name__ == "__main__":
    # Get port from environment variable or default to 5000
    port = int(os.environ.get("PORT", 5000))
    # Run the app on all available IP addresses (0.0.0.0) and specified port
    print(f"🚀 Starting Flask app on port {port}...")
    print(f"📡 MongoDB: {MONGO_URI}")
    app.run(host="0.0.0.0", port=port, debug=True)