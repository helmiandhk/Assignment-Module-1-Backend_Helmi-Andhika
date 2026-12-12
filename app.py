from flask import Flask

from routes import products_bp

app = Flask(__name__)
app.register_blueprint(products_bp)

@app.route("/")
def home():
    return "RevoShop API is running"

if __name__ == "__main__":
    app.run(debug=True)