import { useEffect, useRef, useState } from "react";
import { api } from "./api";

// Protected is keyed by route. A passive check must never renew or revoke a session.
export function useSession(path, navigate) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const gate = useRef(null);

  useEffect(() => {
    let timer,
      generation = 0,
      loaded;
    function hide() {
      generation++;
      clearTimeout(timer);
      // Hide synchronously before the browser can snapshot a page for Back.
      if (gate.current) gate.current.hidden = true;
    }

    async function verify(passive) {
      hide();
      const id = generation;
      const started = performance.now();
      try {
        const user = await api(passive ? "/auth/me?renew=false" : "/auth/me");
        if (id !== generation) return;
        if (!Number.isFinite(user.remaining_ms))
          throw new Error("Missing session timing");
        if (
          loaded &&
          (user.user_id !== loaded.user.user_id ||
            user.role !== loaded.user.role)
        ) {
          // Discard all component state when another tab changed accounts.
          window.location.replace(
            user.role === "admin" ? "/admin" : "/dashboard",
          );
          return;
        }
        const games =
          loaded?.games ??
          (["/dashboard", "/game"].includes(path) ? await api("/games") : []);
        if (id !== generation) return;
        const delay = user.remaining_ms - (performance.now() - started);
        timer = setTimeout(() => verify(true), Math.max(10, delay));
        if (delay <= 0) return;
        loaded = { user, games };
        setData(loaded);
        gate.current.hidden = false;
      } catch (err) {
        if (id !== generation) return;
        if (passive || err.status === 401) {
          navigate("/login", {
            replace: true,
            state: { notice: "Sign in required." },
          });
        } else {
          setError("Cannot verify your session. Try signing in again.");
          gate.current.hidden = false;
        }
      }
    }
    function visibility() {
      if (document.hidden) hide();
      else verify(true);
    }
    function restore(event) {
      if (event.persisted) visibility();
    }
    document.addEventListener("visibilitychange", visibility);
    window.addEventListener("pagehide", hide);
    window.addEventListener("pageshow", restore);
    if (!document.hidden) verify(false);
    else hide();
    return () => {
      hide();
      document.removeEventListener("visibilitychange", visibility);
      window.removeEventListener("pagehide", hide);
      window.removeEventListener("pageshow", restore);
    };
  }, [path, navigate]);
  return { data, error, gate };
}
