# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-2.0-or-later
import csv
import math
from pathlib import Path

from qgis.core import (
    Qgis, QgsProject, QgsRasterLayer, QgsVectorLayer,
    QgsRectangle, QgsGeometry, QgsPointXY, QgsCoordinateTransform,
    QgsColorRampShader, QgsRasterShader, QgsSingleBandPseudoColorRenderer,
    QgsPalettedRasterRenderer, QgsApplication, QgsLineSymbol
)
from qgis.PyQt.QtCore import Qt, QPointF, QRectF
from qgis.PyQt.QtGui import QColor, QPainter, QPen, QPixmap, QIcon, QPainterPath, QLinearGradient
from qgis.PyQt.QtWidgets import (
    QAction, QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLabel, QComboBox, QSpinBox, QCheckBox, QPushButton,
    QTabWidget, QWidget, QMessageBox, QFileDialog, QApplication,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QGroupBox, QGridLayout, QFrame, QScrollArea, QDoubleSpinBox, QSizePolicy
)

# Classes operacionais demonstrativas; nao sao zoneamento de risco.
CLASSES = [
    (1, 0, 3, "#b9dfbf", "0–<3% | muito suave"),
    (2, 3, 8, "#78b99a", "3–<8% | suave"),
    (3, 8, 20, "#e8d38b", "8–<20% | moderada"),
    (4, 20, 45, "#e8a15b", "20–<45% | acentuada"),
    (5, 45, 75, "#bd6b48", "45–<75% | muito acentuada"),
    (6, 75, "inf", "#744563", "≥75% | extrema"),
]


def fmt(value, digits=2):
    # Português brasileiro: sem separador de milhares, vírgula decimal.
    return f"{value:.{digits}f}".replace(".", ",")


def asset(name):
    return str(Path(__file__).parent / name)


# Rampa de inclinação: limites fixos e correspondência percentual/graus.
# As cores são somente representação, sem modificar os pixels.
def slope_items(percent):
    stops = [
        (0, "#d9edcc"), (3, "#b9dfbf"), (8, "#78b99a"),
        (20, "#e8d38b"), (45, "#df9b59"), (75, "#744563"),
    ]
    items=[]
    for threshold,color in stops:
        value=threshold if percent else math.degrees(math.atan(threshold/100.0))
        label=fmt(value,0 if percent else 1)+("%" if percent else "°")
        if threshold==75:
            label="≥"+label
        items.append((value,color,label))
    return items


# Distribuição circular: o norte tem a mesma cor perto de 0 e de 360 graus.
ASPECT_ITEMS = [
    (22.5, "#315b90", "N • 0–22,5°"),
    (67.5, "#328e9a", "NE • >22,5–67,5°"),
    (112.5, "#78b89b", "L • >67,5–112,5°"),
    (157.5, "#c9cf73", "SE • >112,5–157,5°"),
    (202.5, "#e7b052", "S • >157,5–202,5°"),
    (247.5, "#ce7e46", "SO • >202,5–247,5°"),
    (292.5, "#b56374", "O • >247,5–292,5°"),
    (337.5, "#8374ab", "NO • >292,5–337,5°"),
    (360, "#315b90", "N • >337,5–360°"),
]


def color_raster(layer, kind):
    if kind=="aspect":
        items=ASPECT_ITEMS
        lower,upper=0,360
        method=Qgis.ShaderInterpolationMethod.Discrete
    else:
        percent = kind=="percent"
        items=slope_items(percent)
        lower,upper=0,items[-1][0]
        method=Qgis.ShaderInterpolationMethod.Linear
    func=QgsColorRampShader(lower,upper)
    func.setColorRampType(method)
    # Não deixar transparentes inclinações superiores ao último marco.
    # Para orientação, limitar a faixa angular válida.
    func.setClip(kind=="aspect")
    func.setColorRampItemList([
        QgsColorRampShader.ColorRampItem(value,QColor(color),label)
        for value,color,label in items
    ])
    shader=QgsRasterShader(lower,upper)
    shader.setRasterShaderFunction(func)
    renderer=QgsSingleBandPseudoColorRenderer(layer.dataProvider(),1,shader)
    renderer.setClassificationMin(lower)
    renderer.setClassificationMax(upper)
    layer.setRenderer(renderer)
    layer.triggerRepaint()


def style_contour(layer):
    symbol=QgsLineSymbol.createSimple({
        "line_color":"#765131",
        "line_width":"0.22",
        "line_width_unit":"MM"
    })
    renderer=layer.renderer()
    if renderer and hasattr(renderer,"setSymbol"):
        renderer.setSymbol(symbol)
    layer.triggerRepaint()


def write_csv(path, rows):
    with open(path, "x", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";").writerows(rows)


class TerrainChart(QWidget):
    """Gráficos desenhados em Qt; sem dependências externas."""
    def __init__(self, kind):
        super().__init__()
        self.kind = kind
        self.samples = []
        self.bins = []
        self.bounds = (0, 1)
        self.setMinimumHeight(205)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_samples(self, samples):
        self.samples = samples
        self.update()

    def set_histogram(self, counts, lower=0, upper=1):
        self.bins = counts
        self.bounds = (lower, upper)
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor("#ffffff"))
        p.setPen(QColor("#526970"))
        valid = [(d,z) for d,z in self.samples if z is not None]
        if self.kind == "profile" and len(valid) < 2 or self.kind == "histogram" and not self.bins:
            p.drawText(self.rect(), Qt.AlignCenter, "Calcule os resultados para visualizar o gráfico.")
            return
        x0, y0 = 74, 24
        w = max(1, self.width() - x0 - 22)
        h = max(1, self.height() - y0 - 52)
        if self.kind == "profile":
            xmin, xmax = 0, self.samples[-1][0]
            lower, upper = min(z for _,z in valid), max(z for _,z in valid)
            pad = max((upper-lower)*0.08, 0.05)
            ymin, ymax = lower-pad, upper+pad
            xlabel, ylabel = "Distância horizontal (m)", "Elevação (m)"
        else:
            xmin, xmax = self.bounds
            ymin, ymax = 0, max(1, max(self.bins))*1.08
            xlabel, ylabel = "Elevação (m)", "Frequência"
        p.setPen(QColor("#526970"))
        p.drawText(QRectF(x0,2,w,18), Qt.AlignLeft | Qt.AlignVCenter, ylabel)
        for i in range(5):
            yy=y0+h*i/4
            value=ymax-(ymax-ymin)*i/4
            p.setPen(QPen(QColor("#e5edef"),1))
            p.drawLine(QPointF(x0,yy),QPointF(x0+w,yy))
            p.setPen(QColor("#526970"))
            p.drawText(QRectF(2,yy-10,x0-6,20),Qt.AlignRight|Qt.AlignVCenter,
                       fmt(value,1) if self.kind=="profile" else str(round(value)))
        p.setPen(QPen(QColor("#b9ccd0"),1))
        p.drawLine(QPointF(x0,y0+h),QPointF(x0+w,y0+h))
        p.setPen(QColor("#526970"))
        for i in range(5):
            xx=x0+w*i/4
            v=xmin+(xmax-xmin)*i/4
            p.drawText(QRectF(xx-34,y0+h+5,68,17),Qt.AlignHCenter|Qt.AlignVCenter,fmt(v,1))
        p.drawText(QRectF(x0,y0+h+24,w,18),Qt.AlignCenter,xlabel)
        if self.kind == "histogram":
            bw=w/len(self.bins)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor("#277e84"))
            for i,n in enumerate(self.bins):
                bh=h*n/ymax
                p.drawRoundedRect(QRectF(x0+i*bw+1,y0+h-bh,max(1,bw-2),bh),2,2)
        else:
            # Não une segmentos separados por NoData.
            segments=[]
            segment=[]
            for d,z in self.samples:
                if z is None:
                    if segment:
                        segments.append(segment)
                    segment=[]
                else:
                    segment.append(QPointF(x0+w*d/max(xmax,1e-9),
                                            y0+h*(ymax-z)/(ymax-ymin)))
            if segment:
                segments.append(segment)
            for seg in segments:
                if len(seg)==1:
                    p.setPen(QPen(QColor("#1d7279"),3))
                    p.drawPoint(seg[0])
                    continue
                line=QPainterPath(seg[0])
                for pt in seg[1:]:
                    line.lineTo(pt)
                fill=QPainterPath(line)
                fill.lineTo(QPointF(seg[-1].x(),y0+h))
                fill.lineTo(QPointF(seg[0].x(),y0+h))
                fill.closeSubpath()
                grad=QLinearGradient(0,y0,0,y0+h)
                grad.setColorAt(0,QColor("#9cc8c3"))
                grad.setColorAt(1,QColor("#edf7f4"))
                p.fillPath(fill,grad)
                p.setPen(QPen(QColor("#1d7279"),2.6))
                p.setBrush(Qt.NoBrush)
                p.drawPath(line)


class TerrainDialog(QDialog):
    def __init__(self, iface):
        super().__init__(iface.mainWindow())
        self.iface = iface
        self.project = QgsProject.instance()
        self.statistics = []
        self.profile = []
        self.last_hipsometry = None
        self.setWindowTitle("GeoTerrain | Análise de terreno")
        self.setWindowIcon(QIcon(asset("icon.png")))
        self.resize(850, 680)
        self.setMinimumSize(610, 470)
        self.setStyleSheet("""
            QDialog, QWidget#body { background:#f2f6f7; color:#183942; }
            QLabel, QCheckBox {color:#24434b;}
            QFrame#header { background:#123c43; border-radius:12px; }
            QLabel#brand { font-size:27px; font-weight:700; color:#ffffff; }
            QLabel#desc { font-size:12px; color:#c7e1db; }
            QLabel#version { color:#f0cc83; font-size:12px; font-weight:600; }
            QFrame#panel { background:#ffffff; border:1px solid #d6e3e3; border-radius:9px; }
            QFrame#metric { background:#ffffff; border:1px solid #d6e5e3; border-radius:8px; }
            QLabel#metricLabel { color:#526c70; font-size:11px; }
            QLabel#metricValue { color:#123c43; font-size:23px; font-weight:700; }
            QLabel#sectionTitle { color:#123c43; font-size:16px; font-weight:700; }
            QLabel#muted { color:#62777a; font-size:11px; }
            QComboBox, QSpinBox, QDoubleSpinBox { padding:6px; background:#ffffff;
                color:#183942; border:1px solid #b7cbce; border-radius:5px; }
            QPushButton { background:#1e747a; color:white; padding:9px 13px;
                border:0; border-radius:6px; font-weight:600; }
            QPushButton:hover { background:#165b61; }
            QPushButton:disabled { background:#e0e8e9; color:#788788; }
            QPushButton#secondary { background:#ffffff; color:#1e747a; border:1px solid #9dbdbf; }
            QPushButton#secondary:hover { background:#eaf4f3; }
            QPushButton#secondary:disabled { color:#9aa8a9; border-color:#e1e8e9; }
            QTabWidget::pane { border:0; background:#f2f6f7; }
            QTabBar::tab { padding:10px 14px; min-width:128px; min-height:22px;
                font-weight:600; background:#e5eeee; color:#496469;
                margin-right:4px; border-top-left-radius:7px; border-top-right-radius:7px; }
            QTabBar::tab:selected { background:#123c43; color:#ffffff; }
            QScrollArea {border:0; background:#f2f6f7;}
        """)
        root = QVBoxLayout(self)
        root.setContentsMargins(16,16,16,12)
        root.setSpacing(9)

        header=QFrame()
        header.setObjectName("header")
        head=QHBoxLayout(header)
        head.setContentsMargins(14,10,14,10)
        logo=QLabel()
        logo.setPixmap(QPixmap(asset("icon.png")).scaled(55,55,Qt.KeepAspectRatio,Qt.SmoothTransformation))
        head.addWidget(logo)
        identity=QVBoxLayout()
        identity.setSpacing(1)
        brand=QLabel("GeoTerrain")
        brand.setObjectName("brand")
        identity.addWidget(brand)
        desc=QLabel("Análise e visualização do terreno")
        desc.setObjectName("desc")
        identity.addWidget(desc)
        head.addLayout(identity,1)
        version=QLabel("0.5.0 • Experimental")
        version.setObjectName("version")
        head.addWidget(version)
        root.addWidget(header)

        source=QFrame()
        source.setObjectName("panel")
        inputs=QGridLayout(source)
        inputs.setContentsMargins(12,9,12,9)
        inputs.setColumnStretch(1,1)
        self.raster=QComboBox()
        self.band=QSpinBox()
        self.band.setMinimum(1)
        for layer in self.project.mapLayers().values():
            if isinstance(layer,QgsRasterLayer) and layer.isValid() and layer.bandCount()>0:
                self.raster.addItem(layer.name(),layer.id())
        inputs.addWidget(QLabel("Modelo de elevação"),0,0)
        inputs.addWidget(self.raster,0,1)
        inputs.addWidget(QLabel("Banda"),0,2)
        inputs.addWidget(self.band,0,3)
        self.meters=QCheckBox("Confirmo que a banda representa elevação em metros.")
        inputs.addWidget(self.meters,1,0,1,4)
        root.addWidget(source)

        tabs=QTabWidget()
        tabs.setDocumentMode(True)
        tabs.tabBar().setElideMode(Qt.ElideNone)
        tabs.tabBar().setExpanding(False)
        tabs.tabBar().setUsesScrollButtons(True)
        root.addWidget(tabs,1)

        stat_tab, stat_layout=self.page()
        top=QHBoxLayout()
        heading=QLabel("Resumo altimétrico")
        heading.setObjectName("sectionTitle")
        top.addWidget(heading)
        top.addStretch()
        self.full=QCheckBox("Todos os pixels")
        self.full.setToolTip("Pode demorar em rasters grandes; desmarcado usa amostragem.")
        top.addWidget(self.full)
        top.addWidget(self.button("Calcular",self.stats_action))
        stat_layout.addLayout(top)
        self.metrics=self.metric_grid(stat_layout,["Altitude mínima","Altitude máxima","Altitude média",
                                                   "Amplitude","Desvio padrão","Contagem do histograma"])
        chart_frame, chart_layout=self.panel()
        subtitle=QLabel("Distribuição das altitudes")
        subtitle.setObjectName("sectionTitle")
        chart_layout.addWidget(subtitle)
        self.histogram=TerrainChart("histogram")
        chart_layout.addWidget(self.histogram,1)
        self.stats_note=QLabel("Amostragem por padrão. Selecione todos os pixels para a leitura integral.")
        self.stats_note.setObjectName("muted")
        self.stats_note.setWordWrap(True)
        chart_layout.addWidget(self.stats_note)
        stat_layout.addWidget(chart_frame,1)
        self.export_stats_btn=self.button("Exportar estatísticas CSV",self.export_stats)
        self.export_stats_btn.setObjectName("secondary")
        self.export_stats_btn.setEnabled(False)
        stat_layout.addWidget(self.export_stats_btn)
        tabs.addTab(stat_tab,"Estatísticas")

        map_tab,map_layout=self.page()
        heading=QLabel("Produtos cartográficos")
        heading.setObjectName("sectionTitle")
        map_layout.addWidget(heading)
        cards=QGridLayout()
        cards.setSpacing(9)
        cards.setColumnStretch(0,1)
        cards.setColumnStretch(1,1)
        tile, self.style_btn=self.tool_tile("Hipsometria","Rampa contínua de altitudes em uma cópia do MDE.",
                                           "Criar mapa",self.hipsometry,"Exportar estilo QML",self.export_style)
        self.style_btn.setEnabled(False)
        cards.addWidget(tile,0,0)
        tile,_=self.tool_tile("Declividade","Gere o raster de inclinação em porcentagem ou graus.",
                              "Declividade (%)",lambda:self.slope(False,True),"Declividade (°)",lambda:self.slope(False,False))
        cards.addWidget(tile,0,1)
        tile,_=self.tool_tile("Classes de declividade","Seis intervalos demonstrativos, com legenda temática.",
                              "Classificar",lambda:self.slope(True,True))
        cards.addWidget(tile,1,0)
        tile,_=self.tool_tile("Relevo sombreado","Iluminação simulada: azimute 315° e altura 45°.",
                              "Gerar hillshade",lambda:self.extra_raster("hillshade"))
        cards.addWidget(tile,1,1)
        tile,_=self.tool_tile("Orientação de vertentes","Azimute de 0–360°. Áreas planas ficam sem dados.",
                              "Gerar orientação",lambda:self.extra_raster("aspect"))
        cards.addWidget(tile,2,0)
        tile, tlayout=self.panel()
        label=QLabel("Curvas de nível")
        label.setObjectName("sectionTitle")
        tlayout.addWidget(label)
        tlayout.addWidget(self.wrapped("Linhas de cotas em um GeoPackage."))
        form=QHBoxLayout()
        form.addWidget(QLabel("Equidistância (m)"))
        self.contour_interval=QDoubleSpinBox()
        self.contour_interval.setDecimals(2)
        self.contour_interval.setRange(0.1,10000)
        self.contour_interval.setValue(5)
        form.addWidget(self.contour_interval,1)
        tlayout.addLayout(form)
        tlayout.addStretch()
        tlayout.addWidget(self.button("Gerar curvas",self.contours))
        cards.addWidget(tile,2,1)
        map_layout.addLayout(cards)
        recolor=self.button("Aplicar cores aos resultados já carregados",self.recolor_existing)
        recolor.setObjectName("secondary")
        map_layout.addWidget(recolor)
        map_layout.addWidget(self.wrapped("Declividade: rampa verde–ocre–roxo. Vertentes: cores por direção. Relevo sombreado permanece em cinza."))
        map_layout.addWidget(self.wrapped("Declividade, classes, orientação e sombreamento exigem SRC projetado em metros. As classes não representam zoneamento de risco."))
        map_layout.addStretch()
        tabs.addTab(map_tab,"Mapas temáticos")

        profile_tab, profile_layout=self.page()
        panel, controls=self.panel()
        line_form=QGridLayout()
        line_form.setColumnStretch(1,1)
        self.line=QComboBox()
        for layer in self.project.mapLayers().values():
            if isinstance(layer,QgsVectorLayer) and layer.isValid() and layer.geometryType()==Qgis.GeometryType.Line:
                self.line.addItem(layer.name(),layer.id())
        self.points=QSpinBox()
        self.points.setRange(2,2000)
        self.points.setValue(201)
        line_form.addWidget(QLabel("Traçado (linha simples)"),0,0)
        line_form.addWidget(self.line,0,1)
        line_form.addWidget(QLabel("Amostras"),0,2)
        line_form.addWidget(self.points,0,3)
        line_form.addWidget(self.button("Gerar perfil",self.profile_action),0,4)
        controls.addLayout(line_form)
        controls.addWidget(self.wrapped("Selecione uma única feição de linha antes de abrir o plugin (opcional quando há apenas uma feição)."))
        profile_layout.addWidget(panel)
        self.profile_metrics=self.metric_grid(profile_layout,["Comprimento plano","Altitude mínima","Altitude máxima",
                                                              "Altitude média","Amplitude","Amostras válidas"])
        graph, g_layout=self.panel()
        graph_title=QLabel("Variação altimétrica")
        graph_title.setObjectName("sectionTitle")
        g_layout.addWidget(graph_title)
        self.chart=TerrainChart("profile")
        g_layout.addWidget(self.chart,1)
        self.profile_label=QLabel("Lacunas no gráfico representam NoData.")
        self.profile_label.setObjectName("muted")
        self.profile_label.setWordWrap(True)
        g_layout.addWidget(self.profile_label)
        profile_layout.addWidget(graph,1)
        self.export_profile_btn=self.button("Exportar perfil CSV",self.export_profile)
        self.export_profile_btn.setObjectName("secondary")
        self.export_profile_btn.setEnabled(False)
        profile_layout.addWidget(self.export_profile_btn)
        tabs.addTab(profile_tab,"Perfil topográfico")

        footer=QHBoxLayout()
        self.status=QLabel("Selecione um MDE para começar.")
        self.status.setObjectName("muted")
        self.status.setWordWrap(True)
        footer.addWidget(self.status,1)
        close=QPushButton("Fechar")
        close.setObjectName("secondary")
        close.clicked.connect(self.reject)
        footer.addWidget(close)
        root.addLayout(footer)

        self.raster.currentIndexChanged.connect(self.reset)
        self.band.valueChanged.connect(self.clear_results)
        self.meters.toggled.connect(self.clear_results)
        self.full.toggled.connect(self.clear_stats)
        self.line.currentIndexChanged.connect(self.clear_profile)
        self.points.valueChanged.connect(self.clear_profile)
        self.reset()

    def page(self):
        scroll=QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        body=QWidget()
        body.setObjectName("body")
        container=QVBoxLayout(body)
        container.setContentsMargins(4,9,5,4)
        container.setSpacing(8)
        scroll.setWidget(body)
        return scroll,container

    def panel(self):
        frame=QFrame()
        frame.setObjectName("panel")
        layout=QVBoxLayout(frame)
        layout.setContentsMargins(12,10,12,10)
        layout.setSpacing(6)
        return frame,layout

    def metric_grid(self, parent, names):
        grid=QGridLayout()
        grid.setSpacing(7)
        labels=[]
        for i,name in enumerate(names):
            box=QFrame()
            box.setObjectName("metric")
            l=QVBoxLayout(box)
            l.setContentsMargins(10,5,10,5)
            l.setSpacing(2)
            caption=QLabel(name)
            caption.setObjectName("metricLabel")
            caption.setWordWrap(True)
            val=QLabel("—")
            val.setObjectName("metricValue")
            l.addWidget(caption)
            l.addWidget(val)
            grid.addWidget(box,i//3,i%3)
            grid.setColumnStretch(i%3,1)
            labels.append(val)
        parent.addLayout(grid)
        return labels

    def tool_tile(self, title, detail, button, callback, other=None, other_callback=None):
        box,l=self.panel()
        heading=QLabel(title)
        heading.setObjectName("sectionTitle")
        l.addWidget(heading)
        l.addWidget(self.wrapped(detail))
        l.addStretch()
        l.addWidget(self.button(button,callback))
        second=None
        if other:
            second=self.button(other,other_callback)
            second.setObjectName("secondary")
            l.addWidget(second)
        return box,second

    def wrapped(self, text):
        label = QLabel(text)
        label.setWordWrap(True)
        return label

    def button(self, name, callback):
        b = QPushButton(name)
        b.clicked.connect(lambda checked=False: self.perform(callback))
        return b

    def perform(self, callback):
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            callback()
        except Exception as error:
            QMessageBox.warning(self, "GeoTerrain", str(error))
        finally:
            QApplication.restoreOverrideCursor()

    def clear_stats(self, *_):
        self.statistics = []
        for label in self.metrics:
            label.setText("—")
        self.histogram.set_histogram([])
        self.stats_note.setText("Amostragem por padrão. Selecione todos os pixels para a leitura integral.")
        self.export_stats_btn.setEnabled(False)

    def clear_profile(self, *_):
        self.profile = []
        self.chart.set_samples([])
        for label in self.profile_metrics:
            label.setText("—")
        self.export_profile_btn.setEnabled(False)
        self.profile_label.setText("Lacunas no gráfico representam NoData.")

    def clear_results(self, *_):
        self.clear_stats()
        self.clear_profile()
        self.last_hipsometry = None
        self.style_btn.setEnabled(False)

    def reset(self, *_):
        self.clear_results()
        layer = self.project.mapLayer(self.raster.currentData() or "")
        self.band.setMaximum(max(1, layer.bandCount()) if layer else 1)
        self.band.setValue(1)
        self.meters.setChecked(False)

    def get_dem(self, projected=False):
        layer = self.project.mapLayer(self.raster.currentData() or "")
        if not isinstance(layer, QgsRasterLayer) or not layer.isValid():
            raise ValueError("Carregue um MDE válido no QGIS e abra novamente o plugin.")
        if not self.meters.isChecked():
            raise ValueError("Confirme que a banda do MDE contém elevações em metros.")
        if projected and (not layer.crs().isValid() or layer.crs().isGeographic()
                          or layer.crs().mapUnits() != Qgis.DistanceUnit.Meters):
            raise ValueError("Reprojete o MDE para um SRC projetado em metros antes desta análise.")
        return layer

    def band_stats(self, layer, full=False):
        stats = layer.dataProvider().bandStatistics(
            self.band.value(), Qgis.RasterBandStatistic.All,
            QgsRectangle(), 0 if full else 100000
        )
        values = [stats.minimumValue, stats.maximumValue, stats.mean, stats.stdDev]
        if not all(math.isfinite(v) for v in values) or values[1] < values[0]:
            raise ValueError("Não foi possível obter estatísticas válidas.")
        return values

    def stats_action(self):
        self.clear_stats()
        layer = self.get_dem()
        lower, upper, mean, sd = self.band_stats(layer, self.full.isChecked())
        mode = "Todos os pixels (conforme provedor)" if self.full.isChecked() else "Amostragem (~100 mil células)"
        self.statistics = [
            ("Altitude mínima (m)", fmt(lower,3)),
            ("Altitude máxima (m)", fmt(upper,3)),
            ("Altitude média (m)", fmt(mean,3)),
            ("Amplitude altimétrica (m)", fmt(upper-lower,3)),
            ("Desvio padrão (m)", fmt(sd,3)),
            ("Método", mode),
        ]
        for label,value in zip(self.metrics,[lower,upper,mean,upper-lower,sd]):
            label.setText(fmt(value)+" m")
        self.stats_note.setText(mode)
        try:
            lo,hi=(lower,upper) if upper>lower else (lower-0.5,upper+0.5)
            hist=layer.dataProvider().histogram(
                self.band.value(), 24, lo, hi, QgsRectangle(),
                0 if self.full.isChecked() else 100000, True
            )
            counts=[int(c) for c in hist.histogramVector]
            if counts and sum(counts)>0:
                self.histogram.set_histogram(counts,lo,hi)
                self.metrics[5].setText(str(sum(counts)))
                self.statistics.append(("Contagem do histograma", str(sum(counts))))
            else:
                self.stats_note.setText(mode + " • histograma indisponível.")
        except Exception:
            self.stats_note.setText(mode + " • histograma indisponível no provedor.")
        self.export_stats_btn.setEnabled(True)
        self.status.setText("Estatísticas calculadas.")

    def save_path(self, title, filename, filt, suffix):
        path, _ = QFileDialog.getSaveFileName(self, title, filename, filt)
        if not path:
            return None
        path = Path(path)
        if path.suffix.lower() != suffix:
            path = Path(str(path) + suffix)
        if path.exists():
            raise FileExistsError("Escolha um novo nome. Arquivos existentes não são sobrescritos.")
        return str(path)

    def export_stats(self):
        if not self.statistics:
            return
        path = self.save_path("Salvar estatísticas", "estatisticas.csv", "CSV (*.csv)", ".csv")
        if path:
            write_csv(path, [("indicador", "valor")] + self.statistics)
            self.status.setText("CSV de estatísticas salvo.")

    def hipsometry(self):
        layer = self.get_dem()
        low, high, _, _ = self.band_stats(layer)
        if high <= low:
            raise ValueError("Não há variação altimétrica suficiente para criar a rampa.")
        copy = layer.clone()
        copy.setName(layer.name() + " • Hipsometria")
        colors = ["#286c68", "#68a989", "#c0d5a4", "#d6ad6c", "#825744"]
        func = QgsColorRampShader(low, high)
        func.setColorRampType(Qgis.ShaderInterpolationMethod.Linear)
        items = []
        for i, color in enumerate(colors):
            value = low + (high-low)*i/(len(colors)-1)
            items.append(QgsColorRampShader.ColorRampItem(value, QColor(color), f"{value:.1f} m"))
        func.setColorRampItemList(items)
        shader = QgsRasterShader(low, high)
        shader.setRasterShaderFunction(func)
        renderer = QgsSingleBandPseudoColorRenderer(copy.dataProvider(), self.band.value(), shader)
        renderer.setClassificationMin(low)
        renderer.setClassificationMax(high)
        copy.setRenderer(renderer)
        self.project.addMapLayer(copy)
        copy.triggerRepaint()
        self.last_hipsometry = copy.id()
        self.style_btn.setEnabled(True)
        self.status.setText("Camada hipsométrica adicionada ao projeto (valores amostrados).")

    def export_style(self):
        layer = self.project.mapLayer(self.last_hipsometry or "")
        if not layer:
            raise ValueError("Gere a hipsometria primeiro.")
        path = self.save_path("Salvar estilo", "hipsometria.qml", "Estilo QGIS (*.qml)", ".qml")
        if path:
            message, ok = layer.saveNamedStyle(path)
            if not ok:
                raise RuntimeError(message or "Não foi possível salvar o estilo.")
            self.status.setText("Estilo QML salvo.")

    def slope(self, classify, percent=True):
        import processing
        layer = self.get_dem(projected=True)
        registry = QgsApplication.processingRegistry()
        if not registry.algorithmById("gdal:slope"):
            raise RuntimeError("Ative o provedor GDAL em Processamento.")
        if classify and not registry.algorithmById("native:reclassifybytable"):
            raise RuntimeError("Algoritmo de reclassificação indisponível.")
        path = self.save_path(
            "Salvar raster", "classes_declividade.tif" if classify else ("declividade_percentual.tif" if percent else "declividade_graus.tif"),
            "GeoTIFF (*.tif)", ".tif"
        )
        if not path:
            return
        slope_params = {
            "INPUT": layer, "BAND": self.band.value(), "SCALE": 1.0,
            "AS_PERCENT": percent, "COMPUTE_EDGES": False,
            "ZEVENBERGEN": False, "OUTPUT": "TEMPORARY_OUTPUT" if classify else path
        }
        result = processing.run("gdal:slope", slope_params)["OUTPUT"]
        if classify:
            table = []
            for value, low, high, _, _ in CLASSES:
                table.extend([str(low), str(high), str(value)])
            processing.run("native:reclassifybytable", {
                "INPUT_RASTER": result, "RASTER_BAND": 1, "TABLE": table,
                "NO_DATA": 0, "RANGE_BOUNDARIES": 1,
                "NODATA_FOR_MISSING": True, "DATA_TYPE": 0, "OUTPUT": path
            })
        output = QgsRasterLayer(path, "Classes de declividade" if classify else ("Declividade (%)" if percent else "Declividade (°)"))
        if not output.isValid():
            raise RuntimeError("O raster gerado não pôde ser carregado.")
        if classify:
            styles = [QgsPalettedRasterRenderer.Class(v, QColor(c), label)
                      for v, _, _, c, label in CLASSES]
            output.setRenderer(QgsPalettedRasterRenderer(output.dataProvider(), 1, styles))
        if not classify:
            color_raster(output,"percent" if percent else "degrees")
        self.project.addMapLayer(output)
        output.triggerRepaint()
        self.status.setText("Raster gerado e adicionado ao projeto.")

    def extra_raster(self, kind):
        import processing
        layer=self.get_dem(projected=True)
        alg="gdal:"+kind
        if not QgsApplication.processingRegistry().algorithmById(alg):
            raise RuntimeError("Algoritmo GDAL indisponível no QGIS.")
        title, stem=("Relevo sombreado","relevo_sombreado") if kind=="hillshade" else ("Orientação de vertentes","orientacao_vertentes")
        path=self.save_path("Salvar raster",stem+".tif","GeoTIFF (*.tif)",".tif")
        if not path:
            return
        params={"INPUT":layer,"BAND":self.band.value(),"COMPUTE_EDGES":False,
                "ZEVENBERGEN":False,"OUTPUT":path}
        if kind=="hillshade":
            params.update({"Z_FACTOR":1.0,"SCALE":1.0,"AZIMUTH":315.0,"ALTITUDE":45.0,
                           "COMBINED":False,"MULTIDIRECTIONAL":False})
        else:
            params.update({"TRIG_ANGLE":False,"ZERO_FLAT":False})
        processing.run(alg,params)
        raster=QgsRasterLayer(path,title)
        if not raster.isValid():
            raise RuntimeError("Não foi possível carregar o GeoTIFF.")
        if kind=="aspect":
            color_raster(raster,"aspect")
        self.project.addMapLayer(raster)
        self.status.setText(title+" gerado.")

    def contours(self):
        import processing
        layer=self.get_dem()
        if not QgsApplication.processingRegistry().algorithmById("gdal:contour"):
            raise RuntimeError("Algoritmo GDAL de curvas de nível indisponível.")
        interval=self.contour_interval.value()
        path=self.save_path("Salvar curvas de nível","curvas_nivel.gpkg","GeoPackage (*.gpkg)",".gpkg")
        if not path:
            return
        processing.run("gdal:contour",{"INPUT":layer,"BAND":self.band.value(),
            "INTERVAL":interval,"FIELD_NAME":"ELEV","OFFSET":0.0,
            "CREATE_3D":False,"IGNORE_NODATA":False,"OUTPUT":path})
        vector=QgsVectorLayer(path,"Curvas de nível ("+fmt(interval)+" m)","ogr")
        if not vector.isValid():
            raise RuntimeError("Não foi possível carregar as curvas de nível.")
        style_contour(vector)
        self.project.addMapLayer(vector)
        self.status.setText("Curvas de nível adicionadas ao projeto.")

    def recolor_existing(self):
        # A camada original, o relevo sombreado e os rasters de classes
        # permanecem inalterados; só estiliza as camadas com nomes de saída.
        names={"Declividade (%)":"percent",
               "Declividade (°)":"degrees",
               "Orientação de vertentes":"aspect"}
        count=0
        for layer in self.project.mapLayers().values():
            if not layer.isValid():
                continue
            if isinstance(layer,QgsRasterLayer) and layer.name() in names:
                color_raster(layer,names[layer.name()])
            elif isinstance(layer,QgsVectorLayer) and layer.name().startswith("Curvas de nível ("):
                style_contour(layer)
            else:
                continue
            self.iface.layerTreeView().refreshLayerSymbology(layer.id())
            count+=1
        self.iface.mapCanvas().refresh()
        self.status.setText(str(count)+" camada(s) estilizada(s). Salve o projeto QGIS para manter as cores.")

    def profile_action(self):
        self.clear_profile()
        dem = self.get_dem(projected=True)
        line = self.project.mapLayer(self.line.currentData() or "")
        if not isinstance(line, QgsVectorLayer) or not line.crs().isValid():
            raise ValueError("Carregue uma camada de linha com SRC válido.")
        selected = line.selectedFeatureIds()
        if len(selected) == 1:
            feature = line.getFeature(selected[0])
        elif not selected and line.featureCount() == 1:
            feature = next(line.getFeatures())
        else:
            raise ValueError("Selecione exatamente uma feição de linha antes de abrir o plugin.")
        geom = QgsGeometry(feature.geometry())
        if geom.isNull() or geom.isEmpty() or geom.isMultipart():
            raise ValueError("Utilize uma feição de linha simples e não vazia.")
        transform = QgsCoordinateTransform(line.crs(), dem.crs(), self.project)
        geom.transform(transform)
        length = geom.length()
        if not math.isfinite(length) or length <= 0:
            raise ValueError("Linha sem comprimento válido.")
        samples = []
        provider = dem.dataProvider()
        count = self.points.value()
        for i in range(count):
            distance = length*i/(count-1)
            point = geom.interpolate(distance)
            if point.isNull() or point.isEmpty():
                value = None
            else:
                z, ok = provider.sample(QgsPointXY(point.asPoint()), self.band.value())
                value = float(z) if ok and math.isfinite(z) else None
            samples.append((distance, value))
        valid = sum(z is not None for _, z in samples)
        if valid < 2:
            raise ValueError("Menos de dois pontos válidos no MDE. Verifique a cobertura da linha.")
        self.profile = samples
        elevations=[z for _,z in samples if z is not None]
        values=[fmt(length)+" m",fmt(min(elevations))+" m",fmt(max(elevations))+" m",
                fmt(sum(elevations)/len(elevations))+" m",fmt(max(elevations)-min(elevations))+" m",
                str(valid)+"/"+str(count)]
        for label,value in zip(self.profile_metrics,values):
            label.setText(value)
        self.chart.set_samples(samples)
        self.profile_label.setText(f"Elevação (m) • {valid}/{count} amostras válidas • comprimento plano: {length:.2f} m")
        self.export_profile_btn.setEnabled(True)
        self.status.setText("Perfil topográfico gerado.")

    def export_profile(self):
        if not self.profile:
            return
        path = self.save_path("Salvar perfil", "perfil_topografico.csv", "CSV (*.csv)", ".csv")
        if path:
            rows = [("distancia_m", "elevacao_m")]
            rows.extend((fmt(d,3), "" if z is None else fmt(z,3)) for d, z in self.profile)
            write_csv(path, rows)
            self.status.setText("CSV do perfil salvo.")


class GeoTerrain:
    def __init__(self, iface):
        self.iface = iface

    def initGui(self):
        self.action = QAction(QIcon(asset("icon.png")), "Abrir GeoTerrain", self.iface.mainWindow())
        self.action.setObjectName("geoterrain_qgis_open")
        self.action.setToolTip("GeoTerrain — análise de terreno")
        self.action.triggered.connect(self.run)
        self.iface.addPluginToMenu("GeoTerrain", self.action)
        self.iface.addToolBarIcon(self.action)

    def unload(self):
        self.iface.removePluginMenu("GeoTerrain", self.action)
        self.iface.removeToolBarIcon(self.action)
        self.action.deleteLater()

    def run(self):
        dialog = TerrainDialog(self.iface)
        dialog.exec_()
