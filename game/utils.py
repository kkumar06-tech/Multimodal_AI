import pygame

def save_board_image(screen, path):
    """Save the current screen as an image."""
    pygame.image.save(screen, path)

def log_turn(log_data, step, bot_pos, move,exit_pos=None, closer_to_exit=None, steps_to_exit=None, optimal_move=None, dangerous_dirs=None,safe_dirs=None):
    """Append a step with computed metadata to the log."""
    log_data["steps"].append({
        "step": step,
        "bot_pos": bot_pos,
        "move": move,
        "exit_pos": exit_pos,
        "closer_to_exit": closer_to_exit,
        "steps_to_exit": steps_to_exit,
        "optimal_move": optimal_move,
        "dangerous_dirs": dangerous_dirs,
        "safe_dirs": safe_dirs,
    })

