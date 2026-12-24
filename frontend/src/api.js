export async function api(path, body, method = body ? "POST" : "GET") {
  const response = await fetch("/api" + path, {
    method,
    credentials: "same-origin",
    cache: "no-store",
    ...(body && {
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    }),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok || !data) {
    const error = new Error(data?.detail || "Service unavailable. Try again.");
    error.status = response.status;
    if (
      response.status === 401 &&
      path !== "/auth/login" &&
      !path.startsWith("/auth/me")
    )
      window.dispatchEvent(new Event("signed-out"));
    throw error;
  }
  return data;
}
