import { initializeApp } from "https://www.gstatic.com/firebasejs/12.1.0/firebase-app.js";
import { getAuth } from "https://www.gstatic.com/firebasejs/12.1.0/firebase-auth.js";
import { getFirestore } from "https://www.gstatic.com/firebasejs/12.1.0/firebase-firestore.js";

const firebaseConfig = {
    apiKey: "AIzaSyCsRnL3EcOURulJ54kgnQqBzw9PeqK06Ys",
    authDomain: "lifelink-34c0c.firebaseapp.com",
    projectId: "lifelink-34c0c",
    storageBucket: "lifelink-34c0c.firebasestorage.app",
    messagingSenderId: "788304497572",
    appId: "1:788304497572:web:bce7961f9ed6f522208f31"
};

const app = initializeApp(firebaseConfig);

const auth = getAuth(app);
const db = getFirestore(app);

export { auth, db };