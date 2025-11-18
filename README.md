# Gestor de Energía para Hogares Inteligentes
### Proyecto de Programación I – Ingeniería de Sistemas Cibernéticos  
### Universidad San Buenaventura

---

## 📌 Descripción del Proyecto
Este proyecto consiste en un simulador que modela el consumo energético de un hogar inteligente, permitiendo analizar el uso horario de los dispositivos, simular la generación fotovoltaica (FV), gestionar de manera básica una batería y evaluar indicadores clave (KPIs) para optimizar el autoconsumo y reducir los picos de demanda.

Permite visualizar el comportamiento del consumo, los aportes solares y el impacto que tiene la batería en la reducción de costos y del consumo neto de la red.

---

## 🎯 Objetivos

### Objetivo General
Simular un gestor energético doméstico utilizando Python, con cálculos horarios, estadísticas y visualizaciones.

### Objetivos Específicos
- Definir un catálogo de dispositivos con horarios de uso y potencia.
- Calcular consumo energético por hora y total del día.
- Simular generación solar FV.
- Modelar una batería simple con lógica básica de carga/descarga.
- Graficar consumos, generación y niveles de batería.
- Generar recomendaciones que permitan optimizar el consumo.

---

## 🧩 Alcance del Proyecto
El proyecto cumple con los mínimos obligatorios solicitados:

### ✔ Catálogo de dispositivos  
Incluye potencia, eficiencia y horario de uso diario.

### ✔ Cálculo de energía y KPIs  
- Consumo total diario  
- Pico horario  
- Factor de carga  
- Autoconsumo  
- Excedentes FV

### ✔ Optimización simple de FV + batería  
- Carga con excedente solar  
- Descarga en picos de consumo  
- Reducción de demanda punta

### ✔ Visualizaciones  
Gráficas generadas con Matplotlib:
- Consumo horario  
- Generación solar  
- Nivel de batería  
- Comparación de escenarios  

---

## 🏗️ Estructura Sugerida del Proyecto

```
gestor_energia/
│── README.md
│── main.py
│── dispositivos.py
│── simulacion.py
│── bateria.py
│── graficos.py
│── recomendaciones.py
│── datos/
│     └── registro_consumo.csv
```

---

## 🛠️ Tecnologías Utilizadas
- **Python 3.x**
- **Pandas** para manejo de datos
- **Matplotlib** para visualizaciones
- **Random** para simulación de valores
- Puede ejecutarse también en **Jupyter Notebook**

---

## 🚀 Pasos para Instalar y Ejecutar el Proyecto

### 1️⃣ Instalar Python  
Descargar Python desde:  
https://www.python.org/downloads/

Asegurarse de marcar  
✔ “Add Python to PATH” antes de instalar.

---

### 2️⃣ Verificar Python y pip

```bash
python --version
python -m pip --version
```

---

### 3️⃣ Instalar dependencias necesarias

```bash
pip install pandas matplotlib
```

---

### 4️⃣ Ejecutar el proyecto

```bash
python main.py
```

---

## 📊 Indicadores Calculados (KPIs)

| Indicador | Descripción |
|----------|-------------|
| **Pico horario** | Máximo consumo del día |
| **Consumo total diario** | Energía total en kWh |
| **Autoconsumo** | % de energía consumida proveniente de FV |
| **Energía excedente** | Energía solar no utilizada |
| **Factor de carga** | Estabilidad del perfil de consumo |

---

## 🔋 Modelo de Batería
Lógica de operación:

- Si hay **excedente solar → carga**  
- Si la demanda supera un umbral → **descarga**  
- Se respeta la capacidad máxima y mínima  
- La eficiencia afecta la energía útil que entra o sale  

Es una heurística simple pero funcional para Programación I.

---

## 📈 Visualizaciones Generadas
El sistema genera gráficas:

- Consumo horario  
- Generación FV  
- Nivel de batería  
- Consumo neto  
- Comparación de escenarios con/ sin FV y batería  

---

## 💡 Recomendaciones
Al finalizar, el programa genera sugerencias como:

- Cambiar horario de dispositivos de alto consumo  
- Aprovechar más las horas de sol  
- Reducir uso en picos  
- Mejorar autonomía de la batería  
- Reducir la demanda de la red  

---

## 🧪 Posibles Mejoras Futuras
- Interfaz gráfica (Tkinter o Qt)  
- Implementación web (Streamlit)  
- Uso de datos reales con sensores IoT  
- Guardado en base de datos  
- Optimización con algoritmos inteligentes (IA)  
- Dashboard en tiempo real  

---

## 👨‍💻 Autores  
**Jacobo Rivera**  
**Haider David Lemus**  
Universidad San Buenaventura  
Ingeniería de Sistemas Cibernéticos  

---

## 📄 Licencia  
Este proyecto puede distribuirse libremente con fines académicos.
