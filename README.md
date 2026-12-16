<p align="center">
  <img src="geoterrain_qgis/icon.png" width="100" alt="Ícone GeoTerrain: curvas de nível">
</p>

<h1 align="center">GeoTerrain</h1>

<p align="center"><strong>Análise e visualização do terreno no QGIS</strong><br>
Terrain analysis &amp; elevation modelling</p>

<p align="center">
  <a href="https://github.com/lg1811/GeoTerrain-QGIS/releases"><b>Versão 0.5.0 — experimental</b></a>
  &nbsp;·&nbsp; QGIS 3.44.x
  &nbsp;·&nbsp; <a href="LICENSE">GPL-2.0-or-later</a>
</p>

<p align="center">
  <a href="#galeria-de-imagens">Galeria</a> ·
  <a href="#funcionalidades">Funcionalidades</a> ·
  <a href="#instalação">Instalação</a> ·
  <a href="#como-usar">Como usar</a> ·
  <a href="#testes-e-limitações">Testes e limitações</a> ·
  <a href="#english">English</a>
</p>

---

## Sobre

GeoTerrain reúne ferramentas para explorar modelos digitais de elevação (MDE) no QGIS. Em uma interface em português, é possível calcular indicadores altimétricos, criar mapas temáticos e extrair perfis topográficos. Foi desenvolvido com Python, PyQGIS e os algoritmos de processamento do QGIS/GDAL.

## Galeria de imagens

Capturas da interface real do GeoTerrain **v0.5.0**, usando o MDE de João Pessoa (PB).

### Estatísticas altimétricas

<p align="center">
  <a href="docs/screenshots/estatisticas.webp"><img src="docs/screenshots/estatisticas.webp" width="900" alt="GeoTerrain: estatísticas e histograma de elevações de João Pessoa"></a>
</p>

### Ferramentas e perfil topográfico

<table>
  <tr>
    <th width="50%">Mapas temáticos</th>
    <th width="50%">Perfil topográfico</th>
  </tr>
  <tr>
    <td><a href="docs/screenshots/mapas-tematicos.webp"><img src="docs/screenshots/mapas-tematicos.webp" width="450" alt="Painel de produtos cartográficos"></a></td>
    <td><a href="docs/screenshots/perfil-topografico.webp"><img src="docs/screenshots/perfil-topografico.webp" width="450" alt="Perfil topográfico com 201 amostras em João Pessoa"></a></td>
  </tr>
  <tr>
    <td>Hipsometria, declividade, relevo sombreado, orientação e curvas de nível.</td>
    <td>Perfil de demonstração com 19,008 km de comprimento plano e 201 amostras válidas.</td>
  </tr>
</table>

*Clique nas capturas para visualizar em tamanho original.*

## Exemplo cartográfico — João Pessoa, PB

Produtos de demonstração gerados durante os testes de desenvolvimento, com dados públicos do Copernicus GLO-30 e limite municipal do IBGE. Sistema de referência: SIRGAS 2000 / UTM 25S (EPSG:31985).

<table>
  <tr>
    <th width="50%">Hipsometria</th>
    <th width="50%">Classes de declividade</th>
  </tr>
  <tr>
    <td><a href="docs/screenshots/hipsometria.webp"><img src="docs/screenshots/hipsometria.webp" width="400" alt="Mapa hipsométrico de João Pessoa em rampa verde a ocre"></a></td>
    <td><a href="docs/screenshots/classes-declividade.png"><img src="docs/screenshots/classes-declividade.png" width="400" alt="Mapa de classes de declividade de João Pessoa"></a></td>
  </tr>
  <tr>
    <td>Altitudes representadas por rampa contínua: valores baixos em verde, altos em ocre e marrom.</td>
    <td>Intervalos ilustrativos (%): 0–&lt;3, 3–&lt;8, 8–&lt;20, 20–&lt;45, 45–&lt;75 e ≥75. Não são classes de risco.</td>
  </tr>
  <tr>
    <th>Orientação de vertentes</th>
    <th>Relevo sombreado</th>
  </tr>
  <tr>
    <td><a href="docs/screenshots/orientacao-vertentes.webp"><img src="docs/screenshots/orientacao-vertentes.webp" width="400" alt="Mapa de orientação de vertentes de João Pessoa por direções de bússola"></a></td>
    <td><a href="docs/screenshots/relevo-sombreado.webp"><img src="docs/screenshots/relevo-sombreado.webp" width="400" alt="Mapa de relevo sombreado de João Pessoa em escala de cinza"></a></td>
  </tr>
  <tr>
    <td>Azimutes de 0–360°, coloridos por direção cardinal e intercardinal.</td>
    <td>Iluminação simulada, azimute 315° e elevação solar 45°.</td>
  </tr>
</table>

*Imagens ilustrativas para documentação do software; não são mapas cartográficos finais para uso técnico. Consulte dados, legenda completa, escala e critérios analíticos no QGIS antes de interpretar os resultados.*

**Créditos das imagens e dados de demonstração:** produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

As organizações responsáveis pelo programa Copernicus por lei ou delegação não assumem responsabilidade pelo uso do Copernicus WorldDEM-30. Consulte as [condições de uso e atribuição](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM). Limite municipal: [IBGE](https://servicodados.ibge.gov.br/api/docs/malhas).

## Funcionalidades

| Ferramenta | Resultado |
| --- | --- |
| **Estatísticas altimétricas** | Altitudes mínima, máxima e média, amplitude, desvio padrão e histograma |
| **Hipsometria** | Rampa de altitudes aplicada a uma cópia visual do MDE; exportação QML |
| **Declividade** | Rasters em porcentagem e graus, com simbologia automática |
| **Classes de declividade** | Seis intervalos demonstrativos de inclinação |
| **Relevo sombreado** | GeoTIFF com iluminação simulada |
| **Orientação de vertentes** | Azimute com simbologia circular por direção |
| **Curvas de nível** | Linhas em GeoPackage, com equidistância ajustável |
| **Perfil topográfico** | Gráfico, indicadores e amostras exportáveis em CSV |

## Instalação

**Requisitos:** QGIS 3.44.x com o provedor GDAL do Processamento habilitado. Os testes iniciais ocorreram em Windows, no QGIS 3.44.11.

1. Acesse [Releases](https://github.com/lg1811/GeoTerrain-QGIS/releases) e baixe o arquivo `GeoTerrain_0.5.0.zip`.
2. No QGIS, abra **Complementos → Gerenciar e instalar complementos → Instalar a partir do ZIP**.
3. Selecione o arquivo baixado e instale.
4. Abra o GeoTerrain pelo ícone na barra de ferramentas ou pelo menu Complementos.

> A v0.5.0 é uma pré-release experimental, destinada a testes e validação.

## Como usar

1. Carregue um MDE válido com valores de elevação em metros no QGIS.
2. No GeoTerrain, escolha o modelo e a banda correspondente, e confirme as unidades verticais.
3. Na aba **Estatísticas**, calcule o resumo e o histograma. A opção **Todos os pixels** solicita leitura integral conforme o provedor; a amostragem é o padrão.
4. Na aba **Mapas temáticos**, selecione o produto cartográfico e o local de saída quando solicitado.
5. Na aba **Perfil topográfico**, escolha uma camada de linha simples com SRC válido. Se ela possuir várias feições, selecione exatamente uma antes de abrir o plugin.

Para declividade, classes, relevo sombreado, orientação e perfil, utilize um SRC projetado com unidades horizontais em metros.

A exportação CSV usa UTF-8, ponto e vírgula e vírgula decimal. A simbologia não altera os valores numéricos dos rasters. Salve o projeto QGIS ou um estilo QML para reutilizar sua configuração visual. Use nomes de saída novos para preservar resultados anteriores.

## Testes e limitações

### Validação inicial

Durante o desenvolvimento, foram utilizados dois conjuntos de teste:

| Modelo | Verificação |
| --- | --- |
| Raster sintético (100 × 100 células) | Altitudes de 100 a 248,50 m; média de 174,25 m; declividade de aproximadamente 11,18% (6,38°) |
| Copernicus GLO-30 — João Pessoa, PB | Histograma, produtos cartográficos e perfil com 201 amostras válidas; MDE recortado ao limite municipal e reprojetado para SIRGAS 2000 / UTM 25S (EPSG:31985) |

O pacote 0.5.0 foi verificado e instalado no QGIS 3.44.11. Não se trata de uma certificação de precisão ou compatibilidade universal.

**Fontes dos dados usados nos testes:** [Copernicus DEM](https://registry.opendata.aws/copernicus-dem/) e [malhas municipais do IBGE](https://servicodados.ibge.gov.br/api/docs/malhas). Os arquivos de dados de teste não acompanham o plugin. Respeite suas condições de uso e atribuição.

### Limitações importantes

- O GeoTerrain não constitui ferramenta de avaliação de risco geológico, hidrológico ou de engenharia.
- Modelos digitais de superfície podem refletir vegetação e edificações, além de erros e limitações de resolução.
- As classes de inclinação são demonstrativas, não uma classificação normativa.
- Os perfis utilizam distâncias planas e amostragem ao longo de uma linha. NoData produz lacunas.
- Os processamentos podem demorar com rasters extensos. Valide parâmetros, qualidade do MDE, SRC e resultados.

## English

GeoTerrain is an experimental QGIS plugin for terrain analysis. It provides elevation statistics, histograms, hypsometric mapping, slope analysis, slope classification, hillshade, aspect, contours, topographic profiles, and CSV/QML export.

**Requirements:** QGIS 3.44.x with the GDAL Processing provider enabled; an elevation raster in meters. Use a suitable metric projected CRS for slope, aspect, hillshade and profile tools. Profiles require a simple line feature.

Download the plugin ZIP from [Releases](https://github.com/lg1811/GeoTerrain-QGIS/releases) and install through the QGIS Plugin Manager. The interface is currently in Brazilian Portuguese. Outputs do not alter the source DEM. CSVs use semicolons and decimal commas. Statistics may be approximate depending on settings and provider. Slope intervals are illustrative, not hazard or engineering classes. Validate all analytical results before use.

## Suporte e contribuição

Encontrou um erro ou tem uma sugestão? Abra uma [issue](https://github.com/lg1811/GeoTerrain-QGIS/issues) com a versão do QGIS, o sistema operacional, os passos para reproduzir e a mensagem de erro, se houver. Não inclua dados privados ou credenciais.

## Licença

O código do plugin está licenciado em GPL-2.0-or-later — consulte [LICENSE](LICENSE). As fontes de dados de terceiros mantêm suas próprias condições de uso e atribuição. O software é disponibilizado sem garantia.

---

<p align="center"><strong>Leticia Gomes de Andrade Lucena</strong><br>
Desenvolvimento e manutenção · GeoTerrain</p>
