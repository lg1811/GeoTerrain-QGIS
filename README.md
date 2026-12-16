# GeoTerrain

**Terrain analysis • QGIS 3.44** | Versão 0.5.0 experimental

GeoTerrain é um complemento independente para facilitar a análise e a visualização
de modelos digitais de elevação no QGIS. Desenvolvido com Python, PyQGIS e os
algoritmos de processamento do QGIS/GDAL.

## Português

### Funcionalidades

| Ferramenta | Resultado |
| --- | --- |
| Estatísticas altimétricas | Mínimo, máximo, média, amplitude, desvio padrão e histograma |
| Hipsometria | Camada visual com rampa de altitudes e exportação de estilo QML |
| Declividade | Rasters percentuais e em graus, com simbologia automática |
| Classes de declividade | Seis intervalos demonstrativos de declividade (%) |
| Relevo sombreado | GeoTIFF com iluminação simulada |
| Orientação de vertentes | Azimute com simbologia circular por direção |
| Curvas de nível | GeoPackage de linhas com intervalo ajustável |
| Perfil topográfico | Gráfico, indicadores e amostras exportáveis em CSV |

### Requisitos

- QGIS 3.44.x. Testes iniciais no QGIS 3.44.11 em Windows.
- Provedor GDAL do Processamento ativo.
- Raster de elevação em metros. Para declividade, classes, sombreamento, aspecto
  e perfil, utilize um SRC projetado com unidades horizontais em metros.
- Para gerar perfis, uma feição de linha simples e com SRC válido.

### Instalação e uso

1. Baixe o ZIP da versão correspondente quando houver uma distribuição autorizada.
2. No QGIS, abra Complementos > Gerenciar e instalar complementos > Instalar a partir do ZIP.
3. Carregue o MDE, abra GeoTerrain e escolha a banda de elevação.
4. Confirme a unidade vertical. Use as abas Estatísticas, Mapas temáticos e Perfil topográfico.
5. Escolha nomes de saída novos e salve o projeto QGIS para manter a simbologia.

A opção **Todos os pixels** solicita leitura integral de acordo com o provedor.
A amostragem é o padrão e pode produzir estatísticas aproximadas.
Os CSV utilizam UTF-8, ponto e vírgula como delimitador e vírgula decimal.
A simbologia não altera valores numéricos dos rasters. Para reutilizá-la em outro
projeto, salve o estilo QML no QGIS.

### Limitações

Versão experimental: não constitui ferramenta de avaliação de risco geológico,
hidrológico ou de engenharia. O MDE pode conter erros, resolução insuficiente
e efeitos de vegetação ou edifícios se for um modelo de superfície. Os intervalos
de declividade são demonstrativos; não representam uma classificação normativa.
Perfis usam distâncias planas e amostragem ao longo de uma linha. NoData gera
lacunas nos perfis. Processamentos podem demorar em grandes áreas. Verifique
o sistema de referência, unidades, qualidade do modelo e resultados.

### Testes iniciais

- Raster sintético de 100 × 100 células: mínimo 100 m, máximo 248,50 m,
  média 174,25 m e declividade aproximadamente 11,18% (6,38°).
- Modelo público Copernicus GLO-30, recortado ao limite municipal de João Pessoa
  (IBGE) e reprojetado para SIRGAS 2000 / UTM 25S. Testados histogramas,
  mapas e perfil de 201 amostras válidas. Dados de teste não são distribuídos.
- A versão 0.5.0 reorganiza os metadados e o pacote; valide-a no QGIS antes
  de distribuir.

Fontes de dados para reproduzir o exemplo:
- Copernicus DEM: https://registry.opendata.aws/copernicus-dem/
- Limite municipal (IBGE): https://servicodados.ibge.gov.br/api/docs/malhas

Respeite as condições de uso e atribuição de cada fonte de dados.

## English

GeoTerrain is an experimental QGIS terrain-analysis plugin for elevation
statistics, histograms, hypsometry, slope, slope classes, hillshade, aspect,
contours, topographic profiles, and CSV/QML export.

**Requirements:** QGIS 3.44.x, enabled GDAL Processing provider, a valid
elevation raster with elevations in meters. Use a suitable metric projected CRS
for slope, aspect, hillshade and profile tools. For a profile, select a simple
line feature.

Install the plugin ZIP using the QGIS Plugin Manager once an authorized
distribution is available. The current interface is in Brazilian Portuguese.
Outputs do not alter the source DEM. CSV files use semicolons and comma decimals.
The sample count and statistics may be approximate depending on provider and
settings. Slope intervals are illustrative, not hazard or engineering classes.
Validate results and use appropriate data and projections.

## Maintenance

Maintainer: Leticia Gomes de Andrade Lucena.

Source and issue tracker (intended repository for this independent project):
- https://github.com/lg1811/GeoTerrain-QGIS
- https://github.com/lg1811/GeoTerrain-QGIS/issues

No project data, credentials, local user paths, or compiled Python files are
included in the distribution.

## License

GPL-2.0-or-later. See `LICENSE`. The program is provided without warranty.
This draft package is prepared privately. Public distribution is subject to
confirmation of the relevant ownership and authorization rights and final checks.
