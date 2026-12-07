import os, shutil, random
from flask import Flask, render_template, request, jsonify
import chess
import chess.engine

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False

STOCKFISH_PATH = os.getenv("STOCKFISH_PATH") or shutil.which("stockfish")
ENGINE = None
if STOCKFISH_PATH:
    try:
        ENGINE = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)
    except Exception:
        ENGINE = None

def passed_pawn(board, square, color):
    file_ = chess.square_file(square)
    rank_ = chess.square_rank(square)
    enemy = not color
    for f in range(max(0, file_ - 1), min(7, file_ + 1) + 1):
        for r in range(8):
            sq = chess.square(f, r)
            if board.piece_at(sq) == chess.Piece(chess.PAWN, enemy):
                if (color == chess.WHITE and r > rank_) or (color == chess.BLACK and r < rank_):
                    return False
    return True

def style_score(board, move):
    """Small positional preferences inspired by the user's described style."""
    mover = board.turn
    b = board.copy()
    piece = b.piece_at(move.from_square)
    capture = b.is_capture(move)
    gives_check = b.gives_check(move)
    b.push(move)
    score = 0.0
    to_file, to_rank = chess.square_file(move.to_square), chess.square_rank(move.to_square)
    center = (3.5 - abs(3.5-to_file)) + (3.5 - abs(3.5-to_rank))
    if piece and piece.piece_type in (chess.KNIGHT, chess.BISHOP):
        score += center * 0.035
    if piece and piece.piece_type == chess.PAWN:
        score += center * 0.018
    if capture: score += 0.08
    if gives_check: score += 0.10
    if piece and piece.piece_type == chess.ROOK:
        if all(b.piece_at(chess.square(to_file, r)) is None for r in range(1,7)):
            score += 0.08
    for sq in b.pieces(chess.PAWN, mover):
        if passed_pawn(b, sq, mover):
            advance = chess.square_rank(sq) if mover == chess.WHITE else 7-chess.square_rank(sq)
            score += 0.018 * advance
    # Prefer castling when it is safe and available.
    if piece and piece.piece_type == chess.KING and abs(chess.square_file(move.to_square)-chess.square_file(move.from_square)) == 2:
        score += 0.12
    return score

def choose_move(board):
    legal = list(board.legal_moves)
    if not legal: return None
    if ENGINE:
        try:
            info = ENGINE.analyse(board, chess.engine.Limit(time=0.45), multipv=min(5, len(legal)))
            candidates = []
            best = None
            for item in info:
                pv = item.get("pv", [])
                if not pv: continue
                score = item["score"].pov(board.turn).score(mate_score=100000)
                if best is None: best = score
                candidates.append((score, pv[0]))
            if candidates:
                near = [m for s,m in candidates if s >= best - 110]
                return max(near, key=lambda m: style_score(board,m)) if near else candidates[0][1]
        except Exception:
            pass
    # Fallback when Stockfish is unavailable: prioritize safe, legal, positional moves.
    scored = []
    for move in legal:
        score = style_score(board, move)
        before = board.piece_at(move.from_square)
        if board.is_capture(move): score += 0.10
        if before and before.piece_type == chess.QUEEN and board.is_attacked_by(not board.turn, move.to_square):
            score -= 0.25
        scored.append((score, move))
    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[:min(3, len(scored))]
    return random.choice(top)[1]

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/api/move")
def api_move():
    data = request.get_json(silent=True) or {}
    fen = data.get("fen", chess.STARTING_FEN)
    uci = data.get("move")
    try:
        board = chess.Board(fen)
        move = chess.Move.from_uci(uci)
        if move not in board.legal_moves:
            return jsonify(error="Movimiento ilegal o posición desactualizada."), 400
        board.push(move)
        human_fen = board.fen()
        if board.is_game_over():
            return jsonify(fen=human_fen, human_fen=human_fen, game_over=True, result=board.result())
        bot_move = choose_move(board)
        if bot_move:
            bot_san = board.san(bot_move)
            board.push(bot_move)
        else:
            bot_san = None
        return jsonify(fen=board.fen(), human_fen=human_fen, game_over=board.is_game_over(),
                       result=board.result() if board.is_game_over() else None,
                       bot_move=bot_move.uci() if bot_move else None, bot_san=bot_san)
    except Exception as exc:
        return jsonify(error=f"No se pudo procesar la jugada: {exc}"), 400

@app.post("/api/new")
def new_game():
    return jsonify(fen=chess.STARTING_FEN)

@app.get("/health")
def health():
    return jsonify(status="ok", engine="Stockfish" if ENGINE else "positional fallback")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
