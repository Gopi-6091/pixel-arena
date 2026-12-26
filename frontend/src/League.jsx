import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "./api";
import "./league.css";

const base = "/games/tic-tac-toe";
export const wifi =
  location.protocol === "https:" &&
  !["localhost", "127.0.0.1"].includes(location.hostname);

export function Backup() {
  const [codes, setCodes] = useState([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  async function issue(e) {
    e.preventDefault();
    const form = e.currentTarget;
    setError("");
    setBusy(true);
    setCodes([]);
    try {
      const data = await api("/auth/recovery-codes", {
        password: form.elements.password.value,
      });
      setCodes(data.codes);
    } catch (err) {
      setError(err.message);
    } finally {
      form.reset();
      setBusy(false);
    }
  }
  return (
    <section className="league">
      <h2>Recovery codes</h2>
      <p>
        Save these offline. Generating a set or using one code invalidates all
        previous codes.
      </p>
      {codes.length ? (
        <>
          <p role="status">Save now. These codes won’t be shown again.</p>
          {codes.map((code, i) => (
            <code key={i}>{code}</code>
          ))}
          <button onClick={() => setCodes([])}>Hide codes</button>
        </>
      ) : (
        <form onSubmit={issue}>
          <label>
            Confirm current password
            <input
              required
              name="password"
              type="password"
              autoComplete="current-password"
            />
          </label>
          <button disabled={busy}>Generate recovery codes</button>
        </form>
      )}
      {error && <p role="alert">{error}</p>}
    </section>
  );
}

function Replay({ game }) {
  const [ply, setPly] = useState(0);
  const board = Array(9).fill("");
  [...game.moves.slice(0, ply)].forEach((cell, i) => {
    board[cell] = "XO"[i % 2];
  });
  const last = Number(game.moves[ply - 1]);
  return (
    <section className="replay">
      <div
        className="sample-grid"
        role="img"
        aria-label={board
          .map((v, i) => i + 1 + ": " + (v || "empty"))
          .join(", ")}
      >
        {board.map((v, i) => (
          <span key={i} className={"mark-" + v + (i === last ? " latest" : "")}>
            {v}
          </span>
        ))}
      </div>
      <p role="status">
        {ply
          ? "Move " +
            ply +
            " of " +
            game.moves.length +
            " · " +
            board[last] +
            " on cell " +
            (last + 1)
          : "Starting board"}
        {ply === game.moves.length &&
          (game.result === "draw" ? " · Draw" : " · " + game.result + " wins")}
      </p>
      <div className="choices">
        <button disabled={!ply} onClick={() => setPly(ply - 1)}>
          Previous
        </button>
        <button onClick={() => setPly(ply === game.moves.length ? 0 : ply + 1)}>
          {ply === game.moves.length ? "Restart" : "Next move"}
        </button>
      </div>
    </section>
  );
}

export function History() {
  const [data, setData] = useState(null),
    [index, setIndex] = useState(0),
    [error, setError] = useState("");
  useEffect(() => {
    api(base + "/history")
      .then(setData)
      .catch((e) => setError(e.message));
  }, []);
  return (
    <section className="league">
      <h1>Match history</h1>
      {error && <p role="alert">{error}</p>}
      {data && (
        <>
          <h2>Head to head</h2>
          {data.rivals.length ? (
            <table>
              <thead>
                <tr>
                  <th>Opponent</th>
                  <th>Wins</th>
                  <th>Draws</th>
                  <th>Losses</th>
                </tr>
              </thead>
              <tbody>
                {data.rivals.map((r) => (
                  <tr key={r.opponent}>
                    <th>{r.opponent}</th>
                    <td>{r.wins}</td>
                    <td>{r.draws}</td>
                    <td>{r.losses}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p>Finish a private round to see your first rivalry.</p>
          )}
          <h2>Replays</h2>
          <p>Last 30 recorded solo and private rounds, including cup games.</p>
          {data.games.length ? (
            <>
              <label>
                Choose a round
                <select
                  value={index}
                  onChange={(e) => setIndex(Number(e.target.value))}
                >
                  {data.games.map((g, i) => (
                    <option key={i} value={i}>
                      {new Date(g.played).toLocaleString()} · {g.opponent} ·{" "}
                      {g.result === "draw"
                        ? "Draw"
                        : g.mark === g.result
                          ? "Won"
                          : "Lost"}{" "}
                      ({g.mark})
                    </option>
                  ))}
                </select>
              </label>
              <Replay key={index} game={data.games[index]} />
            </>
          ) : (
            <Link to="/game">Play your first recorded game →</Link>
          )}
        </>
      )}
    </section>
  );
}

export function Cups() {
  const [cup, setCup] = useState(null),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const [code, setCode] = useState("");
  const [offline, setOffline] = useState(false);
  const generation = useRef(0);
  useEffect(() => {
    let stopped = false,
      timer;
    async function sync() {
      // Odd generations are pending player actions. Ignore older poll results.
      const id = generation.current;
      try {
        if (id % 2) return;
        const next = await api(base + "/cups");
        if (!stopped && generation.current === id) {
          setOffline(false);
          setCup((old) => ({
            ...next,
            code:
              next.cup_id &&
              next.cup_id === old?.cup_id &&
              next.players.length < 4
                ? old?.code
                : null,
          }));
        }
      } catch {
        if (!stopped && generation.current === id) setOffline(true);
      } finally {
        if (!stopped) timer = setTimeout(sync, 2500);
      }
    }
    sync();
    return () => {
      stopped = true;
      clearTimeout(timer);
    };
  }, []);
  async function act(action, body = { cup_id: cup.cup_id }) {
    if (generation.current % 2) return;
    generation.current++;
    if (action === "consent") setCup({ ...cup, visible: body.visible });
    setBusy(true);
    setError("");
    try {
      const next = await api(base + "/cups/" + action, body);
      setCup({
        ...next,
        code:
          action === "consent" && next.cup_id === cup.cup_id
            ? cup.code
            : next.code,
      });
      setOffline(false);
      setCode("");
    } catch (e) {
      if (action === "consent") setCup(cup);
      setError(e.message);
    } finally {
      generation.current++;
      setBusy(false);
    }
  }
  return (
    <section className="league">
      <h1>Knockout cup</h1>
      <p>
        Four accounts · Two semifinals · One final. Each series goes to two
        wins. Draws don’t score. Finish within two hours of the fourth player
        joining.
      </p>
      {offline && <p role="alert">Can’t refresh the bracket. Retrying…</p>}
      {error && <p role="alert">{error}</p>}
      {cup && (
        <>
          {cup.cup_id && (
            <>
              <h2 aria-live="polite">
                {cup.champion
                  ? "Champion: " + cup.champion
                  : "Bracket · " + cup.players.length + "/4"}
              </h2>
              {cup.host && cup.players.length < 4 && !cup.code && (
                <p>
                  Code hidden after refresh. Use your saved code, or cancel and
                  create a new cup.
                </p>
              )}
              {cup.code && (
                <>
                  <p>
                    Share this code with three players. Copy before leaving.
                    Valid for ten minutes.
                  </p>
                  <strong className="invite">{cup.code}</strong>
                </>
              )}
              <div className="bracket">
                {[0, 2].map((i) => (
                  <div key={i}>
                    <small>Semifinal {i / 2 + 1}</small>
                    {cup.players[i] || "Open"} vs {cup.players[i + 1] || "Open"}
                  </div>
                ))}
                <div>
                  <small>Final</small>
                  {cup.finalists[0] || "TBD"} vs {cup.finalists[1] || "TBD"}
                </div>
              </div>
              {!cup.champion && (
                <>
                  {cup.playing ? (
                    <Link className="tile" to="/private">
                      Open cup match →
                    </Link>
                  ) : cup.eligible ? (
                    <button
                      className="primary"
                      disabled={busy}
                      onClick={() =>
                        act("ready", { cup_id: cup.cup_id, ready: !cup.ready })
                      }
                    >
                      {cup.ready
                        ? "Waiting · cancel readiness"
                        : "Ready to play"}
                    </button>
                  ) : (
                    <p role="status">
                      {cup.players.length < 4
                        ? "Waiting for four players."
                        : "Waiting for bracket results."}
                    </p>
                  )}
                  {cup.host && (
                    <button
                      className="options"
                      disabled={busy}
                      onClick={() => {
                        if (
                          confirm(
                            "Cancel the cup for everyone? Unfinished rounds won’t score.",
                          )
                        )
                          act("cancel");
                      }}
                    >
                      Cancel cup
                    </button>
                  )}
                </>
              )}
            </>
          )}
          {(!cup.cup_id || cup.champion) && (
            <>
              <button
                className="primary"
                disabled={busy}
                onClick={() => act("create", {})}
              >
                Create cup
              </button>
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  act("join", { code });
                }}
              >
                <label>
                  Cup code
                  <input
                    required
                    pattern="[A-Fa-f0-9]{10}"
                    maxLength={10}
                    value={code}
                    onChange={(e) => setCode(e.target.value.trim())}
                  />
                </label>
                <button disabled={busy}>Join cup</button>
              </form>
            </>
          )}
          <h2>Tournament leaderboard</h2>
          <p>
            Top 20 opted-in players by lifetime cup titles. Only signed-in users
            can see this list.
          </p>
          {cup.leaders.length ? (
            <ol>
              {cup.leaders.map((l) => (
                <li key={l.name}>
                  {l.name} · {l.titles} {l.titles === 1 ? "title" : "titles"}
                </li>
              ))}
            </ol>
          ) : (
            <p>No titles shared yet.</p>
          )}
          <label>
            <input
              type="checkbox"
              checked={cup.visible}
              disabled={busy}
              onChange={(e) => act("consent", { visible: e.target.checked })}
            />{" "}
            Share my username and cup wins
          </label>
        </>
      )}
    </section>
  );
}
