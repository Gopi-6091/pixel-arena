import { wifi } from "./League";
import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "./api";
import { Board, Score } from "./Game";
import { invitation, clearInvitation } from "./invitation";

function clock(seconds) {
  return Math.floor(seconds / 60) + ":" + String(seconds % 60).padStart(2, "0");
}

export default function Private() {
  const [game, setGame] = useState(null);
  const [code, setCode] = useState(invitation);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [offline, setOffline] = useState("");
  const [copied, setCopied] = useState(false);
  const generation = useRef(0);
  const pending = useRef(false);
  const firstCell = useRef(null);
  const id = game?.room_id;
  const number = game?.number;
  const joined = game?.joined;
  const result = game?.result;
  const ply = game?.board.replaceAll(".", "").length;
  const done =
    game?.series && Math.max(game.series.wins, game.series.losses) >= 2;
  const mine = joined && game.mark === "XO"[ply % 2];

  useEffect(() => {
    clearInvitation();
  }, []);
  useEffect(() => {
    if (joined) firstCell.current?.focus();
  }, [joined, number]);
  useEffect(() => {
    let stopped = false,
      timer;
    async function poll() {
      const version = generation.current;
      try {
        if (pending.current) return;
        const next = await api("/games/tic-tac-toe/private/sync", {});
        if (stopped || version !== generation.current) return;
        setOffline("");
        if (id && !next.room_id) setError("Room closed or expired.");
        setGame((old) => ({
          ...next,
          code:
            !next.joined && next.room_id && next.room_id === old?.room_id
              ? old.code
              : null,
        }));
      } catch (err) {
        if (!stopped && version === generation.current)
          setOffline(
            err.status === 409 ? err.message : "Connection lost. Reconnecting…",
          );
      } finally {
        if (!stopped) timer = setTimeout(poll, id ? 1500 : 5000);
      }
    }
    poll();
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  }, [id]);

  async function act(action, body = { room_id: id, number }) {
    if (pending.current) return;
    generation.current++;
    pending.current = true;
    setBusy(true);
    setError("");
    setCopied(false);
    try {
      const next = await api("/games/tic-tac-toe/private/" + action, body);
      setGame(next);
      setCode("");
      setOffline("");
    } catch (err) {
      setError(err.message);
    } finally {
      pending.current = false;
      setBusy(false);
    }
  }
  const link = game?.code ? location.origin + "/private#" + game.code : "";
  const status =
    result === "draw"
      ? "Draw!"
      : result
        ? result === game.mark
          ? "You win!"
          : "Opponent wins!"
        : mine
          ? "Your turn"
          : "Opponent’s turn";
  return (
    <section className={"arena" + (joined ? " playing" : "")}>
      <h1>Private match</h1>
      <div className="match">
        <Board
          game={joined ? game : null}
          board={joined ? game.board : "X.O.X.O.."}
          busy={busy || !mine || offline}
          result={result}
          firstCell={firstCell}
          send={(cell) => act("move", { room_id: id, number, cell, ply })}
        />
        <div className="controls">
          {!game ? (
            !offline && <p>Checking for a room…</p>
          ) : !id ? (
            <>
              <h2>Play a friend</h2>
              <p>
                {wifi
                  ? "Use separate accounts on the same trusted Wi-Fi."
                  : "Use two accounts in separate browser profiles on this computer."}{" "}
                First to two wins. Draws don’t score. Reopen Private within five
                minutes to reconnect.
              </p>
              <button
                className="primary"
                disabled={busy}
                onClick={() => act("create", {})}
              >
                Create room
              </button>
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  act("join", { code });
                }}
              >
                <label>
                  Room code
                  <input
                    value={code}
                    maxLength={10}
                    onChange={(e) =>
                      setCode(e.target.value.trim().toUpperCase())
                    }
                    autoComplete="off"
                  />
                </label>
                <button disabled={busy || !/^([A-F0-9]{10})$/.test(code)}>
                  Join room
                </button>
              </form>
            </>
          ) : !joined ? (
            <>
              <h2 role="status">Waiting for a friend</h2>
              {link ? (
                <>
                  <p>One use · expires in {clock(game.invite_seconds)}</p>
                  <strong className="invite">{game.code}</strong>
                  <button
                    className="options"
                    onClick={async () => {
                      try {
                        await navigator.clipboard.writeText(link);
                        setCopied(true);
                      } catch {
                        setError("Copy the room code instead.");
                      }
                    }}
                  >
                    {copied ? "Link copied" : "Copy invite link"}
                  </button>
                </>
              ) : (
                <p>
                  Your original code is hidden. Replacing it cancels the old
                  link.
                </p>
              )}
              <button
                className="options"
                disabled={busy || !!offline}
                onClick={() => act("replace")}
              >
                Replace invitation
              </button>
              {link && (
                <small>Replacing cancels the previous code and link.</small>
              )}
            </>
          ) : (
            <>
              <div className="match-label">
                Round {number} · You play {game.mark}
              </div>
              <h2 role="status">
                {done
                  ? game.series.wins === 2
                    ? "Series won!"
                    : "Series lost"
                  : status}
              </h2>
              <p>
                {game.cup && game.cup + " · "}You {game.series.wins} :{" "}
                {game.series.losses} {game.opponent} · First to 2
              </p>
              {game.cup && <Link to="/cups">View bracket →</Link>}
              {!offline && game.reconnect_seconds != null && (
                <p>
                  Opponent not responding. Room closes in{" "}
                  {clock(game.reconnect_seconds)} unless they return.
                </p>
              )}
              {result && !done && (
                <button
                  className="primary"
                  disabled={busy || game.requested}
                  onClick={() => act("rematch")}
                >
                  {game.requested
                    ? "Waiting for opponent…"
                    : game.invited
                      ? "Accept rematch"
                      : "Request rematch"}
                </button>
              )}
            </>
          )}
          {offline && <p role="alert">{offline}</p>}
          {error && <p role="alert">{error}</p>}
          {id && (
            <button
              className="options"
              disabled={busy}
              onClick={() => act("leave")}
            >
              {done ? "Close series" : "Leave room"}
            </button>
          )}
          <Score solo privateMatch score={game?.stats} />
          <small>
            Starting a match signs both players out on older devices. Rematches
            swap X and O.
          </small>
          <Link className="private-link" to="/game">
            ← Game modes
          </Link>
        </div>
      </div>
    </section>
  );
}
