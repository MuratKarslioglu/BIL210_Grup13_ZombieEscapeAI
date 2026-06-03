# ─────────────────────────────────────────
#  main.py  —  Zombie Escape AI
#  BIL210 Grup 13
# ─────────────────────────────────────────

import pygame
import sys
from constants import *
from game import Game
from renderer import Renderer


def run_menu(renderer):
    while True:
        renderer.draw_menu()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                renderer.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: return "easy"
                if event.key == pygame.K_2: return "medium"
                if event.key == pygame.K_3: return "hard"
                if event.key == pygame.K_q:
                    renderer.quit()
                    sys.exit()


def run_game(difficulty, renderer):
    game    = Game(difficulty)
    ai_mode = True

    while True:
        renderer.tick()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                renderer.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    renderer.quit()
                    sys.exit()
                if event.key == pygame.K_r:
                    return difficulty
                if event.key == pygame.K_m:
                    return None

                # AI / Manuel toggle
                if event.key == pygame.K_SPACE:
                    ai_mode = not ai_mode

                # Path toggle
                if event.key == pygame.K_p:
                    renderer.toggle_path()

                # Hız kontrolü
                if event.key == pygame.K_EQUALS or event.key == pygame.K_PLUS:
                    renderer.speed_up()
                if event.key == pygame.K_MINUS:
                    renderer.speed_down()

                # Manuel hareket
                if not ai_mode and game.result == RESULT_PLAY:
                    if event.key == pygame.K_UP:    game.set_manual_move('up')
                    if event.key == pygame.K_DOWN:  game.set_manual_move('down')
                    if event.key == pygame.K_LEFT:  game.set_manual_move('left')
                    if event.key == pygame.K_RIGHT: game.set_manual_move('right')

        if game.result == RESULT_PLAY:
            if ai_mode or game.manual_move:
                game.step()

        renderer.draw(game)

        if game.result != RESULT_PLAY:
            renderer.draw_game_over(game.result, game.turn, game.score)
            while True:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        renderer.quit()
                        sys.exit()
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_r: return difficulty
                        if event.key == pygame.K_m: return None
                        if event.key == pygame.K_q:
                            renderer.quit()
                            sys.exit()


def main():
    pygame.init()
    renderer   = Renderer(GRID_LARGE)
    difficulty = run_menu(renderer)

    while True:
        result = run_game(difficulty, renderer)
        if result is None:
            difficulty = run_menu(renderer)
        else:
            difficulty = result


if __name__ == "__main__":
    main()