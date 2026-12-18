import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router";

import { auth, type AuthError, type AuthResult } from "../auth/allauth";
import { useSession } from "../auth/session";
import { Errors, Field, Form } from "./Form";

function useSubmit() {
  const [busy, setBusy] = useState(false);
  const [errors, setErrors] = useState<AuthError[]>([]);
  const run = async (action: () => Promise<AuthResult>): Promise<AuthResult | null> => {
    setBusy(true);
    setErrors([]);
    try {
      const result = await action();
      setErrors(result.errors);
      return result;
    } catch {
      setErrors([{ message: "ricette could not be reached." }]);
      return null;
    } finally {
      setBusy(false);
    }
  };
  return { busy, errors, run };
}

const VERIFY_SENT = "We have sent you an email. Follow the link in it to confirm your address.";

export function SignInPage() {
  const session = useSession();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [notice, setNotice] = useState("");
  const { busy, errors, run } = useSubmit();

  const submit = async () => {
    const result = await run(() => auth.signIn(email, password));
    if (result?.authenticated) {
      await session.refresh();
      navigate("/");
    } else if (result?.pendingFlow === "verify_email") {
      setNotice(VERIFY_SENT);
    }
  };

  return (
    <section>
      <h2>Sign in</h2>
      {notice && <p role="status">{notice}</p>}
      <Form onSubmit={submit} submit="Sign in" busy={busy}>
        <Field label="Email" type="email" value={email} onChange={setEmail} autoComplete="username" />
        <Field label="Password" type="password" value={password} onChange={setPassword} autoComplete="current-password" />
      </Form>
      <Errors errors={errors} />
      {session.instance.email_enabled && <Link to="/forgot-password">Forgot your password?</Link>}
      {session.instance.signup_open && (
        <p>
          <Link to="/sign-up">Create an account</Link>
        </p>
      )}
    </section>
  );
}

export function SignUpPage() {
  const session = useSession();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [notice, setNotice] = useState("");
  const { busy, errors, run } = useSubmit();

  const submit = async () => {
    const result = await run(() => auth.signUp(email, password));
    if (result?.authenticated) {
      await session.refresh();
      navigate("/");
    } else if (result?.pendingFlow === "verify_email") {
      setNotice(VERIFY_SENT);
    } else if (result?.status === 403) {
      setNotice("Registration is closed on this installation.");
    }
  };

  return (
    <section>
      <h2>Create an account</h2>
      {notice && <p role="status">{notice}</p>}
      <Form onSubmit={submit} submit="Sign up" busy={busy}>
        <Field label="Email" type="email" value={email} onChange={setEmail} autoComplete="username" />
        <Field label="Password" type="password" value={password} onChange={setPassword} autoComplete="new-password" />
      </Form>
      <Errors errors={errors} />
      <p>
        <Link to="/sign-in">Sign in instead</Link>
      </p>
    </section>
  );
}

export function VerifyEmailPage() {
  const session = useSession();
  const navigate = useNavigate();
  const { key = "" } = useParams();
  const { busy, errors, run } = useSubmit();

  const submit = async () => {
    const result = await run(() => auth.verifyEmail(key));
    await session.refresh();
    navigate(result?.authenticated ? "/" : "/sign-in");
  };

  return (
    <section>
      <h2>Confirm your email address</h2>
      <Form onSubmit={submit} submit="Confirm" busy={busy}>
        {null}
      </Form>
      <Errors errors={errors} />
    </section>
  );
}

export function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [sent, setSent] = useState(false);
  const { busy, errors, run } = useSubmit();

  const submit = async () => {
    const result = await run(() => auth.requestPasswordReset(email));
    if (result && result.status === 200) setSent(true);
  };

  return (
    <section>
      <h2>Reset your password</h2>
      {sent ? (
        <p role="status">If that address has an account, we have sent it a link to reset the password.</p>
      ) : (
        <Form onSubmit={submit} submit="Send reset link" busy={busy}>
          <Field label="Email" type="email" value={email} onChange={setEmail} autoComplete="username" />
        </Form>
      )}
      <Errors errors={errors} />
      <p>
        <Link to="/sign-in">Back to sign in</Link>
      </p>
    </section>
  );
}

export function ResetPasswordPage() {
  const navigate = useNavigate();
  const { key = "" } = useParams();
  const [password, setPassword] = useState("");
  const { busy, errors, run } = useSubmit();

  const submit = async () => {
    const result = await run(() => auth.resetPassword(key, password));
    if (result && (result.status === 200 || result.status === 401) && result.errors.length === 0) {
      navigate("/sign-in");
    }
  };

  return (
    <section>
      <h2>Choose a new password</h2>
      <Form onSubmit={submit} submit="Set new password" busy={busy}>
        <Field label="New password" type="password" value={password} onChange={setPassword} autoComplete="new-password" />
      </Form>
      <Errors errors={errors} />
    </section>
  );
}

export function SignedInBar() {
  const session = useSession();
  const navigate = useNavigate();
  if (!session.user) return null;
  const signOut = async () => {
    await auth.signOut().catch(() => null);
    await session.refresh();
    navigate("/sign-in");
  };
  return (
    <p>
      Signed in as {session.user.email}{" "}
      <button type="button" onClick={() => void signOut()}>
        Sign out
      </button>
    </p>
  );
}

/** Shown instead of everything else while the signed-in person must replace a temporary password. */
export function ChangePasswordPage() {
  const session = useSession();
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const { busy, errors, run } = useSubmit();

  const submit = async () => {
    const result = await run(() => auth.changePassword(current, next));
    if (result && result.status === 200) await session.refresh();
  };

  return (
    <section>
      <h2>Set a new password</h2>
      <p>You signed in with a temporary password. Choose your own to continue.</p>
      <Form onSubmit={submit} submit="Set new password" busy={busy}>
        <Field label="Current password" type="password" value={current} onChange={setCurrent} autoComplete="current-password" />
        <Field label="New password" type="password" value={next} onChange={setNext} autoComplete="new-password" />
      </Form>
      <Errors errors={errors} />
    </section>
  );
}
