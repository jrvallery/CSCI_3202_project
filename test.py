"""Correctness and performance reports for minimax and alpha-beta.

Example: python test.py --games 20 --depth 4
"""
from __future__ import annotations

import argparse
import os
import platform
import random
import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from statistics import mean, median

import minimax as minimax_module
import simulator
from mancala import Mancala


@dataclass
class SearchMetrics:
    nodes: int = 0
    decisions: int = 0
    seconds: float = 0.0


@dataclass
class GameResult:
    winner: int | None
    ai_player: int
    moves: int
    ai_moves: int
    random_moves: int
    extra_turns: int
    ai_score: int
    opponent_score: int
    search: SearchMetrics


@dataclass
class Report:
    name: str
    results: list[GameResult] = field(default_factory=list)
    interrupted: bool = False
    elapsed: float = 0.0


@contextmanager
def count_search_nodes(metrics: SearchMetrics):
    """Instrument every recursive call without changing implementation files."""
    original = minimax_module.minimax

    def counted(*args, **kwargs):
        metrics.nodes += 1
        return original(*args, **kwargs)

    minimax_module.minimax = counted
    simulator.minimax = counted
    try:
        yield
    finally:
        minimax_module.minimax = original
        simulator.minimax = original


def legal_moves(game: Mancala) -> list[int]:
    return [p for p in range(1, game.pits_per_player + 1) if game.valid_move(p)]


def play_game(
    *, prune: bool, depth: int, ai_player: int, seed: int, pits: int = 6,
    progress_label: str = "",
) -> GameResult:
    game = Mancala(pits, 4)
    rng = random.Random(seed)
    metrics = SearchMetrics()
    ai_moves = random_moves = extra_turns = 0

    with count_search_nodes(metrics):
        while not game.winning_eval():
            player = game.current_player
            if player == ai_player:
                decision = metrics.decisions + 1
                nodes_before = metrics.nodes
                print(
                    f"  {progress_label} | AI decision {decision} starting "
                    f"(move {len(game.moves) + 1}, nodes so far {metrics.nodes:,})",
                    flush=True,
                )
                started = time.perf_counter()
                pit = simulator.choose_move(game, depth, ai_player, prune)
                decision_seconds = time.perf_counter() - started
                metrics.seconds += decision_seconds
                metrics.decisions += 1
                ai_moves += 1
                print(
                    f"  {progress_label} | AI decision {decision} complete: "
                    f"pit {pit}, {metrics.nodes - nodes_before:,} nodes, "
                    f"{decision_seconds:.2f}s",
                    flush=True,
                )
            else:
                choices = legal_moves(game)
                pit = rng.choice(choices) if choices else None
                random_moves += 1

            if pit is None:
                raise AssertionError("No legal move in a non-terminal game")
            game.play(pit)
            if not game.winning_eval() and game.current_player == player:
                extra_turns += 1

    p1 = game.board[game.p1_mancala_index]
    p2 = game.board[game.p2_mancala_index]
    winner = 1 if p1 > p2 else 2 if p2 > p1 else None
    ai_score, opponent_score = (p1, p2) if ai_player == 1 else (p2, p1)
    return GameResult(winner, ai_player, len(game.moves), ai_moves, random_moves,
                      extra_turns, ai_score, opponent_score, metrics)


def benchmark(
    name: str, *, prune: bool, games: int, depth: int, seed: int, pits: int = 6
) -> Report:
    report = Report(name)
    benchmark_started = time.perf_counter()
    for number in range(games):
        game_started = time.perf_counter()
        label = f"{name}: game {number + 1}/{games}"
        print(f"\n{label} starting", flush=True)
        try:
            result = play_game(
                prune=prune, depth=depth,
                ai_player=1 if number % 2 == 0 else 2,
                seed=seed + number, pits=pits, progress_label=label,
            )
        except KeyboardInterrupt:
            report.interrupted = True
            report.elapsed = time.perf_counter() - benchmark_started
            print(
                f"\nInterrupted during {label}. The current incomplete game "
                "is excluded from the report.",
                flush=True,
            )
            return report

        report.results.append(result)
        elapsed = time.perf_counter() - benchmark_started
        average = elapsed / len(report.results)
        remaining = average * (games - len(report.results))
        print(
            f"{label} complete in {time.perf_counter() - game_started:.2f}s | "
            f"elapsed {format_duration(elapsed)} | "
            f"ETA {format_duration(remaining)} | "
            f"record {sum(r.winner == r.ai_player for r in report.results)}-"
            f"{sum(r.winner not in (None, r.ai_player) for r in report.results)}-"
            f"{sum(r.winner is None for r in report.results)}",
            flush=True,
        )
    report.elapsed = time.perf_counter() - benchmark_started
    return report


def format_duration(seconds: float) -> str:
    seconds = max(0, round(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    if hours:
        return f"{hours}h {minutes}m {seconds}s"
    if minutes:
        return f"{minutes}m {seconds}s"
    return f"{seconds}s"


def computer_description() -> str:
    processor = platform.processor() or platform.machine() or "unknown processor"
    try:
        memory_bytes = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES")
        memory = f"{memory_bytes / (1024 ** 3):.1f} GiB RAM"
    except (AttributeError, OSError, ValueError):
        memory = "unknown memory"
    return f"{platform.system()} {platform.machine()}, {processor}, {memory}"


def correctness_checks(depth: int, seed: int, positions: int) -> tuple[int, list[str]]:
    """Compare searches on reproducible, reachable positions."""
    rng = random.Random(seed)
    checked = 0
    failures: list[str] = []
    for position in range(positions):
        game = Mancala(6, 4)
        for _ in range(position):
            if game.winning_eval():
                break
            game.play(rng.choice(legal_moves(game)))
        if game.winning_eval():
            continue

        before = game.save_state()
        plain = simulator.choose_move(game, depth, game.current_player, False)
        if game.save_state() != before:
            failures.append(f"position {position}: minimax changed the board")
            game.restore_state(before)
        pruned = simulator.choose_move(game, depth, game.current_player, True)
        if game.save_state() != before:
            failures.append(f"position {position}: alpha-beta changed the board")
            game.restore_state(before)

        checked += 1
        if plain not in legal_moves(game):
            failures.append(f"position {position}: minimax returned illegal move {plain}")
        if pruned not in legal_moves(game):
            failures.append(f"position {position}: alpha-beta returned illegal move {pruned}")
        if plain != pruned:
            failures.append(
                f"position {position}: move disagreement "
                f"(minimax={plain}, alpha-beta={pruned})"
            )
    return checked, failures


def print_report(report: Report) -> None:
    results = report.results
    if not results:
        print(f"\n{report.name}\n{'-' * len(report.name)}")
        print(
            f"No games completed before interruption "
            f"(elapsed {format_duration(report.elapsed)})."
        )
        return
    searches = [r.search for r in results]
    wins = sum(r.winner == r.ai_player for r in results)
    losses = sum(r.winner not in (None, r.ai_player) for r in results)
    ties = len(results) - wins - losses
    decisions = sum(s.decisions for s in searches)
    nodes = sum(s.nodes for s in searches)
    seconds = sum(s.seconds for s in searches)
    margins = [r.ai_score - r.opponent_score for r in results]

    print(f"\n{report.name}\n{'-' * len(report.name)}")
    if report.interrupted:
        print(
            f"PARTIAL REPORT: {len(results)} completed game(s); "
            "the interrupted game is excluded."
        )
    print(f"Record: {wins}-{losses}-{ties} | win {wins/len(results):.1%}, "
          f"loss {losses/len(results):.1%}, tie {ties/len(results):.1%}")
    print(f"Score margin: mean {mean(margins):+.2f}, "
          f"range {min(margins):+d} to {max(margins):+d}")
    print(f"Moves/game: mean {mean(r.moves for r in results):.2f}, "
          f"median {median(r.moves for r in results):.1f} | "
          f"AI {mean(r.ai_moves for r in results):.2f}, "
          f"random {mean(r.random_moves for r in results):.2f}")
    print(f"Extra turns/game (both players): {mean(r.extra_turns for r in results):.2f}")
    print(
        f"Complete batch time (perf_counter): {report.elapsed:.4f}s "
        f"({format_duration(report.elapsed)})"
    )
    print(f"Search time: {seconds:.4f}s total, {seconds/len(results):.4f}s/game, "
          f"{seconds/decisions*1000 if decisions else 0:.3f}ms/decision")
    print(f"Search nodes: {nodes:,} total, "
          f"{nodes/decisions if decisions else 0:,.1f}/decision, "
          f"{nodes/seconds if seconds else 0:,.0f}/second")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--games", type=int, default=20)
    parser.add_argument("--depth", type=int, default=4)
    parser.add_argument("--seed", type=int, default=109)
    parser.add_argument("--positions", type=int, default=12)
    parser.add_argument(
        "--check-depth", type=int, default=4,
        help="search depth for minimax/alpha-beta agreement checks (default: 4)",
    )
    parser.add_argument(
        "--algorithm", choices=("both", "minimax", "alpha-beta"), default="both",
        help="algorithm benchmark to run (default: both)",
    )
    parser.add_argument(
        "--ab-pits", type=int, default=10,
        help="pits per player in the alpha-beta benchmark (default: 10)",
    )
    args = parser.parse_args()
    if min(args.games, args.depth, args.check_depth, args.positions, args.ab_pits) < 1:
        parser.error(
            "--games, --depth, --check-depth, --positions, and --ab-pits "
            "must be positive"
        )
    return args


def main() -> None:
    args = parse_args()
    print(f"Mancala search report: {args.games} games/algorithm, "
          f"depth {args.depth}, seed {args.seed}")
    print(f"Computer: {computer_description()}")
    print(
        f"Correctness check: {args.positions} positions at depth "
        f"{args.check_depth} (benchmark remains depth {args.depth})",
        flush=True,
    )
    checked, failures = correctness_checks(
        args.check_depth, args.seed, args.positions
    )
    print(f"\nCorrectness/agreement: {checked} positions checked")
    if failures:
        print(f"FAIL ({len(failures)} issue(s))")
        for failure in failures:
            print(f"  - {failure}")
    else:
        print("PASS: legal moves, state restoration, and choices agree")

    plain = None
    pruned = None
    if args.algorithm in ("both", "minimax"):
        plain = benchmark("Minimax vs random", prune=False, games=args.games,
                          depth=args.depth, seed=args.seed)
        print_report(plain)
        if plain.interrupted:
            return
    if args.algorithm in ("both", "alpha-beta"):
        pruned = benchmark(
            f"Alpha-beta vs random ({args.ab_pits} pits/player)",
            prune=True, games=args.games, depth=args.depth,
            seed=args.seed, pits=args.ab_pits,
        )
        print_report(pruned)
        if pruned.interrupted:
            return

    if plain is None or pruned is None:
        return

    plain_nodes = sum(r.search.nodes for r in plain.results)
    pruned_nodes = sum(r.search.nodes for r in pruned.results)
    plain_time = sum(r.search.seconds for r in plain.results)
    pruned_time = sum(r.search.seconds for r in pruned.results)
    print("\nAlpha-beta relative to minimax\n------------------------------")
    if args.ab_pits != 6:
        print(
            "Caution: relative figures compare different board sizes "
            f"(alpha-beta {args.ab_pits} pits/player; minimax 6)."
        )
    print(f"Node difference: {pruned_nodes/plain_nodes-1:+.1%}")
    print(f"Search-time difference: {pruned_time/plain_time-1:+.1%}")


if __name__ == "__main__":
    main()
