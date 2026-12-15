// Probador en vivo: cada cambio en los mandos llama a la API y anima el número.

const canales = ['tv', 'radio', 'newspaper'];
const salida = document.getElementById('prediccion');
const peticion = document.getElementById('peticion');
const estado = document.getElementById('estado');
let valorActual = 0;
let temporizador = null;
let pinchado = false;

// Pinta la parte rellena del deslizador
function pintarBarra(barra) {
    const pct = (barra.value - barra.min) / (barra.max - barra.min) * 100;
    barra.style.setProperty('--relleno', pct + '%');
}

// Animación del número: de lo que había al valor nuevo
function animarNumero(destino) {
    const origen = valorActual;
    const inicio = performance.now();
    const duracion = window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 450;
    function paso(ahora) {
        const t = duracion ? Math.min((ahora - inicio) / duracion, 1) : 1;
        const suave = 1 - Math.pow(1 - t, 3);
        salida.textContent = Math.round(origen + (destino - origen) * suave).toLocaleString('es-ES');
        if (t < 1) requestAnimationFrame(paso);
    }
    requestAnimationFrame(paso);
    valorActual = destino;
}

// Llama al endpoint /api/v1/predict con los valores como querystring
async function predecir() {
    const params = new URLSearchParams();
    canales.forEach(c => params.append(c, document.getElementById(c).value));
    const url = `/api/v1/predict?${params}`;
    peticion.textContent = `GET ${url}`;
    try {
        const respuesta = await fetch(url);
        const datos = await respuesta.json();
        animarNumero(datos.predictions);
        estado.className = 'estado ok';
        estado.lastChild.textContent = 'Modelo en línea';
    } catch (error) {
        salida.textContent = 'Error';
        estado.className = 'estado error';
        estado.lastChild.textContent = 'La API no responde';
    }
}

// Espera a que dejes de mover el mando 150 ms antes de llamar (no satura la API)
function predecirEnUnRato() {
    clearTimeout(temporizador);
    temporizador = setTimeout(predecir, 150);
}

// Deslizador y casilla numérica sincronizados
canales.forEach(c => {
    const barra = document.getElementById(c);
    const numero = document.getElementById(`${c}-num`);
    pintarBarra(barra);
    barra.addEventListener('input', () => {
        numero.value = barra.value;
        pintarBarra(barra);
        predecirEnUnRato();
    });
    numero.addEventListener('input', () => {
        barra.value = numero.value;
        pintarBarra(barra);
        predecirEnUnRato();
    });
});

// Botones de copiar ruta
document.querySelectorAll('.copiar').forEach(boton => {
    boton.addEventListener('click', async () => {
        await navigator.clipboard.writeText(location.origin + boton.dataset.ruta);
        boton.textContent = 'Copiado';
        setTimeout(() => (boton.textContent = 'Copiar'), 1500);
    });
});

/* ===== RETRAIN: descomentar cuando llegues a ese endpoint =====*/
const botonRetrain = document.getElementById('boton-retrain');
const retrainSalida = document.getElementById('retrain-salida');
botonRetrain.addEventListener('click', async () => {
    if (!pinchado){
        botonRetrain.disabled = true;
        retrainSalida.textContent = 'Reentrenando…';
        try {
            const respuesta = await fetch('/api/v1/retrain/');
            const texto = await respuesta.text();
            // textContent (no innerHTML): el texto se muestra tal cual y nunca se ejecuta como HTML
            retrainSalida.textContent = new DOMParser().parseFromString(texto, 'text/html').body.textContent;
            predecir();   // vuelve a predecir con el modelo nuevo
        } catch (error) {
            retrainSalida.textContent = 'No se pudo reentrenar: la API no responde';
        }
        botonRetrain.disabled = false;
        pinchado = true;
    }else{
        botonRetrain.disabled = true;
        retrainSalida.textContent = 'Reentrenando…';
        try {
            const respuesta = await fetch('/api/v1/retrain_nuevo_csv/');
            const texto = await respuesta.text();
            // textContent (no innerHTML): el texto se muestra tal cual y nunca se ejecuta como HTML
            retrainSalida.textContent = new DOMParser().parseFromString(texto, 'text/html').body.textContent;
            predecir();   // vuelve a predecir con el modelo nuevo
        } catch (error) {
            retrainSalida.textContent = 'No se pudo reentrenar: la API no responde';
        }
        botonRetrain.disabled = false;
        pinchado = false;
    }
});


predecir();

// ===== Modal del CSV =====
const modal = document.getElementById('modal-csv');
document.getElementById('modal-cerrar').addEventListener('click', () => modal.close());
document.getElementById('modal-ok').addEventListener('click', () => modal.close());
modal.addEventListener('click', e => { if (e.target === modal) modal.close(); });   // clic fuera = cerrar

function mostrarModalCsv(esNuevo, texto) {
    modal.classList.toggle('original', !esNuevo);
    document.getElementById('modal-chip').textContent = esNuevo ? 'Datos nuevos' : 'Datos originales';
    document.getElementById('modal-titulo').textContent = 'Modelo reentrenado';
    document.getElementById('modal-texto').textContent = esNuevo
        ? 'Entrenado con Advertising_new.csv: el histórico más los registros nuevos.'
        : 'Entrenado con Advertising.csv: el histórico original.';
    // Saca las métricas del texto que devuelve la API ("RMSE: 1792.5..., MAPE: 0.142...")
    const rmse = texto.match(/RMSE:\s*([\d.]+)/);
    const mape = texto.match(/MAPE:\s*([\d.]+)/);
    document.getElementById('modal-rmse').textContent = rmse ? Math.round(rmse[1]).toLocaleString('es-ES') : '—';
    document.getElementById('modal-mape').textContent = mape ? (mape[1] * 100).toFixed(1) + ' %' : '—';
    modal.showModal();
}