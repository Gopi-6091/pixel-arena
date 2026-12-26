import { Backup, Cups, History, wifi } from "./League";
import Preview from "./Preview";
import Private from "./Private";
import { useState, useEffect } from "react";
import { Link, Navigate, useLocation, useNavigate } from "react-router-dom";
import { ArrowRight, LogOut } from "lucide-react";
import { Alien } from "./Scene";
import Auth from "./Auth";
import Game from "./Game";
import Admin from "./Admin";
import { useSession } from "./useSession";
import { api } from "./api";

function Protected({ path }) {
  const navigate = useNavigate();
  const { data, error, gate } = useSession(path, navigate);
  return (
    <div ref={gate}>
      {data ? (
        <Content data={data} path={path} />
      ) : (
        <main className="card page">
          {error || "Loading…"} {error && <Link to="/login">Log in</Link>}
        </main>
      )}
    </div>
  );
}

function Content({ data, path }) {
  const [error, setError] = useState("");
  const navigate = useNavigate();
  async function logout() {
    try {
      await api("/auth/logout", {});
      navigate("/login", { replace: true });
    } catch (err) {
      setError(err.message);
    }
  }
  const { user, games } = data;
  if (path === "/admin" && user.role !== "admin")
    return <Navigate replace to="/dashboard" />;
  return (
    <main className="card page" tabIndex={-1}>
      <button className="exit" onClick={logout}>
        <LogOut />
        Log out
      </button>
      {error && <p role="alert">{error}</p>}
      {path === "/admin" ? (
        <Admin />
      ) : path === "/profile" ? (
        <>
          <h1>Player profile</h1>
          <p>Username: {user.username}</p>
          <p>Email: {user.email}</p>
          {user.phone_number && <p>Phone: {user.phone_number}</p>}
          <p>Current plan: {user.plan}</p>
          <Backup />
        </>
      ) : path === "/history" ? (
        <History />
      ) : path === "/cups" ? (
        <Cups />
      ) : path === "/private" ? (
        <Private />
      ) : path === "/game" ? (
        <Game />
      ) : (
        <>
          <h1>Welcome, {user.username}!</h1>
          <p>
            Current plan: {user.plan} · <Link to="/profile">View profile</Link>
          </p>
          <h2>Board games</h2>
          {games.map((game) => (
            <Link className="tile" key={game.title} to="/game">
              <b aria-hidden="true">
                X O<br />O X
              </b>
              {game.title}
              <ArrowRight />
            </Link>
          ))}
          <nav className="league-links">
            <Link to="/history">Rivals &amp; replays</Link>
            <Link to="/cups">Cups &amp; rankings</Link>
          </nav>
        </>
      )}
      {path !== "/dashboard" && (
        <Link className="back" to="/dashboard">
          ← Dashboard
        </Link>
      )}
      {user.role === "admin" && path !== "/admin" && (
        <Link className="back" to="/admin">
          Admin dashboard
        </Link>
      )}
    </main>
  );
}

export default function App({ setupToken }) {
  const { pathname: path } = useLocation();
  const navigate = useNavigate();
  useEffect(() => {
    function expired() {
      navigate("/login", {
        replace: true,
        state: { notice: "Sign in required." },
      });
    }
    window.addEventListener("signed-out", expired);
    return () => window.removeEventListener("signed-out", expired);
  }, [navigate]);
  useEffect(() => {
    document.documentElement.scrollTop = 0;
  }, [path]);
  const entry = ["/login", "/register", "/setup", "/recover"].includes(path);
  return (
    <>
      <header>
        <Link className="brand" to={entry || path === "/" ? "/" : "/dashboard"}>
          <Alien />
          Pixel Arena
        </Link>
        <span className="demo">{wifi ? "Wi-Fi demo" : "Local only"}</span>
      </header>
      {path === "/" ? (
        <Preview />
      ) : entry ? (
        <Auth key={path} mode={path.slice(1)} token={setupToken} />
      ) : [
          "/dashboard",
          "/profile",
          "/game",
          "/admin",
          "/private",
          "/history",
          "/cups",
        ].includes(path) ? (
        <Protected key={path} path={path} />
      ) : (
        <main className="card page">
          <h1>Page not found</h1>
          <Link to="/login">Return to login</Link>
        </main>
      )}
    </>
  );
}
