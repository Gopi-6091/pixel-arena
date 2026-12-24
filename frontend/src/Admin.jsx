import { useState, useEffect } from "react";
import { api } from "./api";
import { IdentityFields, readIdentity } from "./Auth";

const views = {
  users: "Players",
  sessions: "Sessions",
  "audit-logs": "Audit log",
};
const local = (stamp) => new Date(stamp).toLocaleString();

function Player({ user, plans, save, busy }) {
  const pending = user.status === "pending_setup";
  const path = "/admin/users/" + user.user_id;
  return (
    <article className="row">
      <div>
        <strong>
          {user.username} · #{user.user_id}
        </strong>
        <div>{user.email}</div>
      </div>
      <span>{user.status.replace("_", " ")}</span>
      <select
        disabled={busy}
        aria-label={"Plan for " + user.username}
        value={plans.find((p) => p.plan_name === user.plan)?.plan_id ?? ""}
        onChange={(event) =>
          save(path, { plan_id: Number(event.target.value) }, "PATCH")
        }
      >
        {plans.map((plan) => (
          <option
            key={plan.plan_id}
            value={plan.plan_id}
            disabled={!plan.is_active}
          >
            {plan.plan_name}
          </option>
        ))}
      </select>
      <div className="actions">
        {!pending && (
          <button
            disabled={busy}
            onClick={() =>
              save(
                path,
                { status: user.status === "active" ? "suspended" : "active" },
                "PATCH",
              )
            }
          >
            {user.status === "active" ? "Suspend" : "Reactivate"}
          </button>
        )}
        <button
          disabled={busy}
          onClick={() => save(path + "/reset-password", {})}
        >
          {pending ? "New setup link" : "Reset password"}
        </button>
      </div>
    </article>
  );
}

export default function Admin() {
  const [view, setView] = useState("users");
  const [pages, setPages] = useState({
    users: 1,
    sessions: 1,
    "audit-logs": 1,
  });
  const page = pages[view];
  const [filter, setFilter] = useState({ q: "", status: "" });
  const [plans, setPlans] = useState([]);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [link, setLink] = useState("");
  const [adding, setAdding] = useState(false);
  const [busy, setBusy] = useState(false);
  const [revision, refresh] = useState(0);
  useEffect(() => {
    let live = true;
    setResult(null);
    setError("");
    const params = new URLSearchParams({ page });
    if (view === "users")
      for (const [key, value] of Object.entries(filter))
        if (value) params.set(key, value);
    Promise.all([
      api("/admin/" + view + "?" + params),
      view === "users" ? api("/admin/plans") : [],
    ])
      .then(([rows, list]) => {
        if (live) {
          setPlans(list);
          setResult(rows);
        }
      })
      .catch((err) => {
        if (live) setError(err.message);
      });
    return () => {
      live = false;
    };
  }, [page, view, filter, revision]);
  function changeFilter(next) {
    setFilter(next);
    setPages({ ...pages, users: 1 });
  }
  async function save(path, body, method) {
    setBusy(true);
    setError("");
    setLink("");
    try {
      const data = await api(path, body, method);
      if (data.link) setLink(data.link);
      if (path === "/admin/users") {
        setAdding(false);
        changeFilter({ q: "", status: "" });
      }
      refresh((n) => n + 1);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <h1>Admin dashboard</h1>
      <nav className="tabs">
        {Object.entries(views).map(([key, title]) => (
          <button
            key={key}
            disabled={busy}
            aria-pressed={view === key}
            onClick={() => {
              if (view !== key) setResult(null);
              setView(key);
              setLink("");
              setAdding(false);
            }}
          >
            {title}
          </button>
        ))}
      </nav>
      {view === "users" && (
        <>
          <div className="tools">
            <input
              type="search"
              placeholder="Search players"
              aria-label="Search players"
              maxLength={100}
              value={filter.q}
              onChange={(e) => changeFilter({ ...filter, q: e.target.value })}
            />
            <select
              aria-label="Filter status"
              value={filter.status}
              onChange={(e) =>
                changeFilter({ ...filter, status: e.target.value })
              }
            >
              <option value="">All</option>
              <option value="active">Active</option>
              <option value="suspended">Suspended</option>
              <option value="pending_setup">Pending setup</option>
            </select>
            <button onClick={() => setAdding(!adding)}>
              {adding ? "Cancel" : "Add player"}
            </button>
          </div>
          {adding && (
            <form
              onSubmit={(e) => {
                e.preventDefault();
                save("/admin/users", readIdentity(e.currentTarget));
              }}
            >
              <IdentityFields />
              <button className="primary" disabled={busy}>
                Create player
              </button>
            </form>
          )}
          {link && (
            <section className="handoff">
              <label htmlFor="handoff">
                One-time link · expires in 15 minutes. Share only with the
                synthetic player.
              </label>
              <input
                id="handoff"
                readOnly
                value={link}
                onFocus={(e) => e.target.select()}
              />
              <button onClick={() => setLink("")}>Dismiss</button>
            </section>
          )}
        </>
      )}
      {view === "sessions" && (
        <p>Session duration, not gameplay time · Local times</p>
      )}
      {error && <div role="alert">{error}</div>}
      {!result ? (
        !error && <p>Loading…</p>
      ) : (
        <>
          {!result.items.length && <p role="status">No matching records.</p>}
          {result.items.map((item, i) =>
            view === "users" ? (
              <Player
                key={item.user_id}
                user={item}
                plans={plans}
                save={save}
                busy={busy}
              />
            ) : view === "sessions" ? (
              <article className="record" key={i}>
                <strong>
                  {item.username} ·{" "}
                  {item.end_reason === "game_start"
                    ? "New game on another device"
                    : item.end_reason || "active"}
                </strong>
                <div>
                  {local(item.login_at)} ·{" "}
                  {Math.floor(item.duration_seconds / 60)} min{" "}
                  {item.duration_seconds % 60} sec
                </div>
                <div>
                  {item.ended_at
                    ? "Ended " + local(item.ended_at)
                    : "Expires " + local(item.expires_at)}
                </div>
              </article>
            ) : (
              <article className="record" key={i}>
                <strong>{item.action.replaceAll("_", " ")}</strong> · Admin #
                {item.admin_id} → Player #{item.target_user_id}
                <div>{local(item.created_at)}</div>
              </article>
            ),
          )}
          <div className="tabs">
            <button
              disabled={page === 1}
              onClick={() => setPages({ ...pages, [view]: page - 1 })}
            >
              Previous
            </button>
            <span>
              Page {page} · {result.total}{" "}
              {result.total === 1 ? "record" : "records"}
            </span>
            <button
              disabled={page * 10 >= result.total}
              onClick={() => setPages({ ...pages, [view]: page + 1 })}
            >
              Next
            </button>
          </div>
        </>
      )}
    </>
  );
}
