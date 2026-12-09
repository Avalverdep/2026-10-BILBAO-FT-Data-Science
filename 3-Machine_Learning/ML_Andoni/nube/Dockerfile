# Imagen oficial de AWS Lambda para Python 3.14 (la misma versión que el venv local)
FROM public.ecr.aws/lambda/python:3.14

# LightGBM necesita la librería de OpenMP del sistema
RUN dnf install -y libgomp && dnf clean all

COPY nube/requirements.txt ${LAMBDA_TASK_ROOT}/
RUN pip install --no-cache-dir -r ${LAMBDA_TASK_ROOT}/requirements.txt

# El algoritmo y los modelos ya entrenados (el .dockerignore deja fuera la red neuronal y lo que sobra)
COPY algoritmo/ ${LAMBDA_TASK_ROOT}/algoritmo/
COPY nube/lambda_handler.py ${LAMBDA_TASK_ROOT}/

CMD ["lambda_handler.handler"]
