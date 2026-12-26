import { Link } from "react-router-dom";
import { useEffect, useRef, useState } from "react";
import { Bot, Users, Play, RotateCcw } from "lucide-react";
import { api } from "./api";
import "./game.css";

const base = "/games/tic-tac-toe";
const empty = { wins: 0, draws: 0, losses: 0 };
const levels = {
  easy: "Random moves",
  normal: "Wins or blocks when possible",
  hard: "Perfect play · aim for a draw",
};

export function Board({ board, game, busy, result, firstCell, send }) {
  return (
    <div
      className="board"
      aria-label="Tic-Tac-Toe board"
      role="group"
      aria-hidden={!game}
    >
      {[...board].map((mark, cell) => {
        const filled = mark !== ".";
        const locked = !game || busy || filled || !!result;
        return (
          <button
            ref={cell === 0 ? firstCell : null}
            key={cell}
            className={
              (filled ? "mark-" + mark : "blank") +
              (game?.line.includes(cell) ? " winning" : "")
            }
            aria-label={
              "Cell " + (cell + 1) + (filled ? ", " + mark : ", empty")
            }
            aria-disabled={locked}
            tabIndex={!game ? -1 : 0}
            onClick={() => {
              if (!locked) send(cell);
            }}
          >
            {filled ? mark : ""}
          </button>
        );
      })}
    </div>
  );
}

export function Score({ solo, score, privateMatch }) {
  return (
    <section
      className="scores"
      aria-label={
        privateMatch
          ? "Private statistics"
          : solo
            ? "Solo statistics"
            : "Local scores"
      }
    >
      <h3>
        {privateMatch
          ? "Private record"
          : solo
            ? "Your solo record"
            : "This match"}
      </h3>
      <div>
        {Object.entries({
          wins: solo ? "Wins" : "X wins",
          draws: "Draws",
          losses: solo ? "Losses" : "O wins",
        }).map(([key, label]) => (
          <span key={key}>
            {label}
            <strong>{score?.[key] ?? "–"}</strong>
          </span>
        ))}
      </div>
      <small>
        {privateMatch
          ? "Lifetime · private games only"
          : solo
            ? "Saved across all difficulties"
            : "Resets when you leave or change modes"}
      </small>
    </section>
  );
}

export default function Game() {
  const [mode, setMode] = useState("solo");
  const [difficulty, setDifficulty] = useState("normal");
  const [game, setGame] = useState(null);
  const [stats, setStats] = useState(null);
  const [local, setLocal] = useState(empty);
  const [busy, setBusy] = useState(false);
  const [actionError, setActionError] = useState("");
  const [statsError, setStatsError] = useState("");
  const firstCell = useRef(null);
  const solo = mode === "solo";
  const error = actionError || (solo && !stats && statsError);
  const board = game?.board ?? "X.O.X.O..";
  const ply = board.replaceAll(".", "").length;
  const result = game?.result;
  const nextMark = ply % 2 ? "O" : "X";
  let status = solo ? "Your turn · X" : nextMark + " to play";
  if (result === "draw") status = "Draw!";
  else if (result && solo)
    status = result === "X" ? "You win!" : "Computer wins!";
  else if (result) status = result + " wins!";

  useEffect(() => {
    if (game?.round_id) firstCell.current?.focus();
  }, [game?.round_id]);

  useEffect(() => {
    let live = true;
    api(base + "/stats")
      .then((value) => {
        if (live) setStats((current) => current ?? value);
      })
      .catch((err) => {
        if (live) setStatsError(err.message);
      });
    return () => {
      live = false;
    };
  }, []);

  async function send(cell) {
    if (busy) return;
    setBusy(true);
    setActionError("");
    try {
      const next =
        cell === undefined
          ? await api(base + "/rounds", solo ? { mode, difficulty } : { mode })
          : await api(base + "/rounds/" + game.round_id + "/moves", {
              cell,
              ply,
            });
      setGame(next);
      setStats(next.stats);
      if (!solo && next.result) {
        const key = { X: "wins", O: "losses", draw: "draws" }[next.result];
        setLocal((old) => ({ ...old, [key]: old[key] + 1 }));
      }
    } catch (err) {
      setActionError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className={"arena" + (game ? " playing" : "")}>
      <h1>Tic-Tac-Toe</h1>
      <div className="match">
        <Board
          board={board}
          game={game}
          busy={busy}
          result={result}
          firstCell={firstCell}
          send={send}
        />
        <div className="controls">
          {!game ? (
            <>
              <h2>Choose a mode</h2>
              <div className="choices">
                {["solo", "local"].map((m) => (
                  <button
                    key={m}
                    disabled={busy}
                    aria-pressed={mode === m}
                    onClick={() => {
                      setMode(m);
                      setActionError("");
                    }}
                  >
                    {m === "solo" ? (
                      <>
                        <Bot />
                        Solo
                      </>
                    ) : (
                      <>
                        <Users />
                        Two players
                      </>
                    )}
                  </button>
                ))}
              </div>
              <Link className="private-link" to="/private">
                Private match →
              </Link>
              {solo ? (
                <>
                  <h3>Difficulty</h3>
                  <div className="choices">
                    {Object.keys(levels).map((level) => (
                      <button
                        key={level}
                        disabled={busy}
                        aria-pressed={difficulty === level}
                        onClick={() => setDifficulty(level)}
                      >
                        {level[0].toUpperCase() + level.slice(1)}
                      </button>
                    ))}
                  </div>
                  <p>{levels[difficulty]}</p>
                </>
              ) : (
                <p>Share this device. X goes first, then O.</p>
              )}
            </>
          ) : (
            <>
              <div className="match-label">
                {solo ? "Solo · " + difficulty : "Two players · Local"}
              </div>
              <h2 role="status">{status}</h2>
              <p>
                {solo
                  ? "You are X · Computer is O"
                  : "Take turns on this device"}
              </p>
            </>
          )}
          <Score solo={solo} score={solo ? stats : local} />
          {error && <p role="alert">{error}</p>}
          {(!game || result) && (
            <>
              <button
                className="primary"
                disabled={busy}
                onClick={() => send()}
              >
                {game ? (
                  <>
                    <RotateCcw />
                    Rematch
                  </>
                ) : (
                  <>
                    <Play />
                    Start
                  </>
                )}
              </button>
              <small>Starting a round signs out your older devices.</small>
            </>
          )}
          {game && (
            <button
              className="options"
              disabled={busy}
              onClick={() => {
                setGame(null);
                setLocal(empty);
                setActionError("");
              }}
            >
              {result ? "Change mode" : "Leave round"}
            </button>
          )}
        </div>
      </div>
    </section>
  );
}
