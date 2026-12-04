"""Compose gameplay LED layers, then send only changed logical squares."""
from board_game import fen_board, square

OFF=(0,0,0)
RED=(20,0,0)
PURPLE=(20,0,20)
YELLOW=(20,20,0)


def captured_square(fen, move):
    board=fen_board(fen);a,b=square(move[:2]),square(move[2:4])
    if b in board: return b
    if board.get(a,'').lower()=='p' and a%8!=b%8:
        return b-8 if board[a]=='P' else b+8
    return None


def frame(session):
    # 困毙或棋力不足后全盘红灯，准备新局后清除。
    if (session.game_id is not None and session.result == "1/2-1/2"
            and session.reason.startswith(("Stalemate.", "Insufficient material."))):
        return (RED,) * 64
    pixels=[OFF]*64
    command=session.feedback_command.split()
    if command and command[0]=='MARK':
        a,b=map(square,command[1:3])
        if command[3]=='LEGAL':
            pixels[a]=(0,0,20);pixels[b]=(0,20,0)
        elif not (session.restore or session.ambiguous or session.paused):
            pixels[a]=pixels[b]=RED
    elif command and command[0]=='GUIDE':
        mask=int(command[1],16)
        for i in range(64):
            if mask>>i&1: pixels[i]=(0,20,0)
    if not session.active or not session.game: return tuple(pixels)
    fen=session.game.fen()
    # Check is authoritative rules-engine state, independent of temporary guidance.
    status=session.game.status()
    if status=='Check.' or status.startswith('Checkmate'):
        king='K' if fen.split()[1]=='w' else 'k'
        for i,piece in fen_board(fen).items():
            if piece==king: pixels[i]=YELLOW
    if session.fresh() and not session.paused and not session.motion_active:
        moves=[]
        if session._computer_mark and session.computer_move:
            moves.append(session.computer_move)
        if session.legal_source:
            moves.extend(m for m in session.game.legal_moves()
                         if m[:2]==session.legal_source and m[2:4] in session.legal_destinations)
        for move in moves:
            i=captured_square(fen,move)
            if i is not None: pixels[i]=PURPLE
        flash=session._capture_flash
        if flash and flash[:2]==(session.generation,fen) and session.now()<flash[3]:
            pixels[flash[2]]=PURPLE
    correction=session.board_correction()
    if correction and correction['available'] and (session.restore or session.ambiguous or session.paused):
        for name in correction['missing']+correction['unexpected']: pixels[square(name)]=RED
    # Preserve any explicit illegal-move red above lower-priority overlays.
    if command and command[0]=='MARK' and command[3]=='ILLEGAL' and not (session.restore or session.ambiguous or session.paused):
        for name in command[1:3]: pixels[square(name)]=RED
    return tuple(pixels)


def send_frame(link, desired, previous):
    known=isinstance(previous,tuple) and len(previous)==64
    if not known: link.request('LED_CLEAR',timeout=.4)
    for i,rgb in enumerate(desired):
        if rgb==(previous[i] if known else OFF): continue
        name=chr(97+i%8)+str(1+i//8)
        link.request(f'LED {name} {rgb[0]} {rgb[1]} {rgb[2]}',timeout=.4)
