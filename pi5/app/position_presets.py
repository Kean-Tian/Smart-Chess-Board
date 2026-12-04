"""Normal-product position catalog; add entries here, never special-case gameplay."""
# 提供并验证内置布局。
from board_game import Game

STANDARD_FEN = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'
PRESETS = (
    {'id': 'standard', 'name': 'Standard Starting Position',
     'description': 'The standard chess starting position.', 'fen': STANDARD_FEN},
    {'id': 'basic-knight', 'name': 'Basic Knight Practice',
     'description': 'Practice knight movement and basic chess rules with widely spaced pieces.',
     'fen': 'K6k/8/8/8/8/8/P7/6N1 w - - 0 1'},
)


# 用正式棋规库检查这个 FEN。
def validate_position(fen):
    """Same validated native initialization used by GameSession.prepare(fen=...)."""
    with Game(fen=fen) as game:
        return {'fen': game.fen(), 'status': game.status()}
