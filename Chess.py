# # import chess
# # import chess.svg
# # from IPython.display import SVG, display


# # # board = chess.Board()

# # # # board.legal_moves  # doctest: +ELLIPSIS
# # # # <LegalMoveGenerator at ... (Nh3, Nf3, Nc3, Na3, h3, g3, f3, e3, d3, c3, ...)>
# # # chess.Move.from_uci("a8a1") in board.legal_moves
# # # # False

# # # board.push_san("e4")
# # # board.push_san("e5")

# # # board.is_checkmate()
# # # print(board)

# # # # chess.svg.board()
# # # display(SVG(chess.svg.piece(chess.Piece.from_symbol("R"))))

# # # svg = chess.svg.piece(chess.Piece.from_symbol("R"))
# # # with open("rook.svg", "w", encoding="utf-8") as f:
# # #     f.write(svg)


# # import chess
# # import chess.svg
# # import webbrowser
# # from pathlib import Path

# # svg = chess.svg.piece(chess.Piece.from_symbol("R"), size=200)
# # path = Path("rook.svg").resolve()
# # path.write_text(svg, encoding="utf-8")
# # webbrowser.open(path.as_uri())


# # from pathlib import Path
# # import subprocess
# # import chess
# # import chess.svg

# # path = Path("rook.svg").resolve()
# # path.write_text(
# #     chess.svg.piece(chess.Piece.from_symbol("R"), size=300),
# #     encoding="utf-8",
# # )

# # windows_path = subprocess.check_output(
# #     ["wslpath", "-w", str(path)], text=True
# # ).strip()

# # subprocess.Popen(["explorer.exe", windows_path])


# import sys
# from PyQt6.QtWidgets import QApplication, QMainWindow
# from PyQt6.QtSvgWidgets import QSvgWidget

# class SVGApp(QMainWindow):
#     def __init__(self):
#         super().__init__()
#         self.setWindowTitle("SVG Renderer")
#         self.setGeometry(100, 100, 400, 400)

#         # Create the SVG widget and load your file
#         svg_widget = QSvgWidget("rook.svg")
#         self.setCentralWidget(svg_widget)

# app = QApplication(sys.argv)
# window = SVGApp()
# window.show()
# sys.exit(app.exec())


# from PyQt6.QtCore import QPointF, Qt
# from PyQt6.QtWidgets import (
#     QGraphicsRectItem,
#     QGraphicsScene,
#     QGraphicsView,
#     QApplication
# )
# from PyQt6.QtGui import QBrush, QPainter, QPen, QPixmap, QPolygonF
# import sys

# app = QApplication(sys.argv)

# scene = QGraphicsScene(0, 0, 400, 200)

# rectitem = QGraphicsRectItem(0, 0, 360, 20)
# rectitem.setPos(20, 20)
# rectitem.setBrush(QBrush(Qt.GlobalColor.red))
# rectitem.setPen(QPen(Qt.GlobalColor.cyan))
# scene.addItem(rectitem)

# textitem = scene.addText("QGraphics is fun!")
# textitem.setPos(100, 100)

# scene.addPolygon(
#     QPolygonF(
#         [
#             QPointF(30, 60),
#             QPointF(270, 40),
#             QPointF(400, 200),
#             QPointF(20, 150),
#         ]),
#     QPen(Qt.GlobalColor.darkGreen),
# )



# import sys
# from PyQt6.QtWidgets import QApplication
# from PyQt6.QtSvgWidgets import QSvgWidget
# from PyQt6.QtCore import QByteArray


# from time import sleep

# # # 1. Your SVG data as a string
# # svg_data = """
# # <svg width="100" height="100" xmlns="http://www.w3.org/2000/svg">
# #     <circle cx="50" cy="50" r="40" stroke="green" stroke-width="4" fill="yellow" />
# # </svg>
# # """

# app = QApplication(sys.argv)

# # 2. Create the SVG widget
# svg_widget = QSvgWidget()

# # 3. Convert the string to bytes, then to a QByteArray, and load it
# # Note: You can load it directly into the renderer
# svg_widget.renderer().load(QByteArray(svg_data.encode('utf-8')))

# svg_widget.resize(600, 600)
# svg_widget.show()
# sleep(11)
# svg_data = chess.svg.piece(chess.Piece.from_symbol("R")) 
# svg_widget.renderer().load(QByteArray(svg_data.encode('utf-8')))
# svg_widget.show()

# sys.exit(app.exec())



# pixmap = QPixmap("cat.jpg")
# pixmapitem = scene.addPixmap(pixmap)
# pixmapitem.setPos(250, 70)

# view = QGraphicsView(scene)
# view.setRenderHint(QPainter.RenderHint.Antialiasing)
# view.show()
# app.exec()


# import sys
# import math
# from PyQt6.QtWidgets import QApplication, QVBoxLayout, QWidget
# from PyQt6.QtSvgWidgets import QSvgWidget
# from PyQt6.QtCore import QByteArray, QTimer

# class LiveSvgWindow(QWidget):
#     def __init__(self):
#         super().__init__()
#         self.angle = 0
#         self.init_ui()

#     def init_ui(self):
#         layout = QVBoxLayout(self)
        
#         # Create and add the SVG widget
#         self.svg_widget = QSvgWidget()
#         layout.addWidget(self.svg_widget)
        
#         # Set up a timer to trigger updates live
#         self.timer = QTimer(self)
#         self.timer.timeout.connect(self.update_svg_live)
#         self.timer.start(50)  # Updates every 50ms (~20 FPS)
        
#         self.resize(300, 300)
#         self.setWindowTitle("Live SVG Memory Update")

#     def update_svg_live(self):
#         # 1. Dynamically calculate new values in memory
#         self.angle += 0.05
#         cx = 100 + int(40 * math.cos(self.angle))
#         cy = 100 + int(40 * math.sin(self.angle))

#         # 2. Generate the new SVG string
#         new_svg = f"""
#         <svg width="200" height="200" xmlns="http://w3.org">
#             <rect width="100%" height="100%" fill="#222"/>
#             <circle cx="{cx}" cy="{cy}" r="20" fill="#00ffcc" />
#         </svg>
#         """

#         # 3. Load the new byte data into the renderer
#         self.svg_widget.renderer().load(QByteArray(new_svg.encode('utf-8')))
        
#         # 4. Tell PyQt to schedule a visual redraw
#         self.svg_widget.update()

# if __name__ == "__main__":
#     app = QApplication(sys.argv)
#     window = LiveSvgWindow()
#     window.show()
#     sys.exit(app.exec())


import chess

# Gives initial board state
board = chess.Board()

def printBoard():
    for char in str(board):
        print(char, end = "")
    print()    

def legalMoves():
    for move in board.legal_moves:
        print(move)

printBoard()
# legalMoves()
board.push_san("h4")
printBoard()
board.push_san("g5")
# board.push_san("h4")
printBoard()
print()
numAttackers = len(board.attackers(chess.BLACK, chess.E4))
for i in range(0,64):
    print(board.attackers(chess.WHITE, i))
    print(i)
    print("\n\n")
board.pop() 
