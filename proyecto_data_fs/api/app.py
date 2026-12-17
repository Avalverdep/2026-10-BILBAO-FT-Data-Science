import flask
from flask import request, jsonify
import pickle
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error
from sklearn.linear_model import Lasso
import pickle
import os
import model as model
os.chdir(os.path.dirname(os.path.abspath(__file__)))

app = flask.Flask(__name__)
app.config["DEBUG"] = True


# ============================================================
# CONFIGURACIÓN INICIAL
# ============================================================

# Base de datos
DATABASE_PATH = "housing.zip"

# Features del modelo predictivo
FEATURES = [
    "bedrooms",
    "restrooms",
    "surface",
    "location_name"
]

# Valores por defecto para las pruebas
DEFAULT_VALUES = {
    "bedrooms": 2,
    "restrooms": 1,
    "surface": 80,
    "location_name": "Bizkaia"
}

# Precio ficticio para las pruebas
MOCK_PRICE = 42



@app.route('/', methods=['GET'])
def hello():

    return jsonify({
        "message": "Bienvenido a la API de Housing",
        "status": "running",
        "endpoints": {
            "predict": "/api/v1/predict",
            "locations": "/api/v1/locations"
        }
    })


@app.route('/api/v1/location', methods=['GET'])
def location(): 
    df = pd.read_csv(DATABASE_PATH)
    provincias = df["location_name"].unique()

    return jsonify({'locations': provincias})


@app.route("/api/v1/predict", methods=["GET"])
def predict():

    # Obtener los parámetros de la petición.
    # Si no se proporcionan, se utilizan los valores por defecto.

    bedrooms = request.args.get(
        "bedrooms",
        DEFAULT_VALUES["bedrooms"],
        type=int
    )

    restrooms = request.args.get(
        "restrooms",
        DEFAULT_VALUES["restrooms"],
        type=int
    )

    surface = request.args.get(
        "surface",
        DEFAULT_VALUES["surface"],
        type=float
    )

    location_name = request.args.get(
        "location_name",
        DEFAULT_VALUES["location_name"]
    )


    # Construir las features de entrada
    input_data = {
        "bedrooms": bedrooms,
        "restrooms": restrooms,
        "surface": surface,
        "location_name": location_name
    }

    # Aquí se incorporará posteriormente el modelo predictivo.
    # Por ahora, devolvemos un precio ficticio.

    prediction = MOCK_PRICE

    return jsonify({
        "input": input_data,
        "prediction": {
            "price": prediction
        },
        "status": "mock_prediction"
    })


app.run()