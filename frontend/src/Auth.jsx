import { invitation } from "./invitation";
import { useState } from "react";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { UserRound, LockKeyhole, Mail, Phone, ArrowRight } from "lucide-react";
import { api } from "./api";

const fields = {
  identifier: [
    "Email or username",
    UserRound,
    "text",
    { autoComplete: "username" },
  ],
  username: [
    "Username",
    UserRound,
    "text",
    {
      pattern: "[a-zA-Z0-9_]{3,24}",
      title: "3–24 letters, digits or underscores",
    },
  ],
  email: ["Email", Mail, "email", {}],
  phone_number: [
    "Phone (optional)",
    Phone,
    "tel",
    {
      pattern: "[+]?[0-9]{7,15}",
      title: "7–15 digits, optionally starting with +",
    },
  ],
  password: ["Password", LockKeyhole, "password", {}],
  backup: ["Recovery code", LockKeyhole, "password", { autoComplete: "off" }],
  confirm: ["Confirm password", LockKeyhole, "password", {}],
};
export function IdentityFields() {
  return ["username", "email", "phone_number"].map((name) => (
    <Field key={name} name={name} />
  ));
}
function Field({ name, login = false }) {
  const [label, Icon, type, attrs] = fields[name];
  const secret = type === "password";
  return (
    <div>
      <label htmlFor={name}>{label}</label>
      <div className="field">
        <Icon />
        <input
          id={name}
          name={name}
          type={type}
          required={name !== "phone_number"}
          {...attrs}
          {...(secret &&
            name !== "backup" && {
              autoComplete: login ? "current-password" : "new-password",
              minLength: login ? 1 : 15,
              maxLength: 128,
            })}
        />
      </div>
    </div>
  );
}
export function readIdentity(form) {
  const { username, email, phone_number } = form.elements;
  return {
    username: username.value,
    email: email.value,
    phone_number: phone_number.value || null,
  };
}
export default function Auth({ mode, token }) {
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const login = mode === "login",
    register = mode === "register";
  async function submit(e) {
    e.preventDefault();
    const form = e.currentTarget;
    const { password, confirm, identifier } = form.elements;
    if (!login && password.value !== confirm.value)
      return setError("Passwords must match.");
    setBusy(true);
    setError("");
    try {
      if (login) {
        const user = await api("/auth/login", {
          identifier: identifier.value,
          password: password.value,
        });
        navigate(
          invitation
            ? "/private"
            : user.role === "admin"
              ? "/admin"
              : "/dashboard",
          {
            replace: true,
          },
        );
      } else {
        if (register)
          await api("/auth/register", {
            ...readIdentity(form),
            password: password.value,
          });
        else if (mode === "recover")
          await api("/auth/recover", {
            code: form.elements.backup.value.trim(),
            password: password.value,
          });
        else
          await api("/auth/complete-setup", {
            token,
            password: password.value,
          });
        navigate("/login", {
          replace: true,
          state: {
            notice: register
              ? "Account created. Sign in to continue."
              : mode === "recover"
                ? "Password saved. Sign in and generate new recovery codes."
                : "Password saved. Sign in to continue.",
          },
        });
      }
    } catch (err) {
      setError(err.message);
      setBusy(false);
    }
  }
  return (
    <main className="entry" tabIndex={-1}>
      <div className="title" aria-hidden="true">
        <div className="stars">✦　 ★　 ✦</div>PIXEL
        <br />
        <span>ARENA</span>
      </div>
      <section className="card auth">
        <h1>
          {login
            ? "Welcome back"
            : register
              ? "Create account"
              : mode === "recover"
                ? "Recover account"
                : "Set password"}
        </h1>
        <p>
          Local only · Use synthetic data.
          {!login && " Use 15–128 characters for your password."}
        </p>
        {mode === "setup" && !token ? (
          <p role="alert">Open a fresh link from your administrator.</p>
        ) : (
          <form onSubmit={submit}>
            {login ? (
              <Field name="identifier" />
            ) : register ? (
              <IdentityFields />
            ) : null}
            {mode === "recover" && <Field name="backup" />}
            <Field name="password" login={login} />
            {!login && <Field name="confirm" />}
            {login && (
              <button
                className="forgot"
                type="button"
                onClick={() =>
                  setError(
                    "Use a recovery code below. Ask your administrator for a one-time reset link if you have none.",
                  )
                }
              >
                Forgot password?
              </button>
            )}
            {error ? (
              <div role="alert">{error}</div>
            ) : (
              location.state?.notice && (
                <div role="status">{location.state.notice}</div>
              )
            )}
            <button className="primary" disabled={busy}>
              {busy
                ? "Please wait…"
                : login
                  ? "Log in"
                  : register
                    ? "Register"
                    : "Save password"}
              <ArrowRight />
            </button>
          </form>
        )}
        <div className="switch">
          {login && (
            <>
              <Link to="/recover">Use recovery code</Link>
              <br />
              <Link to="/">Preview the game</Link> ·{" "}
            </>
          )}
          <Link to={login ? "/register" : "/login"}>
            {login ? "Create account" : "Log in"}
          </Link>
        </div>
      </section>
    </main>
  );
}
