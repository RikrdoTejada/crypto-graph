# 🪙 Crypto Market Network Analysis
## Análisis del Mercado de Criptomonedas usando Teoría de Grafos

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![NetworkX](https://img.shields.io/badge/NetworkX-3.1-orange.svg)](https://networkx.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-success.svg)]()

## 📖 Descripción

Este proyecto implementa un análisis comprehensivo del mercado de criptomonedas utilizando Teoría de Grafos y técnicas de Machine Learning. El sistema modela las complejas relaciones entre más de 1,100 criptomonedas, exchanges y blockchains, permitiendo identificar patrones, comunidades y oportunidades de inversión.

### 🎯 Objetivos

- Representar el mercado de criptomonedas como un grafo multipartito ponderado
- Analizar las relaciones entre diferentes categorías de proyectos crypto
- Identificar nodos influyentes y comunidades dentro del ecosistema
- Preparar datos para futuros modelos de Machine Learning

## 🚀 Características Principales

### 📊 Datos y Cobertura
- **1,165 nodos totales** en la red
  - 1,100 criptomonedas clasificadas en 4 categorías
  - 50 exchanges (CEX y DEX)
  - 15 blockchains principales
- **~15,000 aristas ponderadas** representando diferentes tipos de relaciones
- **Fuentes de datos**: CoinMarketCap, CoinGecko, APIs públicas

### 🏷️ Categorías Analizadas
- **🤖 Inteligencia Artificial (AI)** - 350 proyectos
- **🎮 Gaming** - 400 proyectos
- **🏢 Real World Assets (RWA)** - 150 proyectos
- **😄 Memes** - 200 proyectos

### 📈 Métricas y Análisis
- Análisis de centralidad (degree, betweenness, closeness)
- Detección de comunidades con algoritmo de Louvain
- PageRank para identificar nodos influyentes
- Correlación de precios entre proyectos
- Detección de oportunidades de arbitraje

## 🛠️ Tecnologías Utilizadas

- **Python 3.8+** - Lenguaje principal
- **NetworkX** - Construcción y análisis de grafos
- **Pandas** - Manipulación de datos
- **NumPy** - Operaciones numéricas
- **Plotly** - Visualizaciones interactivas
- **Requests** - Consumo de APIs
- **BeautifulSoup4** - Web scraping (opcional)

## 📦 Instalación

### Prerrequisitos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)
- Git

### Pasos de Instalación

1. **Clonar el repositorio**
```bash
git clone https://github.com/tu-usuario/crypto-graph-analysis.git
cd crypto-graph-analysis
```

2. **Crear entorno virtual (recomendado)**
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

## 🎮 Uso

### Ejecución Básica

```python
python crypto_graph_analysis.py
```

### Uso Avanzado

```python
from crypto_graph_analysis import CryptoGraphPipeline

# Crear instancia del pipeline
pipeline = CryptoGraphPipeline()

# Ejecutar análisis completo
G, df, stats = pipeline.run_complete_analysis()

# Acceder a resultados específicos
print(f"Nodos totales: {G.number_of_nodes()}")
print(f"Densidad del grafo: {stats['basic']['density']}")
```

### Personalización

```python
# Modificar número de nodos
generator = SyntheticDataGenerator()
df = generator.generate_synthetic_coins(num_coins=2000)

# Cambiar algoritmo de detección de comunidades
import networkx as nx
communities = nx.community.label_propagation_communities(G)
```

## 📁 Estructura del Proyecto

```
crypto-graph-analysis/
│
├── 📄 crypto_graph_analysis.py    # Script principal
├── 📄 requirements.txt             # Dependencias del proyecto
├── 📄 README.md                    # Este archivo
├── 📄 LICENSE                      # Licencia MIT
│
├── 📂 data/                        # Datos crudos y procesados
│   ├── raw/                        # Datos originales de APIs
│   ├── processed/                  # Datos limpios y transformados
│   └── graphs/                     # Archivos de grafos exportados
│
├── 📂 output/                      # Resultados del análisis
│   ├── crypto_network.gexf         # Grafo en formato GEXF
│   ├── crypto_network.graphml      # Grafo en formato GraphML
│   ├── crypto_data.csv             # Dataset completo
│   ├── edges.csv                   # Lista de aristas
│   └── network_stats.json          # Estadísticas del grafo
│
├── 📂 visualizations/              # Visualizaciones generadas
│   ├── crypto_network_interactive.html
│   ├── category_analysis.html
│   └── degree_distribution.png
│
├── 📂 notebooks/                   # Jupyter notebooks (opcional)
│   ├── exploratory_analysis.ipynb
│   └── ml_experiments.ipynb
│
└── 📂 docs/                        # Documentación adicional
    ├── PC2_Informe.pdf
    └── api_documentation.md
```

## 📊 Resultados y Visualizaciones

### Visualización Interactiva del Grafo
![Network Visualization](docs/images/network_preview.png)
*Vista del grafo con nodos coloreados por tipo (crypto, exchange, blockchain)*

### Distribución de Grados
El grafo exhibe una distribución de ley de potencias, característica de redes del mundo real:
- Grado promedio: ~25.7
- Densidad: 0.022
- Diámetro: ~4.3

### Comunidades Detectadas
- **12-15 comunidades principales** identificadas
- **Modularidad**: 0.412 (indicando estructura comunitaria significativa)
- Las comunidades corresponden principalmente a categorías y ecosistemas blockchain

## 🔬 Análisis Disponibles

### 1. Métricas Básicas
```python
- Número de nodos y aristas
- Densidad del grafo
- Distribución de grados
- Componentes conexos
```

### 2. Centralidad
```python
- Degree centrality
- Betweenness centrality
- Closeness centrality
- PageRank
```

### 3. Detección de Comunidades
```python
- Algoritmo de Louvain
- Modularidad
- Tamaño de comunidades
```

### 4. Análisis Específicos
```python
- Correlación de precios
- Detección de arbitraje
- Análisis por categorías
- Influencia social
```

## 🚧 Roadmap

- [x] Implementación base del grafo
- [x] Recolección de datos de 1,100+ nodos
- [x] Análisis de centralidad y comunidades
- [x] Visualizaciones interactivas
- [ ] Integración con datos en tiempo real
- [ ] Modelo predictivo de precios con GNN
- [ ] Dashboard web interactivo
- [ ] API REST para consultas
- [ ] Análisis de sentimiento social

## 🤝 Contribuciones

Las contribuciones son bienvenidas! Por favor sigue estos pasos:

1. Fork el proyecto
2. Crea tu rama de características (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

### Guías de Contribución
- Sigue el estilo de código PEP 8
- Añade tests para nuevas funcionalidades
- Actualiza la documentación según sea necesario

## 📝 Licencia

Este proyecto está bajo la Licencia MIT - ver el archivo [LICENSE](LICENSE) para detalles.

## 👥 Autores

- **Ricardo Martin Tejada Ramirez** - *Desarrollo inicial* - [GitHub](https://github.com/ricardo-tejada)

## 🙏 Agradecimientos

- Universidad Peruana de Ciencias Aplicadas (UPC)
- Profesor Diego Rojas Sihuay - CC57 Machine Learning
- CoinMarketCap y CoinGecko por proporcionar APIs públicas
- Comunidad de NetworkX por la excelente documentación

## 📞 Contacto

Ricardo Tejada - U202113697@upc.edu.pe

Link del Proyecto: [https://github.com/tu-usuario/crypto-graph-analysis](https://github.com/tu-usuario/crypto-graph-analysis)

## 📚 Referencias

- Barabási, A. L. (2016). *Network Science*. Cambridge University Press.
- Newman, M. (2018). *Networks: An Introduction*. Oxford University Press.
- Antonopoulos, A. M. (2017). *Mastering Bitcoin*. O'Reilly Media.

---

<div align="center">
  
**[⬆ Volver arriba](#-crypto-market-network-analysis)**

Made with ❤️ for UPC - Machine Learning Course

</div>