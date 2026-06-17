from flask import Flask, render_template, request, jsonify
from datetime import datetime
import collections

app = Flask(__name__)

# Base de datos simulada en memoria (Diccionario por usuario)
# Estructura: { "NombreUsuario": [ {"fecha": "2026-06-17", "emocion": "Feliz"}, ... ] }
base_datos_emociones = {}

# Frases motivacionales dinámicas según la emoción
FRASES = {
    "Feliz": "¡Qué alegría! Sigue contagiando esa energía positiva al mundo.",
    "Triste": "Está bien no estar bien. Mañana será un día nuevo y lleno de oportunidades. ¡Un abrazo!",
    "Enojado": "Toma un respiro profundo. El control de tus reacciones es tu mayor poder.",
    "Ansioso": "Un paso a la vez. Todo pasa, y tú eres más fuerte de lo que crees.",
    "Neutral": "La calma es un gran estado. Disfruta de la paz de este momento."
}

@app.route('/')
def home():
    # Carga la página principal
    return render_template('index.html')

@app.route('/registrar', methods=['POST'])
def registrar():
    datos = request.json
    usuario = datos.get('usuario', '').strip().capitalize()
    emocion = datos.get('emocion')
    
    if not usuario or not emocion:
        return jsonify({"error": "Usuario y emoción son requeridos"}), 400
    
    fecha_actual = datetime.now().strftime("%Y-%m-%d")
    mes_actual = datetime.now().strftime("%Y-%m")
    
    # Inicializar usuario si no existe
    if usuario not in base_datos_emociones:
        base_datos_emociones[usuario] = []
        
    # Guardar el registro
    base_datos_emociones[usuario].append({
        "fecha": fecha_actual,
        "mes": mes_actual,
        "emocion": emocion
    })
    
    # Obtener la frase correspondiente
    frase = FRASES.get(emocion, "¡Sigue adelante con tu día!")
    
    return jsonify({
        "mensaje": "¡Emoción registrada con éxito!",
        "frase": frase
    })

@app.route('/estadisticas/<usuario>', methods=['GET'])
def estadisticas(usuario):
    usuario_cap = usuario.strip().capitalize()
    registros = base_datos_emociones.get(usuario_cap, [])
    
    mes_actual = datetime.now().strftime("%Y-%m")
    
    # Filtrar solo los registros del mes actual para este usuario específico
    emociones_mes = [r['emocion'] for r in registros if r['mes'] == mes_actual]
    
    # Contar cuántas veces se repite cada emoción
    conteo = collections.Counter(emociones_mes)
    
    # Determinar la emoción predominante
    if emociones_mes:
        predominante = conteo.most_common(1)[0][0]
    else:
        predominante = "Ninguna aún"
        
    # Formatear datos para el gráfico de Chart.js
    datos_grafico = {
        "labels": list(conteo.keys()),
        "valores": list(conteo.values()),
        "predominante": predominante
    }
    
    return jsonify(datos_grafico)

if __name__ == '__main__':
    app.run(debug=True)
