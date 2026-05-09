import curses

from game.app import create_game, run_curses_game


def main():
    curses.wrapper(run_curses_game)


if __name__ == "__main__":
    main()
