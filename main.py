from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse

app = FastAPI(title="Calculadora API")

@app.get("/")
def read_root():
    return HTMLResponse(content="""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Calculadora API</title>
    <style>
        body {
            font-family: 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
        }
        .calculadora {
            background: white;
            padding: 2rem;
            border-radius: 16px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.3);
            width: 320px;
        }
        h1 {
            text-align: center;
            color: #333;
            margin-top: 0;
            font-size: 1.5rem;
        }
        input, select {
            width: 100%;
            padding: 12px;
            margin: 8px 0;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 1rem;
            box-sizing: border-box;
        }
        input:focus, select:focus {
            outline: none;
            border-color: #667eea;
        }
        button {
            width: 100%;
            padding: 12px;
            margin-top: 12px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 1rem;
            cursor: pointer;
            transition: transform 0.1s;
        }
        button:hover { opacity: 0.9; }
        button:active { transform: scale(0.98); }
        .resultado {
            margin-top: 16px;
            padding: 16px;
            background: #f0f4ff;
            border-radius: 8px;
            text-align: center;
            font-size: 1.3rem;
            font-weight: bold;
            color: #333;
            min-height: 24px;
        }
        .error { background: #ffe5e5; color: #c0392b; }
    </style>
</head>
<body>
    <div class="calculadora">
        <h1>🧮 Calculadora</h1>
        <input type="number" id="num1" placeholder="Primer número" step="any">
        <select id="operacion">
            <option value="sumar">➕ Sumar</option>
            <option value="restar">➖ Restar</option>
            <option value="multiplicar">✖️ Multiplicar</option>
            <option value="dividir">➗ Dividir</option>
        </select>
        <input type="number" id="num2" placeholder="Segundo número" step="any">
        <button onclick="calcular()">Calcular</button>
        <div class="resultado" id="resultado">Resultado aquí</div>
    </div>

    <script>
        async function calcular() {
            const num1 = document.getElementById('num1').value;
            const num2 = document.getElementById('num2').value;
            const operacion = document.getElementById('operacion').value;
            const div = document.getElementById('resultado');

            if (num1 === '' || num2 === '') {
                div.textContent = '⚠️ Ingresa ambos números';
                div.classList.add('error');
                return;
            }

            try {
                const response = await fetch(
                    `/api/calcular?num1=${num1}&num2=${num2}&operacion=${operacion}`
                );
                const data = await response.json();

                if (!response.ok) {
                    div.textContent = `❌ ${data.detail}`;
                    div.classList.add('error');
                } else {
                    div.textContent = `${data.num1} ${data.simbolo} ${data.num2} = ${data.resultado}`;
                    div.classList.remove('error');
                }
            } catch (err) {
                div.textContent = '❌ Error de conexión con la API';
                div.classList.add('error');
            }
        }
    </script>
</body>
</html>
""")

@app.get("/api/calcular")
def calcular(
    num1: float = Query(...),
    num2: float = Query(...),
    operacion: str = Query(...)
):
    operaciones = {
        "sumar": ("+", lambda a, b: a + b),
        "restar": ("-", lambda a, b: a - b),
        "multiplicar": ("×", lambda a, b: a * b),
        "dividir": ("÷", lambda a, b: a / b),
    }

    if operacion not in operaciones:
        raise HTTPException(status_code=400, detail=f"Operación '{operacion}' no válida")

    simbolo, funcion = operaciones[operacion]

    if operacion == "dividir" and num2 == 0:
        raise HTTPException(status_code=400, detail="No se puede dividir entre cero")

    resultado = round(funcion(num1, num2), 6)

    return {"num1": num1, "num2": num2, "simbolo": simbolo, "operacion": operacion, "resultado": resultado}
