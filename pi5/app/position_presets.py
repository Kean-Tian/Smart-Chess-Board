"""Normal-product position catalog; add entries here, never special-case gameplay."""
from board_game import Game

STANDARD_FEN = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'
PRESETS = (
    {'id': 'standard', 'name': 'Standard Starting Position',
     'description': 'The standard chess starting position.', 'fen': STANDARD_FEN},
    {'id': 'basic-knight', 'name': 'Basic Knight Practice',
     'description': 'Practice knight movement and basic chess rules.',
     'fen': '4k3/8/8/8/8/8/4P3/4K1N1 w - - 0 1'},
)


def validate_position(fen):
    """Same validated native initialization used by GameSession.prepare(fen=...)."""
    with Game(fen=fen) as game:
        return {'fen': game.fen(), 'status': game.status()}
