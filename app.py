from flask import Flask, render_template, request, redirect, url_for, flash
from pymongo import MongoClient
from bson.objectid import ObjectId
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "dev-secret"  # Change in production

# -------------------------
# MongoDB Connection (must be before routes)
# -------------------------
MONGO_URI = "mongodb+srv://RamyaSri:thangameh@ramyasri0529.jahyrbn.mongodb.net/"
client = MongoClient(MONGO_URI)

db = client["lost_found"]
items_coll = db["items"]  # ✅ This is defined globally

# -------------------------
# Categories
# -------------------------
CATEGORIES = ["Electronics", "Documents", "Clothing", "Pets", "Accessories", "Others"]

# -------------------------
# Routes
# -------------------------
@app.route("/")
def index():
    category = request.args.get("category", "")
    status = request.args.get("status", "")
    query = {}
    if category:
        query["category"] = category
    if status:
        query["status"] = status

    items = list(items_coll.find(query).sort("created_at", -1))
    return render_template("index.html", items=items, categories=CATEGORIES,
                           selected_category=category, selected_status=status)

@app.route("/add", methods=["GET", "POST"])
def add_item():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "Others")
        status = request.form.get("status", "Lost")
        contact = request.form.get("contact", "").strip()

        if not title or not description or not contact:
            flash("Title, description, and contact information are required.", "danger")
            return redirect(url_for("add_item"))

        doc = {
            "title": title,
            "description": description,
            "category": category,
            "status": status,
            "contact": contact,
            "created_at": datetime.utcnow()
        }
        items_coll.insert_one(doc)
        flash("Item posted successfully.", "success")
        return redirect(url_for("index"))

    return render_template("add_edit.html", action="Add", categories=CATEGORIES, item=None)

@app.route("/edit/<item_id>", methods=["GET", "POST"])
def edit_item(item_id):
    item = items_coll.find_one({"_id": ObjectId(item_id)})
    if not item:
        flash("Item not found.", "danger")
        return redirect(url_for("index"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category = request.form.get("category", "Others")
        status = request.form.get("status", "Lost")
        contact = request.form.get("contact", "").strip()

        if not title or not description or not contact:
            flash("Title, description, and contact information are required.", "danger")
            return redirect(url_for("edit_item", item_id=item_id))

        update_doc = {
            "title": title,
            "description": description,
            "category": category,
            "status": status,
            "contact": contact
        }
        items_coll.update_one({"_id": ObjectId(item_id)}, {"$set": update_doc})
        flash("Item updated successfully.", "success")
        return redirect(url_for("index"))

    return render_template("add_edit.html", action="Edit", item=item, categories=CATEGORIES)

@app.route("/delete/<item_id>", methods=["POST"])
def delete_item(item_id):
    items_coll.delete_one({"_id": ObjectId(item_id)})
    flash("Item deleted.", "info")
    return redirect(url_for("index"))

@app.route("/search", methods=["GET", "POST"])
def search():
    results = []
    keyword = ""
    if request.method == "POST":
        keyword = request.form.get("keyword", "").strip()
        if keyword:
            regex = {"$regex": keyword, "$options": "i"}
            results = list(items_coll.find({"$or": [{"title": regex}, {"description": regex}]}).sort("created_at", -1))
        else:
            flash("Enter a keyword to search.", "warning")

    return render_template("search.html", results=results, keyword=keyword)

if __name__ == "__main__":
    app.run(debug=True)
