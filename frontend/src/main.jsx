import { createRoot } from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import "@fontsource/press-start-2p/latin-400.css";
import "@fontsource-variable/space-grotesk/index.css";
import "./style.css";
import { Scene } from "./Scene";
import App from "./App";
const setupToken = location.pathname === "/setup" ? location.hash.slice(1) : "";
if (setupToken) history.replaceState(null, "", "/setup");
createRoot(document.getElementById("root")).render(
  <BrowserRouter>
    <Scene />
    <App setupToken={setupToken} />
  </BrowserRouter>,
);
