import flask
from flask import render_template
import pickle
import os
import pandas as pd
import numpy as np
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error
from sklearn.linear_model import Lasso
from sklearn.model_selection import train_test_split
app = flask.Flask(__name__)
app.config["DEBUG"] = True


from flask import request, jsonify


@app.route('/', methods=['GET'])
def home():
    return render_template('landing.html')

@app.route('/api/v1/predict', methods=['GET'])
def predict(): # Ligado al endpoint '/api/v1/predict', con el método GET
    ruta_modelo = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ad_model.pkl')
    model = pickle.load(open(ruta_modelo,'rb'))
    tv = request.args.get('tv', None)
    radio = request.args.get('radio', None)
    newspaper = request.args.get('newspaper', None)

    print(tv,radio,newspaper)
    print(type(tv))

    if tv is None or radio is None or newspaper is None:
        return "Args empty, the data are not enough to predict"
    else:
        prediction = model.predict([[float(tv),float(radio),float(newspaper)]])
        
    return jsonify({'predictions': prediction[0]})

@app.route('/api/v1/retrain/', methods=['GET'])
def retrain(): # Rutarlo al endpoint '/api/v1/retrain/', metodo GET
    r_nuevo_modelo = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data/Advertising_new.csv')
    if os.path.exists(r_nuevo_modelo):
        data = pd.read_csv(r_nuevo_modelo)

        X_train, X_test, y_train, y_test = train_test_split(data.drop(columns=['sales']),
                                                        data['sales'],
                                                        test_size = 0.20,
                                                        random_state=42)

        model = Lasso(alpha=6000)
        model.fit(X_train, y_train)
        rmse = np.sqrt(mean_squared_error(y_test, model.predict(X_test)))
        mape = mean_absolute_percentage_error(y_test, model.predict(X_test))
        model.fit(data.drop(columns=['sales']), data['sales'])
        r_modelo = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ad_model.pkl')
        pickle.dump(model, open(r_modelo, 'wb'))

        return f"Model retrained. New evaluation metric RMSE: {str(rmse)}, MAPE: {str(mape)}, reentrenado con los datos nuevos"
    else:
        return f"<h2>New data for retrain NOT FOUND. Nothing done!</h2>"

@app.route('/api/v1/retrain_nuevo_csv/', methods=['GET'])
def retrain_ncsv(): 
    r_nuevo_modelo = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data/Advertising.csv')
    if os.path.exists(r_nuevo_modelo):
        data = pd.read_csv(r_nuevo_modelo, index_col=0)

        X_train, X_test, y_train, y_test = train_test_split(data.drop(columns=['sales']),
                                                        data['sales'],
                                                        test_size = 0.20,
                                                        random_state=42)

        model = Lasso(alpha=6000)
        model.fit(X_train, y_train)
        rmse = np.sqrt(mean_squared_error(y_test, model.predict(X_test)))
        mape = mean_absolute_percentage_error(y_test, model.predict(X_test))
        model.fit(data.drop(columns=['sales']), data['sales'])
        r_modelo = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ad_model.pkl')
        pickle.dump(model, open(r_modelo, 'wb'))

        return f"Model retrained. New evaluation metric RMSE: {str(rmse)}, MAPE: {str(mape)}, rentrenado con los old datos"
    else:
        return f"<h2>New data for retrain NOT FOUND. Nothing done!</h2>"
    


app.run()