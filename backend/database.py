import os
import firebase_admin
from firebase_admin import credentials, auth

# Path to your downloaded Firebase service account JSON key
# Download from: Firebase Console → Project Settings → Service Accounts → Generate new private key
SERVICE_ACCOUNT_PATH = os.path.join(os.path.dirname(__file__), "fundbee-5813c-firebase-adminsdk-fbsvc-7590c5dc9a.json")

if not firebase_admin._apps:
    if os.path.exists(SERVICE_ACCOUNT_PATH):
        cred = credentials.Certificate(SERVICE_ACCOUNT_PATH)
        firebase_admin.initialize_app(cred)
        print("Firebase Admin SDK initialized successfully")
    else:
        print(f"WARNING: serviceAccountKey.json not found at {SERVICE_ACCOUNT_PATH}")
        print("Download it from Firebase Console → Project Settings → Service Accounts")