"""Just enough chess for puzzles: positions from FEN, legal moves, checkmate, and the puzzle itself."""

KNIGHT = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
STRAIGHT, DIAGONAL = [(1, 0), (-1, 0), (0, 1), (0, -1)], [(1, 1), (1, -1), (-1, 1), (-1, -1)]
SLIDES = {"b": DIAGONAL, "r": STRAIGHT, "q": STRAIGHT + DIAGONAL}


def name(sq): return "abcdefgh"[sq[0]] + str(sq[1] + 1)
def square(s): return "abcdefgh".index(s[0]), int(s[1]) - 1


class Position:
    """Squares are (file, rank) from 0. White pieces are upper case, black ones lower case."""

    def __init__(self, fen):
        rows, turn, self.castling, ep = fen.split()[:4]
        self.white = turn == "w"
        self.ep = None if ep == "-" else square(ep)
        self.at = {}
        for r, row in enumerate(rows.split("/")):
            f = 0
            for ch in row:
                if ch.isdigit(): f += int(ch)
                else: self.at[f, 7 - r] = ch; f += 1

    def copy(self):
        new = object.__new__(Position)
        new.white, new.castling, new.ep, new.at = self.white, self.castling, self.ep, dict(self.at)
        return new

    def mine(self, sq): return sq in self.at and self.at[sq].isupper() == self.white

    def attacked(self, sq, by_white):
        """Can this side capture on sq?"""
        def has(f, r, kinds):
            p = self.at.get((f, r)); return p is not None and p.isupper() == by_white and p.lower() in kinds
        x, y = sq; back = -1 if by_white else 1
        if has(x - 1, y + back, "p") or has(x + 1, y + back, "p"): return True
        if any(has(x + dx, y + dy, "n") for dx, dy in KNIGHT): return True
        if any(has(x + dx, y + dy, "k") for dx, dy in STRAIGHT + DIAGONAL): return True
        for dirs, kinds in ((STRAIGHT, "rq"), (DIAGONAL, "bq")):
            for dx, dy in dirs:
                f, r = x + dx, y + dy
                while 0 <= f < 8 and 0 <= r < 8:
                    if (f, r) in self.at:
                        if has(f, r, kinds): return True
                        break
                    f += dx; r += dy
        return False

    def check(self):
        king = next(sq for sq, p in self.at.items() if p == ("K" if self.white else "k"))
        return self.attacked(king, not self.white)

    def _targets(self, sq):
        x, y = sq; kind = self.at[sq].lower()
        if kind == "p":
            up = 1 if self.white else -1
            if (x, y + up) not in self.at:
                yield x, y + up
                if y == (1 if self.white else 6) and (x, y + 2 * up) not in self.at: yield x, y + 2 * up
            for f in (x - 1, x + 1):
                t = f, y + up
                if (t in self.at and not self.mine(t)) or (t == self.ep and self.ep): yield t
        elif kind in SLIDES:
            for dx, dy in SLIDES[kind]:
                f, r = x + dx, y + dy
                while 0 <= f < 8 and 0 <= r < 8:
                    yield f, r
                    if (f, r) in self.at: break
                    f += dx; r += dy
        else:
            for dx, dy in KNIGHT if kind == "n" else STRAIGHT + DIAGONAL: yield x + dx, y + dy
            if kind == "k":
                for right, path, king_path, rook in (("K", (5, 6), (4, 5, 6), 7), ("Q", (1, 2, 3), (4, 3, 2), 0)):
                    if (right if self.white else right.lower()) in self.castling and not any((f, y) in self.at for f in path) \
                            and not any(self.attacked((f, y), not self.white) for f in king_path):
                        yield king_path[2], y

    def moves(self, start=None):
        """Legal moves as text, e.g. e2e4 or e7e8q."""
        found = []
        for sq in [start] if start else list(self.at):
            if not self.mine(sq): continue
            for t in self._targets(sq):
                if not (0 <= t[0] < 8 and 0 <= t[1] < 8) or self.mine(t): continue
                after = self.copy(); after.push(name(sq) + name(t)); after.white = self.white
                if after.check(): continue
                last = self.at[sq] in "Pp" and t[1] in (0, 7)
                found += [name(sq) + name(t) + p for p in ("qrbn" if last else ("",))]
        return found

    def push(self, move):
        a, b = square(move[:2]), square(move[2:4]); piece = self.at.pop(a); up = 1 if self.white else -1
        if piece in "Pp" and b == self.ep: self.at.pop((b[0], b[1] - up), None)
        if piece in "Kk" and abs(a[0] - b[0]) == 2:
            rook = (7, a[1]) if b[0] == 6 else (0, a[1])
            self.at[(a[0] + b[0]) // 2, a[1]] = self.at.pop(rook)
        if len(move) > 4: piece = move[4].upper() if self.white else move[4]
        self.at[b] = piece
        self.ep = (a[0], a[1] + up) if piece in "Pp" and abs(a[1] - b[1]) == 2 else None
        for corner, right in (((4, 0), "KQ"), ((4, 7), "kq"), ((7, 0), "K"), ((0, 0), "Q"), ((7, 7), "k"), ((0, 7), "q")):
            if corner in (a, b): self.castling = "".join(c for c in self.castling if c not in right)
        self.white = not self.white

    def mate(self): return self.check() and not self.moves()


class ChessPuzzle:
    """A Lichess puzzle: the first move is the opponent's, then you answer."""

    def __init__(self, ident, fen, moves, rating, themes):
        self.ident, self.rating, self.themes = ident, int(rating), themes.split()
        self.pos, self.line, self.done = Position(fen), moves.split(), 0
        self.white = not self.pos.white                 # the side you play
        self.last = self.picked = None
        self.cursor = (4, 1 if self.white else 6)
        self.mistakes = self.hints = 0

    @property
    def my_turn(self): return self.pos.white == self.white and self.done < len(self.line)

    def reply(self):
        """Play the opponent's next move."""
        self.last = self.line[self.done]; self.pos.push(self.last); self.done += 1

    def play(self, start, end):
        """Returns None (not a legal move), 'wrong', 'good' (opponent answers next) or 'win'."""
        wanted, move = self.line[self.done], name(start) + name(end)
        legal = [m for m in self.pos.moves(start) if m[:4] == move]
        if not legal: return None
        move = wanted if wanted in legal else legal[0]
        after = self.pos.copy(); after.push(move); mate = after.mate()
        if move != wanted and not mate:                 # any checkmate is right, as on Lichess
            self.mistakes += 1; return "wrong"
        self.pos, self.last, self.picked = after, move, None
        self.done = len(self.line) if mate else self.done + 1
        return "win" if self.done == len(self.line) else "good"

    def pick(self, sq):
        """Click or Enter on a square: choose a piece, or move the chosen one there."""
        self.cursor = sq
        if not self.my_turn: return None
        if self.pos.mine(sq): self.picked = None if sq == self.picked else sq; return "picked"
        if self.picked: return self.play(self.picked, sq)
        return None

    def hint(self):
        """First the piece, then the square."""
        if not self.my_turn: return
        self.hints += 1; move = self.line[self.done]
        self.picked = square(move[:2]); self.cursor = square(move[2:4]) if self.hints > 1 else self.picked
