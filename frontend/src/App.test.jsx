import { test, expect, afterEach, vi } from "vitest";
import {
  act,
  render,
  cleanup,
  screen,
  fireEvent,
} from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import App from "./App";

function open(path, handler) {
  const paths = [];
  vi.stubGlobal("fetch", async (url, options) => {
    paths.push(url);
    const [status, data] = await handler(url, options.method);
    return new Response(JSON.stringify(data), { status });
  });
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>,
  );
  return paths;
}
afterEach(() => {
  cleanup();
  vi.useRealTimers();
  vi.unstubAllGlobals();
});
const player = {
  user_id: 2,
  remaining_ms: 900000,
  username: "Nova",
  role: "player",
  plan: "Free",
};
const click = (text) => fireEvent.click(screen.getByText(text));
test("login has no role shortcuts or preset credentials", () => {
  const paths = open("/login");
  expect(screen.queryByText("Admin")).toBeNull();
  expect(screen.getByLabelText("Password").type).toBe("password");
  click("Forgot password?");
  screen.getByText(/Ask your administrator/);
  expect(paths).toHaveLength(0);
});
test("mismatch blocks registration before network", () => {
  const paths = open("/register");
  expect(screen.getByLabelText(/Phone/).required).toBe(false);
  fireEvent.change(screen.getByLabelText("Password"), {
    target: { value: crypto.randomUUID() },
  });
  fireEvent.submit(document.querySelector("form"));
  screen.getByText("Passwords must match.");
  expect(paths).toHaveLength(0);
});
test("missing session redirects without rendering protected content", async () => {
  const paths = open("/profile", () => [401, { detail: "Sign in required." }]);
  await screen.findByText("Welcome back");
  expect(paths).toEqual(["/api/auth/me"]);
  expect(screen.queryByText("Player profile")).toBeNull();
});
test("player cannot open admin directory", async () => {
  const paths = open("/admin", (url) => [
    200,
    url.endsWith("me") ? player : [{ title: "Tic-Tac-Toe" }],
  ]);
  await screen.findByText("Welcome, Nova!");
  expect(paths.some((url) => url.includes("/admin/"))).toBe(false);
  click("Tic-Tac-Toe");
  await screen.findByText("Choose a mode");
  click("Log out");
  await screen.findByText("Welcome back");
  expect(paths.at(-1)).toBe("/api/auth/logout");
});
test("admin switches between records without reusing the previous tab's rows", async () => {
  open("/admin", (url) => {
    if (url.endsWith("me")) return [200, { ...player, role: "admin" }];
    if (url.endsWith("plans")) return [200, []];
    const item = url.includes("sessions")
      ? { username: "Nova", duration_seconds: 12 }
      : url.includes("audit-logs")
        ? { action: "plan_changed" }
        : { ...player, user_id: 2, status: "active" };
    return [200, { items: [item], total: 1 }];
  });
  await screen.findByText("Suspend");
  click("Players");
  screen.getByText("Suspend");
  click("Sessions");
  await screen.findByText(/12 sec/);
  click("Audit log");
  await screen.findByText("plan changed");
  click("Players");
  await screen.findByText("Suspend");
});
test("missing setup fragment cannot submit", () => {
  open("/setup");
  screen.getByText(/Open a fresh link/);
  expect(screen.queryByLabelText("Password")).toBeNull();
});

test("deadline respects another tab's extension, then expires without a click", async () => {
  vi.useFakeTimers();
  let reads = 0;
  let paths;
  await act(async () => {
    paths = open("/profile", () => {
      reads++;
      return reads === 3
        ? [401, { detail: "Sign in required." }]
        : [200, { ...player, remaining_ms: 1000 }];
    });
  });
  await act(() => vi.advanceTimersByTimeAsync(1001));
  screen.getByText("Player profile");
  await act(() => vi.advanceTimersByTimeAsync(1001));
  screen.getByText("Welcome back");
  expect(screen.queryByText("Player profile")).toBeNull();
  expect(paths).toEqual([
    "/api/auth/me",
    "/api/auth/me?renew=false",
    "/api/auth/me?renew=false",
  ]);
});

test("resume masks private content and fails closed when offline", async () => {
  let online = true;
  open("/profile", () => {
    if (!online) throw new Error("Offline");
    return [200, player];
  });
  await screen.findByText("Player profile");
  online = false;
  fireEvent(document, new Event("visibilitychange"));
  expect(screen.queryByRole("heading", { name: "Player profile" })).toBeNull();
  await screen.findByText("Welcome back");
});

test("a late expired response cannot displace a newer resume check", async () => {
  open("/profile", () => [200, player]);
  await screen.findByText("Player profile");
  let resolveOld;
  const old = new Promise((resolve) => {
    resolveOld = resolve;
  });
  vi.stubGlobal("fetch", vi.fn(fetch).mockReturnValueOnce(old));
  fireEvent(document, new Event("visibilitychange"));
  await act(async () => fireEvent(document, new Event("visibilitychange")));
  await act(async () => resolveOld(new Response("{}", { status: 401 })));
  screen.getByRole("heading", { name: "Player profile" });
  expect(screen.queryByText("Welcome back")).toBeNull();
});

test("a rejected start leaves setup available; occupied cells never submit", async () => {
  const stats = { wins: 2, draws: 1, losses: 0 };
  const round = { round_id: "first", board: ".........", line: [], stats };
  let rejected = false;
  const calls = open("/game", (url) => {
    if (url.endsWith("/me")) return [200, player];
    if (url.endsWith("/games")) return [200, []];
    if (url.endsWith("/stats")) return [200, stats];
    if (url.endsWith("/moves")) return [200, { ...round, board: "X........" }];
    if (!rejected) {
      rejected = true;
      return [409, { detail: "Use the newest device." }];
    }
    return [201, round];
  });
  await screen.findByText("Your solo record");
  click("Two players");
  click("Start");
  await screen.findByText("Use the newest device.");
  click("Start");
  await screen.findByText("X to play");
  expect(document.activeElement).toBe(screen.getByLabelText("Cell 1, empty"));
  fireEvent.click(screen.getByLabelText("Cell 1, empty"));
  await screen.findByText("O to play");
  fireEvent.click(screen.getByLabelText("Cell 1, X"));
  expect(calls.filter((url) => url.endsWith("/moves"))).toHaveLength(1);
  click("Leave round");
  click("Solo");
  screen.getByText("2");
});

const gameStats = { wins: 3, draws: 0, losses: 1 };
const initialBoard = {
  round_id: "round1",
  board: ".........",
  line: [],
  result: null,
  stats: gameStats,
};

function openGame(onMove, stats = [200, gameStats]) {
  return open("/game", (url) => {
    if (url.endsWith("/me")) return [200, player];
    if (url.endsWith("/games")) return [200, [{ title: "Tic-Tac-Toe" }]];
    if (url.endsWith("/stats")) return stats;
    if (url.endsWith("/rounds")) return [201, initialBoard];
    return onMove();
  });
}

test("a late stats error cannot overwrite a successful round start", async () => {
  const delayed = Promise.withResolvers();
  openGame(undefined, delayed.promise);
  await screen.findByText("Start");
  click("Start");
  await screen.findByText("Your turn · X");
  await act(async () =>
    delayed.resolve([503, { detail: "Stats unavailable" }]),
  );
  expect(screen.queryByRole("alert")).toBeNull();
  screen.getByText("3");
});

test("a failed move can be retried from the focused cell without double-submitting", async () => {
  const pending = Promise.withResolvers();
  const move = vi
    .fn()
    .mockReturnValueOnce(pending.promise)
    .mockReturnValueOnce([200, { ...initialBoard, board: "X...O...." }]);
  openGame(move);
  await screen.findByText("Start");
  click("Start");
  await screen.findByText("Your turn · X");
  const first = screen.getByLabelText("Cell 1, empty");
  expect(document.activeElement).toBe(first);
  fireEvent.click(first);
  fireEvent.click(first);
  expect(move).toHaveBeenCalledTimes(1);
  await act(async () => pending.resolve([503, { detail: "Try again." }]));
  await screen.findByText("Try again.");
  expect(document.activeElement).toBe(first);
  fireEvent.click(first);
  await screen.findByLabelText("Cell 5, O");
  expect(screen.queryByRole("alert")).toBeNull();
  expect(move).toHaveBeenCalledTimes(2);
});

test("an expired session during a move clears the board and score", async () => {
  openGame(() => [401, { detail: "Sign in required." }]);
  await screen.findByText("Start");
  click("Start");
  await screen.findByText("Your turn · X");
  fireEvent.click(screen.getByLabelText("Cell 5, empty"));
  await screen.findByText("Welcome back");
  expect(screen.queryByLabelText("Tic-Tac-Toe board")).toBeNull();
  expect(screen.queryByText("Your solo record")).toBeNull();
});

test("preview explains the modes without loading accounts or offering moves", () => {
  const paths = open("/");
  screen.getByRole("img", { name: /X wins/ });
  for (const mode of ["Solo", "Two players", "Private match"])
    screen.getByText(mode);
  expect(screen.queryByRole("button")).toBeNull();
  click("Log in to play");
  screen.getByText("Welcome back");
  expect(paths).toEqual([]);
});

test("replay is read-only and announces the actual move order", async () => {
  const paths = open("/history", (url) =>
    url.endsWith("/me")
      ? [200, player]
      : [
          200,
          {
            rivals: [{ opponent: "Orbit", wins: 1, draws: 0, losses: 0 }],
            games: [
              {
                opponent: "Orbit",
                mark: "X",
                moves: "03142",
                result: "X",
                played: "2026-12-26T01:00:00Z",
              },
            ],
          },
        ],
  );
  await screen.findByText("Next move");
  click("Next move");
  screen.getByText("Move 1 of 5 · X on cell 1");
  click("Next move");
  screen.getByText("Move 2 of 5 · O on cell 4");
  click("Previous");
  screen.getByText("Move 1 of 5 · X on cell 1");
  expect(paths).toEqual(["/api/auth/me", "/api/games/tic-tac-toe/history"]);
});

test("rankings roll back consent when the server rejects the change", async () => {
  open("/cups", (url, method) =>
    url.endsWith("/me")
      ? [200, player]
      : method === "GET"
        ? [200, { cup_id: null, players: [], leaders: [], visible: false }]
        : [409, { detail: "Change rejected" }],
  );
  const input = await screen.findByRole("checkbox");
  fireEvent.click(input);
  await screen.findByText("Change rejected");
  expect(input.checked).toBe(false);
});

test("unauthenticated users never load a bracket or replay", async () => {
  for (const path of ["/cups", "/history"]) {
    const paths = open(path, () => [401, { detail: "Sign in required." }]);
    await screen.findByText("Welcome back");
    expect(paths).toEqual(["/api/auth/me"]);
    cleanup();
  }
});
