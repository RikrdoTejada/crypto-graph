"""
Análisis del Mercado de Criptomonedas usando Teoría de Grafos
"""

import pandas as pd
import numpy as np
import networkx as nx
import requests
import json
from datetime import datetime
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings('ignore')

# ============================================
# 1. RECOLECCIÓN DE DATOS
# ============================================

class CryptoDataCollector:
    """Clase para recolectar datos de criptomonedas"""
    
    def __init__(self):
        self.base_url = "https://api.coingecko.com/api/v3"
        self.categories = {
            'ai': 'artificial-intelligence',
            'gaming': 'gaming',
            'rwa': 'real-world-assets',
            'meme': 'meme-token'
        }
        
    def get_coins_by_category(self, category_id, limit=300):
        """Obtiene monedas por categoría"""
        try:
            url = f"{self.base_url}/coins/markets"
            params = {
                'vs_currency': 'usd',
                'category': category_id,
                'order': 'market_cap_desc',
                'per_page': limit,
                'page': 1,
                'sparkline': False,
                'locale': 'en'
            }
            response = requests.get(url, params=params)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Error obteniendo datos de {category_id}: {e}")
            return []
    
    def collect_all_data(self):
        """Recolecta datos de todas las categorías"""
        all_coins = []
        
        for cat_name, cat_id in self.categories.items():
            print(f"Recolectando datos de {cat_name}...")
            coins = self.get_coins_by_category(cat_id)
            
            for coin in coins:
                coin['category'] = cat_name.upper()
                all_coins.append(coin)
        
        return pd.DataFrame(all_coins)

# ============================================
# 2. PROCESAMIENTO DE DATOS
# ============================================

class DataProcessor:
    """Clase para procesar y limpiar datos"""
    
    def __init__(self, df):
        self.df = df
    
    def clean_data(self):
        """Limpia y procesa los datos"""
        # Eliminar duplicados
        self.df = self.df.drop_duplicates(subset=['id'])
        
        # Rellenar valores nulos
        self.df['market_cap'] = self.df['market_cap'].fillna(0)
        self.df['total_volume'] = self.df['total_volume'].fillna(0)
        self.df['circulating_supply'] = self.df['circulating_supply'].fillna(0)
        self.df['total_supply'] = self.df['total_supply'].fillna(self.df['circulating_supply'])
        
        # Calcular métricas adicionales
        self.df['volume_mcap_ratio'] = (
            self.df['total_volume'] / self.df['market_cap']
        ).replace([np.inf, -np.inf], 0).fillna(0)
        
        # Añadir score de liquidez
        self.df['liquidity_score'] = self._calculate_liquidity_score()
        
        # Añadir indicador multichain (simulado)
        self.df['is_multichain'] = np.random.choice([True, False], size=len(self.df), p=[0.3, 0.7])
        
        # Añadir número de exchanges (simulado)
        self.df['cex_count'] = np.random.poisson(5, size=len(self.df))
        
        return self.df
    
    def _calculate_liquidity_score(self):
        """Calcula un score de liquidez basado en volumen y market cap"""
        volume_norm = self.df['total_volume'] / self.df['total_volume'].max()
        mcap_norm = self.df['market_cap'] / self.df['market_cap'].max()
        return (volume_norm * 0.6 + mcap_norm * 0.4) * 100

# ============================================
# 3. CONSTRUCCIÓN DEL GRAFO
# ============================================

class CryptoGraphBuilder:
    """Clase para construir el grafo de criptomonedas"""
    
    def __init__(self, df):
        self.df = df
        self.G = nx.Graph()
        
    def build_graph(self):
        """Construye el grafo completo"""
        print("Construyendo grafo...")
        
        # Añadir nodos de criptomonedas
        self._add_crypto_nodes()
        
        # Añadir nodos de exchanges
        self._add_exchange_nodes()
        
        # Añadir nodos de blockchains
        self._add_blockchain_nodes()
        
        # Crear conexiones
        self._create_edges()
        
        print(f"Grafo creado con {self.G.number_of_nodes()} nodos y {self.G.number_of_edges()} aristas")
        return self.G
    
    def _add_crypto_nodes(self):
        """Añade nodos de criptomonedas al grafo"""
        for idx, row in self.df.iterrows():
            self.G.add_node(
                row['id'],
                node_type='crypto',
                symbol=row['symbol'],
                name=row['name'],
                category=row['category'],
                price=row['current_price'],
                market_cap=row['market_cap'],
                volume=row['total_volume'],
                rank=row['market_cap_rank'],
                liquidity_score=row['liquidity_score']
            )
    
    def _add_exchange_nodes(self):
        """Añade nodos de exchanges principales"""
        exchanges = ['binance', 'coinbase', 'kraken', 'uniswap', 'pancakeswap', 
                    'bybit', 'okx', 'kucoin', 'gate.io', 'huobi']
        
        for exchange in exchanges:
            self.G.add_node(
                f"exchange_{exchange}",
                node_type='exchange',
                name=exchange,
                exchange_type='CEX' if exchange not in ['uniswap', 'pancakeswap'] else 'DEX'
            )
    
    def _add_blockchain_nodes(self):
        """Añade nodos de blockchains principales"""
        blockchains = ['ethereum', 'bsc', 'polygon', 'avalanche', 'solana', 
                      'arbitrum', 'optimism', 'fantom']
        
        for blockchain in blockchains:
            self.G.add_node(
                f"blockchain_{blockchain}",
                node_type='blockchain',
                name=blockchain
            )
    
    def _create_edges(self):
        """Crea las aristas del grafo"""
        
        # 1. Conexiones por correlación de precio
        self._add_price_correlation_edges()
        
        # 2. Conexiones crypto-exchange
        self._add_exchange_edges()
        
        # 3. Conexiones crypto-blockchain
        self._add_blockchain_edges()
        
        # 4. Conexiones por categoría (competencia)
        self._add_category_edges()
    
    def _add_price_correlation_edges(self):
        """Añade aristas basadas en correlación de precios"""
        # Simulamos correlaciones para demostración
        crypto_nodes = [n for n in self.G.nodes() if self.G.nodes[n].get('node_type') == 'crypto']
        
        # Conectar top 100 cryptos entre sí con correlación alta
        top_cryptos = self.df.nsmallest(100, 'market_cap_rank')['id'].tolist()
        
        for i, crypto1 in enumerate(top_cryptos):
            for crypto2 in top_cryptos[i+1:i+6]:  # Conectar con los 5 siguientes
                if crypto1 in self.G and crypto2 in self.G:
                    correlation = np.random.uniform(0.3, 0.9)
                    self.G.add_edge(
                        crypto1, crypto2,
                        edge_type='correlation',
                        weight=correlation
                    )
    
    def _add_exchange_edges(self):
        """Añade conexiones entre cryptos y exchanges"""
        crypto_nodes = [n for n in self.G.nodes() if self.G.nodes[n].get('node_type') == 'crypto']
        exchange_nodes = [n for n in self.G.nodes() if self.G.nodes[n].get('node_type') == 'exchange']
        
        for crypto in crypto_nodes[:200]:  # Limitar para demostración
            # Cada crypto está en 2-8 exchanges
            num_exchanges = min(np.random.poisson(4) + 2, len(exchange_nodes))
            selected_exchanges = np.random.choice(exchange_nodes, num_exchanges, replace=False)
            
            for exchange in selected_exchanges:
                volume_weight = np.random.uniform(0.1, 1.0)
                self.G.add_edge(
                    crypto, exchange,
                    edge_type='listing',
                    weight=volume_weight
                )
    
    def _add_blockchain_edges(self):
        """Añade conexiones entre cryptos y blockchains"""
        crypto_nodes = [n for n in self.G.nodes() if self.G.nodes[n].get('node_type') == 'crypto']
        blockchain_nodes = [n for n in self.G.nodes() if self.G.nodes[n].get('node_type') == 'blockchain']
        
        for crypto in crypto_nodes[:200]:
            # Asignar blockchain principal
            main_blockchain = np.random.choice(blockchain_nodes)
            self.G.add_edge(
                crypto, main_blockchain,
                edge_type='deployed_on',
                weight=1.0,
                is_main=True
            )
            
            # Algunos son multichain
            if np.random.random() < 0.3:
                secondary = np.random.choice([b for b in blockchain_nodes if b != main_blockchain])
                self.G.add_edge(
                    crypto, secondary,
                    edge_type='deployed_on',
                    weight=0.5,
                    is_main=False
                )
    
    def _add_category_edges(self):
        """Añade aristas entre cryptos de la misma categoría"""
        categories = self.df['category'].unique()
        
        for category in categories:
            category_cryptos = self.df[self.df['category'] == category]['id'].tolist()
            
            # Conectar los top 20 de cada categoría entre sí
            for i, crypto1 in enumerate(category_cryptos[:20]):
                for crypto2 in category_cryptos[i+1:i+4]:
                    if crypto1 in self.G and crypto2 in self.G:
                        competition_weight = np.random.uniform(0.4, 0.8)
                        self.G.add_edge(
                            crypto1, crypto2,
                            edge_type='competition',
                            weight=competition_weight,
                            category=category
                        )

# ============================================
# 4. ANÁLISIS DEL GRAFO
# ============================================

class GraphAnalyzer:
    """Clase para analizar el grafo"""
    
    def __init__(self, G):
        self.G = G
        
    def basic_stats(self):
        """Calcula estadísticas básicas del grafo"""
        stats = {
            'num_nodes': self.G.number_of_nodes(),
            'num_edges': self.G.number_of_edges(),
            'density': nx.density(self.G),
            'avg_degree': sum(dict(self.G.degree()).values()) / self.G.number_of_nodes(),
            'num_components': nx.number_connected_components(self.G)
        }
        
        # Estadísticas por tipo de nodo
        node_types = {}
        for node, data in self.G.nodes(data=True):
            node_type = data.get('node_type', 'unknown')
            node_types[node_type] = node_types.get(node_type, 0) + 1
        
        stats['node_types'] = node_types
        
        return stats
    
    def centrality_analysis(self):
        """Analiza medidas de centralidad"""
        crypto_nodes = [n for n in self.G.nodes() if self.G.nodes[n].get('node_type') == 'crypto']
        subgraph = self.G.subgraph(crypto_nodes)
        
        # Calcular diferentes medidas de centralidad
        degree_cent = nx.degree_centrality(subgraph)
        betweenness_cent = nx.betweenness_centrality(subgraph, k=50)  # k para aproximación
        closeness_cent = nx.closeness_centrality(subgraph)
        
        # Top 10 nodos por cada medida
        top_degree = sorted(degree_cent.items(), key=lambda x: x[1], reverse=True)[:10]
        top_betweenness = sorted(betweenness_cent.items(), key=lambda x: x[1], reverse=True)[:10]
        top_closeness = sorted(closeness_cent.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            'top_degree': top_degree,
            'top_betweenness': top_betweenness,
            'top_closeness': top_closeness
        }
    
    def community_detection(self):
        """Detecta comunidades en el grafo"""
        # Usar solo nodos crypto para detección de comunidades
        crypto_nodes = [n for n in self.G.nodes() if self.G.nodes[n].get('node_type') == 'crypto']
        subgraph = self.G.subgraph(crypto_nodes)
        
        # Aplicar algoritmo de Louvain
        communities = nx.community.greedy_modularity_communities(subgraph)
        
        # Calcular modularidad
        modularity = nx.community.modularity(subgraph, communities)
        
        return {
            'num_communities': len(communities),
            'modularity': modularity,
            'community_sizes': [len(c) for c in communities]
        }

# ============================================
# 5. VISUALIZACIÓN
# ============================================

class GraphVisualizer:
    """Clase para visualizar el grafo"""
    
    def __init__(self, G):
        self.G = G
        
    def plot_degree_distribution(self):
        """Grafica la distribución de grados"""
        degrees = [d for n, d in self.G.degree()]
        
        plt.figure(figsize=(10, 6))
        plt.hist(degrees, bins=50, edgecolor='black', alpha=0.7)
        plt.xlabel('Grado')
        plt.ylabel('Frecuencia')
        plt.title('Distribución de Grados del Grafo')
        plt.yscale('log')
        plt.grid(True, alpha=0.3)
        plt.show()
    
    def plot_interactive_graph(self, sample_size=100):
        """Crea una visualización interactiva del grafo"""
        # Tomar una muestra para visualización
        crypto_nodes = [n for n in self.G.nodes() if self.G.nodes[n].get('node_type') == 'crypto']
        sample_nodes = np.random.choice(crypto_nodes, min(sample_size, len(crypto_nodes)), replace=False)
        
        # Añadir algunos exchanges y blockchains
        exchange_nodes = [n for n in self.G.nodes() if self.G.nodes[n].get('node_type') == 'exchange'][:5]
        blockchain_nodes = [n for n in self.G.nodes() if self.G.nodes[n].get('node_type') == 'blockchain'][:5]
        
        all_sample = list(sample_nodes) + exchange_nodes + blockchain_nodes
        subgraph = self.G.subgraph(all_sample)
        
        # Calcular layout
        pos = nx.spring_layout(subgraph, k=1, iterations=50)
        
        # Preparar datos para Plotly
        edge_trace = []
        for edge in subgraph.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_trace.append(go.Scatter(
                x=[x0, x1, None],
                y=[y0, y1, None],
                mode='lines',
                line=dict(width=0.5, color='#888'),
                hoverinfo='none'
            ))
        
        # Nodos
        node_x = []
        node_y = []
        node_text = []
        node_colors = []
        
        color_map = {
            'crypto': '#1f77b4',
            'exchange': '#ff7f0e',
            'blockchain': '#2ca02c'
        }
        
        for node in subgraph.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            
            node_data = subgraph.nodes[node]
            node_type = node_data.get('node_type', 'unknown')
            node_colors.append(color_map.get(node_type, '#000'))
            
            text = f"{node_data.get('name', node)}<br>"
            text += f"Type: {node_type}<br>"
            if node_type == 'crypto':
                text += f"Category: {node_data.get('category', 'N/A')}<br>"
                text += f"Market Cap Rank: {node_data.get('rank', 'N/A')}"
            
            node_text.append(text)
        
        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode='markers',
            hoverinfo='text',
            text=node_text,
            marker=dict(
                color=node_colors,
                size=10,
                line_width=2
            )
        )
        
        # Crear figura
        fig = go.Figure(data=edge_trace + [node_trace],
                       layout=go.Layout(
                           title='Red del Mercado de Criptomonedas',
                           showlegend=False,
                           hovermode='closest',
                           margin=dict(b=0, l=0, r=0, t=40),
                           xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)
                       ))
        
        return fig
    
    def plot_category_comparison(self, df):
        """Compara estadísticas por categoría"""
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Market Cap por Categoría', 'Volumen por Categoría',
                          'Distribución de Liquidez', 'Top 10 Proyectos por Market Cap')
        )
        
        # Market Cap por categoría
        mcap_by_cat = df.groupby('category')['market_cap'].sum()
        fig.add_trace(
            go.Bar(x=mcap_by_cat.index, y=mcap_by_cat.values, name='Market Cap'),
            row=1, col=1
        )
        
        # Volumen por categoría
        vol_by_cat = df.groupby('category')['total_volume'].sum()
        fig.add_trace(
            go.Bar(x=vol_by_cat.index, y=vol_by_cat.values, name='Volume'),
            row=1, col=2
        )
        
        # Distribución de liquidez
        for category in df['category'].unique():
            cat_data = df[df['category'] == category]['liquidity_score']
            fig.add_trace(
                go.Box(y=cat_data, name=category),
                row=2, col=1
            )
        
        # Top 10 proyectos
        top10 = df.nsmallest(10, 'market_cap_rank')[['symbol', 'market_cap']]
        fig.add_trace(
            go.Bar(x=top10['symbol'], y=top10['market_cap'], name='Top 10'),
            row=2, col=2
        )
        
        fig.update_layout(height=800, showlegend=False, title_text="Análisis por Categorías")
        return fig

# ============================================
# 6. GENERADOR DE DATOS SINTÉTICOS
# ============================================

class SyntheticDataGenerator:
    """Genera datos sintéticos para alcanzar 1000+ nodos"""
    
    @staticmethod
    def generate_synthetic_coins(num_coins=1100):
        """Genera datos sintéticos de criptomonedas"""
        
        categories = ['AI', 'GAMING', 'RWA', 'MEME']
        category_distribution = [0.32, 0.36, 0.14, 0.18]  # Para alcanzar los números requeridos
        
        data = []
        
        for i in range(num_coins):
            category = np.random.choice(categories, p=category_distribution)
            
            # Generar características basadas en la categoría
            if category == 'AI':
                base_mcap = np.random.lognormal(20, 2)
                volatility = 0.8
            elif category == 'GAMING':
                base_mcap = np.random.lognormal(19, 2.5)
                volatility = 0.9
            elif category == 'RWA':
                base_mcap = np.random.lognormal(21, 1.5)
                volatility = 0.5
            else:  # MEME
                base_mcap = np.random.lognormal(18, 3)
                volatility = 1.2
            
            coin = {
                'id': f'coin_{i:04d}',
                'symbol': f'TOK{i:04d}',
                'name': f'Token {i:04d}',
                'category': category,
                'current_price': np.random.lognormal(0, 2),
                'market_cap': base_mcap,
                'market_cap_rank': i + 1,
                'total_volume': base_mcap * np.random.uniform(0.01, 0.5),
                'circulating_supply': np.random.uniform(1e6, 1e12),
                'total_supply': np.random.uniform(1e6, 1e15),
                'max_supply': np.random.choice([np.random.uniform(1e6, 1e15), None], p=[0.7, 0.3]),
                'price_change_percentage_24h': np.random.normal(0, volatility * 10),
                'ath': np.random.lognormal(2, 2),
                'ath_change_percentage': np.random.uniform(-99, 1000),
                'atl': np.random.lognormal(-2, 1),
                'roi': np.random.choice([np.random.normal(0, 100), None], p=[0.6, 0.4]),
                'last_updated': datetime.now().isoformat()
            }
            
            data.append(coin)
        
        return pd.DataFrame(data)

# ============================================
# 7. EXPORTADOR DE RESULTADOS
# ============================================

class ResultExporter:
    """Exporta resultados y grafos"""    
    
    def __init__(self, G, df, stats):
        self.G = G
        self.df = df
        self.stats = stats

    @staticmethod
    def _to_py_scalar(v):
    # Convierte escalares de NumPy a nativos de Python
        if isinstance(v, np.generic):
         return v.item()
        return v

    def sanitize_graph_attributes(self, G):
    # Nodos
        for _, data in G.nodes(data=True):
            for k, v in list(data.items()):
                data[k] = self._to_py_scalar(v)
    # Aristas
        for _, _, data in G.edges(data=True):
            for k, v in list(data.items()):
                data[k] = self._to_py_scalar(v)
    
    def export_to_files(self, base_path='./output/'):
        """Exporta todos los resultados a archivos"""
        import os
        
        # Crear directorio si no existe
        os.makedirs(base_path, exist_ok=True)
        
        self.sanitize_graph_attributes(self.G)
        
        # Exportar grafo
        nx.write_gexf(self.G, f'{base_path}crypto_network.gexf')
        nx.write_graphml(self.G, f'{base_path}crypto_network.graphml')
        
        # Exportar datos
        self.df.to_csv(f'{base_path}crypto_data.csv', index=False)
        
        # Exportar estadísticas
        with open(f'{base_path}network_stats.json', 'w') as f:
            json.dump(self.stats, f, indent=2, default=str)
        
        # Exportar lista de aristas
        edges_df = nx.to_pandas_edgelist(self.G)
        edges_df.to_csv(f'{base_path}edges.csv', index=False)
        
        print(f"Resultados exportados en {base_path}")
    

# ============================================
# 8. PIPELINE PRINCIPAL
# ============================================

class CryptoGraphPipeline:
    """Pipeline completo de análisis"""
    
    def __init__(self):
        self.df = None
        self.G = None
        self.stats = None
        
    def run_complete_analysis(self):
        """Ejecuta el análisis completo"""
        
        print("=" * 60)
        print("ANÁLISIS DEL MERCADO DE CRIPTOMONEDAS CON TEORÍA DE GRAFOS")
        print("=" * 60)
        
        # 1. Recolección de datos
        print("\n1. RECOLECCIÓN DE DATOS")
        print("-" * 30)
        
        # Para demostración, usar datos sintéticos
        # En producción, descomentar las siguientes líneas para usar API real:
        # collector = CryptoDataCollector()
        # self.df = collector.collect_all_data()
        
        generator = SyntheticDataGenerator()
        self.df = generator.generate_synthetic_coins(1100)
        print(f"✓ {len(self.df)} criptomonedas recolectadas")
        
        # 2. Procesamiento de datos
        print("\n2. PROCESAMIENTO DE DATOS")
        print("-" * 30)
        processor = DataProcessor(self.df)
        self.df = processor.clean_data()
        print(f"✓ Datos procesados y limpiados")
        print(f"  - Categorías: {self.df['category'].value_counts().to_dict()}")
        
        # 3. Construcción del grafo
        print("\n3. CONSTRUCCIÓN DEL GRAFO")
        print("-" * 30)
        builder = CryptoGraphBuilder(self.df)
        self.G = builder.build_graph()
        
        # 4. Análisis del grafo
        print("\n4. ANÁLISIS DEL GRAFO")
        print("-" * 30)
        analyzer = GraphAnalyzer(self.G)
        
        # Estadísticas básicas
        basic_stats = analyzer.basic_stats()
        print(f"✓ Estadísticas básicas:")
        print(f"  - Nodos totales: {basic_stats['num_nodes']}")
        print(f"  - Aristas totales: {basic_stats['num_edges']}")
        print(f"  - Densidad: {basic_stats['density']:.4f}")
        print(f"  - Grado promedio: {basic_stats['avg_degree']:.2f}")
        print(f"  - Componentes conexos: {basic_stats['num_components']}")
        print(f"  - Distribución de nodos: {basic_stats['node_types']}")
        
        # Análisis de centralidad
        centrality = analyzer.centrality_analysis()
        print(f"\n✓ Análisis de centralidad completado")
        print(f"  - Top 3 por grado: {[n[0][:20] for n in centrality['top_degree'][:3]]}")
        
        # Detección de comunidades
        communities = analyzer.community_detection()
        print(f"\n✓ Detección de comunidades:")
        print(f"  - Comunidades detectadas: {communities['num_communities']}")
        print(f"  - Modularidad: {communities['modularity']:.4f}")
        print(f"  - Tamaños: {sorted(communities['community_sizes'], reverse=True)[:5]}")
        
        self.stats = {
            'basic': basic_stats,
            'centrality': centrality,
            'communities': communities
        }
        
        # 5. Visualización
        print("\n5. VISUALIZACIÓN")
        print("-" * 30)
        visualizer = GraphVisualizer(self.G)
        
        # Distribución de grados
        print("✓ Generando distribución de grados...")
        visualizer.plot_degree_distribution()
        
        # Grafo interactivo
        print("✓ Generando visualización interactiva...")
        fig_graph = visualizer.plot_interactive_graph(sample_size=150)
        fig_graph.write_html('crypto_network_interactive.html')
        print("  - Guardado en: crypto_network_interactive.html")
        
        # Comparación por categorías
        print("✓ Generando análisis por categorías...")
        fig_categories = visualizer.plot_category_comparison(self.df)
        fig_categories.write_html('category_analysis.html')
        print("  - Guardado en: category_analysis.html")
        
        # 6. Exportación de resultados
        print("\n6. EXPORTACIÓN DE RESULTADOS")
        print("-" * 30)
        exporter = ResultExporter(self.G, self.df, self.stats)
        exporter.export_to_files('./output/')
        
        print("\n" + "=" * 60)
        print("ANÁLISIS COMPLETADO EXITOSAMENTE")
        print("=" * 60)
        
        return self.G, self.df, self.stats

# ============================================
# 9. FUNCIONES DE UTILIDAD
# ============================================

def calculate_correlation_matrix(df, price_column='current_price'):
    """Calcula matriz de correlación de precios"""
    # Pivotar datos para tener precios por timestamp
    # Esta es una versión simplificada
    pivot_df = df.pivot_table(values=price_column, index='id', aggfunc='first')
    correlation_matrix = pivot_df.T.corr()
    return correlation_matrix

def find_arbitrage_opportunities(G):
    """Encuentra oportunidades de arbitraje entre exchanges"""
    opportunities = []
    
    crypto_nodes = [n for n in G.nodes() if G.nodes[n].get('node_type') == 'crypto']
    
    for crypto in crypto_nodes[:50]:  # Limitar para demostración
        exchanges = []
        for neighbor in G.neighbors(crypto):
            if G.nodes[neighbor].get('node_type') == 'exchange':
                edge_data = G.get_edge_data(crypto, neighbor)
                exchanges.append({
                    'exchange': neighbor,
                    'weight': edge_data.get('weight', 0)
                })
        
        if len(exchanges) > 1:
            # Simular diferencia de precios
            price_diff = max([e['weight'] for e in exchanges]) - min([e['weight'] for e in exchanges])
            if price_diff > 0.05:  # 5% de diferencia
                opportunities.append({
                    'crypto': crypto,
                    'exchanges': exchanges,
                    'potential_profit': price_diff
                })
    
    return opportunities

def identify_influential_nodes(G, top_n=20):
    """Identifica los nodos más influyentes del grafo"""
    
    # Calcular PageRank
    pagerank = nx.pagerank(G, weight='weight')
    
    # Filtrar solo nodos crypto
    crypto_pagerank = {k: v for k, v in pagerank.items() 
                      if G.nodes[k].get('node_type') == 'crypto'}
    
    # Ordenar y retornar top N
    top_nodes = sorted(crypto_pagerank.items(), key=lambda x: x[1], reverse=True)[:top_n]
    
    return top_nodes

# ============================================
# 10. FUNCIÓN MAIN
# ============================================

def main():
    """Función principal"""
    
    # Crear y ejecutar pipeline
    pipeline = CryptoGraphPipeline()
    G, df, stats = pipeline.run_complete_analysis()
    
    # Análisis adicionales
    print("\n" + "=" * 60)
    print("ANÁLISIS ADICIONALES")
    print("=" * 60)
    
    # Nodos influyentes
    print("\n✓ Nodos más influyentes (PageRank):")
    influential = identify_influential_nodes(G, top_n=10)
    for i, (node, score) in enumerate(influential, 1):
        print(f"  {i}. {node}: {score:.6f}")
    
    # Oportunidades de arbitraje
    print("\n✓ Oportunidades de arbitraje detectadas:")
    arbitrage = find_arbitrage_opportunities(G)
    print(f"  - Total oportunidades: {len(arbitrage)}")
    if arbitrage:
        print(f"  - Mayor diferencia: {max([a['potential_profit'] for a in arbitrage]):.2%}")
    
    print("\n" + "=" * 60)
    print("Todos los archivos han sido generados exitosamente.")
    print("Revisa la carpeta './output/' para los resultados exportados.")
    print("=" * 60)
    
    return G, df, stats

# Ejecutar si es el script principal
if __name__ == "__main__":
    G, df, stats = main()