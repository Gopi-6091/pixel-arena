// Keep a link through sign-in in this tab only, never in API URLs or storage.
export let invitation =
  location.pathname === "/private" && /^#[a-f0-9]{10}$/i.test(location.hash)
    ? location.hash.slice(1).toUpperCase()
    : "";
if (invitation) history.replaceState(null, "", "/private");
export function clearInvitation() {
  invitation = "";
}
