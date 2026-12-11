from flask import Flask, request, jsonify, render_template
import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime
import os

app = Flask(__name__)

# ==================================================
# FIREBASE / FIRESTORE
# ==================================================

SERVICE_ACCOUNT_FILE = "serviceAccountKey.json"

if not firebase_admin._apps:

    if not os.path.exists(SERVICE_ACCOUNT_FILE):
        raise FileNotFoundError(
            "serviceAccountKey.json not found. "
            "Put it inside the project folder."
        )

    cred = credentials.Certificate(
        SERVICE_ACCOUNT_FILE
    )

    firebase_admin.initialize_app(cred)

db = firestore.client()


# ==================================================
# PAGES
# ==================================================

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register")
def register_page():
    return render_template("register.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/profile")
def profile():
    return render_template("profile.html")


@app.route("/safeher")
def safeher():
    return render_template("safeher.html")


@app.route("/bloodconnect")
def bloodconnect():
    return render_template("bloodconnect.html")


# ==================================================
# REGISTER
# ==================================================

@app.route("/api/register", methods=["POST"])
def register_user():

    try:

        data = request.get_json(silent=True) or {}

        name = data.get("name", "").strip()
        age = data.get("age", "").strip()
        gender = data.get("gender", "").strip()
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")
        phone = data.get("phone", "").strip()
        blood = data.get("blood", "").strip().upper()
        address = data.get("address", "").strip()
        emergency = data.get("emergency", "").strip()

        # Validation

        if not name or not email or not phone or not password:

            return jsonify({
                "success": False,
                "message": "Please fill all required fields."
            }), 400

        if len(password) < 6:

            return jsonify({
                "success": False,
                "message": "Password must contain at least 6 characters."
            }), 400

        # Check existing email

        users_ref = db.collection("users")

        existing_users = users_ref.where(
            "email",
            "==",
            email
        ).limit(1).stream()

        for user in existing_users:

            return jsonify({
                "success": False,
                "message": "This email is already registered."
            }), 409

        # Create user

        user_ref = users_ref.document()

        user_ref.set({

            "name": name,
            "age": age,
            "gender": gender,
            "email": email,
            "password": password,
            "phone": phone,
            "blood": blood,
            "address": address,
            "emergency": emergency,
            "created_at": datetime.utcnow()

        })

        return jsonify({

            "success": True,
            "message": "Registration successful",
            "user_id": user_ref.id

        }), 201

    except Exception as e:

        print("Registration error:", e)

        return jsonify({

            "success": False,
            "message": "Registration failed"

        }), 500


# ==================================================
# LOGIN
# ==================================================

@app.route("/api/login", methods=["POST"])
def login():

    try:

        data = request.get_json(silent=True) or {}

        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        if not email or not password:

            return jsonify({

                "success": False,
                "message": "Email and password are required."

            }), 400

        users = db.collection("users").where(
            "email",
            "==",
            email
        ).limit(1).stream()

        for user in users:

            user_data = user.to_dict()

            if user_data.get("password") == password:

                return jsonify({

                    "success": True,

                    "message": "Login successful",

                    "user": {

                        "id": user.id,
                        "name": user_data.get("name", ""),
                        "age": user_data.get("age", ""),
                        "gender": user_data.get("gender", ""),
                        "email": user_data.get("email", ""),
                        "phone": user_data.get("phone", ""),
                        "blood": user_data.get("blood", ""),
                        "address": user_data.get("address", ""),
                        "emergency": user_data.get("emergency", "")

                    }

                })

        return jsonify({

            "success": False,
            "message": "Invalid email or password."

        }), 401

    except Exception as e:

        print("Login error:", e)

        return jsonify({

            "success": False,
            "message": "Login failed."

        }), 500


# ==================================================
# PROFILE
# ==================================================

@app.route("/api/profile", methods=["POST"])
def update_profile():

    try:

        data = request.get_json(silent=True) or {}

        user_id = data.get("user_id", "").strip()

        name = data.get("name", "").strip()
        email = data.get("email", "").strip().lower()
        phone = data.get("phone", "").strip()

        if not user_id:

            return jsonify({

                "success": False,
                "message": "User ID is missing."

            }), 400

        if not name or not email:

            return jsonify({

                "success": False,
                "message": "Name and email are required."

            }), 400

        user_ref = db.collection(
            "users"
        ).document(user_id)

        user = user_ref.get()

        if not user.exists:

            return jsonify({

                "success": False,
                "message": "User not found."

            }), 404

        user_ref.update({

            "name": name,
            "email": email,
            "phone": phone,
            "updated_at": datetime.utcnow()

        })

        return jsonify({

            "success": True,
            "message": "Profile updated successfully."

        })

    except Exception as e:

        print("Profile error:", e)

        return jsonify({

            "success": False,
            "message": "Could not update profile."

        }), 500


# ==================================================
# BLOODCONNECT - DONOR
# ==================================================

@app.route("/api/blood/donor", methods=["POST"])
def register_donor():

    try:

        data = request.get_json(silent=True) or {}

        name = data.get("name", "").strip()
        age = data.get("age")
        blood_group = data.get(
            "blood_group", ""
        ).strip().upper()
        area = data.get("area", "").strip()
        phone = data.get("phone", "").strip()

        if not name or not age or not blood_group or not area or not phone:

            return jsonify({

                "success": False,
                "message": "Please fill all donor details."

            }), 400

        try:
            age = int(age)
        except:

            return jsonify({

                "success": False,
                "message": "Age must be a number."

            }), 400

        if age < 18:

            return jsonify({

                "success": False,
                "message": "Donor must be at least 18 years old."

            }), 400

        valid_groups = [
            "A+", "A-",
            "B+", "B-",
            "AB+", "AB-",
            "O+", "O-"
        ]

        if blood_group not in valid_groups:

            return jsonify({

                "success": False,
                "message": "Invalid blood group."

            }), 400

        donor_ref = db.collection(
            "blood_donors"
        ).document()

        donor_ref.set({

            "name": name,
            "age": age,
            "blood_group": blood_group,
            "area": area,
            "phone": phone,
            "available": True,
            "created_at": datetime.utcnow()

        })

        return jsonify({

            "success": True,
            "message": "Donor registered successfully.",
            "donor_id": donor_ref.id

        })

    except Exception as e:

        print("Donor error:", e)

        return jsonify({

            "success": False,
            "message": "Could not register donor."

        }), 500


# ==================================================
# BLOODCONNECT - SEARCH
# ==================================================

@app.route("/api/blood/search")
def search_donors():

    try:

        blood_group = request.args.get(
            "blood_group",
            ""
        ).strip().upper()

        area = request.args.get(
            "area",
            ""
        ).strip().lower()

        if not blood_group:

            return jsonify({

                "success": False,
                "message": "Blood group is required."

            }), 400

        query = db.collection(
            "blood_donors"
        ).where(
            "blood_group",
            "==",
            blood_group
        ).where(
            "available",
            "==",
            True
        )

        donors = []

        for donor in query.stream():

            data = donor.to_dict()

            donor_area = data.get(
                "area",
                ""
            ).lower()

            if area and area not in donor_area:
                continue

            donors.append({

                "id": donor.id,
                "name": data.get("name", ""),
                "age": data.get("age", ""),
                "blood_group": data.get(
                    "blood_group",
                    ""
                ),
                "area": data.get("area", ""),
                "phone": data.get("phone", "")

            })

        return jsonify({

            "success": True,
            "count": len(donors),
            "donors": donors

        })

    except Exception as e:

        print("Search error:", e)

        return jsonify({

            "success": False,
            "message": "Could not search donors."

        }), 500


# ==================================================
# SAFEHER - EMERGENCY CONTACT
# ==================================================

@app.route(
    "/api/safeher/contact",
    methods=["POST"]
)
def save_emergency_contact():

    try:

        data = request.get_json(silent=True) or {}

        name = data.get("name", "").strip()
        phone = data.get("phone", "").strip()
        relationship = data.get(
            "relationship",
            ""
        ).strip()

        if not name or not phone:

            return jsonify({

                "success": False,
                "message": "Name and phone are required."

            }), 400

        contact_ref = db.collection(
            "emergency_contacts"
        ).document()

        contact_ref.set({

            "name": name,
            "phone": phone,
            "relationship": relationship,
            "created_at": datetime.utcnow()

        })

        return jsonify({

            "success": True,
            "message": "Emergency contact saved."

        })

    except Exception as e:

        print("Contact error:", e)

        return jsonify({

            "success": False,
            "message": "Could not save contact."

        }), 500


# ==================================================
# SAFEHER - SOS
# ==================================================

@app.route(
    "/api/safeher/sos",
    methods=["POST"]
)
def sos_alert():

    try:

        data = request.get_json(silent=True) or {}

        latitude = data.get("latitude")
        longitude = data.get("longitude")

        message = data.get(
            "message",
            "Emergency SOS activated"
        )

        sos_ref = db.collection(
            "sos_alerts"
        ).document()

        sos_ref.set({

            "latitude": latitude,
            "longitude": longitude,
            "message": message,
            "status": "ACTIVE",
            "created_at": datetime.utcnow()

        })

        return jsonify({

            "success": True,
            "message": "SOS alert recorded.",
            "sos_id": sos_ref.id

        })

    except Exception as e:

        print("SOS error:", e)

        return jsonify({

            "success": False,
            "message": "Could not create SOS alert."

        }), 500


# ==================================================
# HEALTH CHECK
# ==================================================

@app.route("/api/health")
def health():

    return jsonify({

        "success": True,
        "message": "LifeLink backend is running ❤️"

    })


# ==================================================
# RUN SERVER
# ==================================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="0.0.0.0",
        port=5000
    )