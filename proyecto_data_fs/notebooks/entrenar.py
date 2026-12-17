import json
import pickle
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

AQUI = Path(__file__).resolve().parent
SALIDA = AQUI.parent / 'api' / 'models'
SALIDA.mkdir(parents=True, exist_ok=True)

# 1. Cargar y limpiar
df = pd.read_csv(AQUI / 'data/housing.csv')
df = df.drop(columns=['title', 'description'])

df = df[(df['price'] > 0) & (df['surface'] > 0) & (df['bedrooms'] >= 0) & (df['restrooms'] > 0)]   # fuera los -1
df = df[df['price'].between(100, 10_000) & df['surface'].between(15, 1_000)
        & (df['bedrooms'] <= 10) & (df['restrooms'] <= 10)]                                          # fuera lo imposible
print(f'Filas tras limpiar: {len(df):,}')

# 2. Variables
numericas = ['surface', 'bedrooms', 'restrooms']
categoricas = ['location_name']
X, y = df[numericas + categoricas], df['price']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 3. Pipeline: el one-hot de la provincia va DENTRO del modelo
modelo = Pipeline([
    ('prepro', ColumnTransformer([('provincia', OneHotEncoder(handle_unknown='ignore'), categoricas)],
                                 remainder='passthrough')),
    ('regresion', LinearRegression()),
])
modelo.fit(X_train, y_train)

# 4. Evaluar contra el modelo ingenuo (mediana de €/m² × superficie)
precio_m2 = (y_train / X_train['surface']).median()
mae_modelo = mean_absolute_error(y_test, modelo.predict(X_test))
mae_ingenuo = mean_absolute_error(y_test, X_test['surface'] * precio_m2)
print(f'MAE modelo:  {mae_modelo:.0f} €')
print(f'MAE ingenuo: {mae_ingenuo:.0f} €  (precio_m2 = {precio_m2:.2f})')

# 5. Reentrenar con todo y guardar lo que necesita la API
modelo.fit(X, y)
with open(SALIDA / 'modelo.pkl', 'wb') as f:
    pickle.dump(modelo, f)
with open(SALIDA / 'provincias.json', 'w', encoding='utf-8') as f:
    json.dump(sorted(df['location_name'].unique()), f, ensure_ascii=False)
print(f'Guardado en {SALIDA}')