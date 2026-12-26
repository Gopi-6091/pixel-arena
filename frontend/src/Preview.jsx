import { wifi } from "./League";
import { Link } from "react-router-dom";
import { ArrowRight, Bot, Users, Link2 } from "lucide-react";
import "./preview.css";

export default function Preview() {
  return (
    <main className="card preview">
      <section>
        <strong className="eyebrow">GAME PREVIEW</strong>
        <h1>Tic-Tac-Toe</h1>
        <p>Three in a row wins. X goes first.</p>
        <ul>
          <li>
            <Bot aria-hidden="true" />
            <div>
              <b>Solo</b>Pick Easy, Normal or Hard.
            </div>
          </li>
          <li>
            <Users aria-hidden="true" />
            <div>
              <b>Two players</b>Take turns on the same board.
            </div>
          </li>
          <li>
            <Link2 aria-hidden="true" />
            <div>
              <b>Private match</b>
              {wifi
                ? "Invite another account on this trusted Wi-Fi."
                : "Use two accounts in separate browser profiles on this computer."}
            </div>
          </li>
        </ul>
        <Link className="primary" to="/login">
          Log in to play <ArrowRight aria-hidden="true" />
        </Link>
        <div className="switch">
          <Link to="/register">Create account</Link> ·{" "}
          <Link to="/dashboard">Dashboard</Link>
        </div>
      </section>
      <figure>
        <div
          className="sample-grid"
          role="img"
          aria-label="Example: X wins across the top row"
        >
          {[..."XXXOO...."].map((mark, i) => (
            <span key={i} className={"mark-" + mark}>
              {mark === "." ? "" : mark}
            </span>
          ))}
        </div>
        <figcaption>Sample board · X wins</figcaption>
      </figure>
    </main>
  );
}
